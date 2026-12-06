"""Quick functional check of tsel (not a performance measure): one line per check, exit code 0 or 1.

    .venv\\Scripts\\python.exe scripts\\smoke.py [--list] [--only PATTERN ...] [--fast] [--keep]

The checks run the real modules and the command line on the tiny C project in examples/smoke/project,
which is turned into a git repository in a temporary folder. No network, no language model server (a
scripted fake answers where the LLM-on path needs one), no GPU. Nothing outside the temporary folder
is touched. Checks are named "area/what"; --only takes names or fnmatch patterns ("cli/*", "risk").
"""
import argparse
import contextlib
import fnmatch
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
PROJECT = ROOT / "examples" / "smoke" / "project"

CALC, SENSOR = "test/test_calc.c", "test/test_sensor.c"
CLAMP, AVERAGE, SCALE = f"{CALC}::test_clamp_limits", f"{CALC}::test_average_basic", f"{CALC}::test_scale_range"
INIT, READS = f"{SENSOR}::test_sensor_init", f"{SENSOR}::test_sensor_reads_scaled"
ZERO = f"{CALC}::test_scale_zero"


class Failure(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Failure(message)


def same(found, expected, what):
    if found != expected:
        raise Failure(f"{what}: expected {expected!r}, got {found!r}")


# ---------------------------------------------------------------- the project history

def _edit(old, new, path):
    def apply(files):
        text = files[path]
        if old not in text:
            raise Failure(f"smoke project changed: {old!r} not in {path}")
        return {**files, path: text.replace(old, new, 1)}
    return apply


def _drop_test(files):
    text = files[SENSOR]
    start, end = text.index("void test_sensor_init"), text.index("void test_sensor_reads_scaled")
    return {**files, SENSOR: text[:start] + text[end:].replace("    RUN_TEST(test_sensor_init);\n", "")}


def _more(files):
    files = _edit("    RUN_TEST(test_scale_range);\n", "    RUN_TEST(test_scale_range);\n    RUN_TEST(test_scale_zero);\n",
                  CALC)(files)
    return _edit("int main(void)", "void test_scale_zero(void)\n{\n    assert(scale(0) == 0);\n}\n\nint main(void)",
                 CALC)(files)


def _sensor_and_log(files):
    files = _edit("    filled = 0;\n", "    int i;\n\n    filled = 0;\n    for (i = 0; i < 4; i++) {\n"
                  "        samples[i] = 0;\n    }\n", "src/sensor.c")(files)
    return _edit("    puts(text);\n", "    puts(text);\n    fflush(stdout);\n", "src/log.c")(files)


# (message, change of the files); None = an empty commit
STEPS = [
    ("start", None),
    ("clamp: the upper limit counts", _edit("value > high", "value >= high", "src/calc.c")),
    ("comment only", _edit("int clamp(", "/* limits a value */\nint clamp(", "src/calc.c")),
    ("average rounds", _edit("sum / count", "(sum + count / 2) / count", "src/calc.c")),
    ("a new test", _more),
    ("sensor clears samples, log flushes", _sensor_and_log),
    ("empty commit", "empty"),
    ("a test removed", _drop_test),
]
FAILING = {1: {CLAMP, SCALE}, 3: {AVERAGE, READS}, 5: {READS}}      # commit index -> failed tests
BASE_TESTS = [CLAMP, AVERAGE, SCALE, INIT, READS]


def tests_at(index):
    found = list(BASE_TESTS)
    if index >= 4:
        found.append(ZERO)
    if index >= 7:
        found.remove(INIT)
    return found


# ---------------------------------------------------------------- the world of one run

class World:
    def __init__(self, keep=False):
        self.keep = keep
        self.folder = Path(tempfile.mkdtemp(prefix="tsel_smoke_"))
        self.count = 0
        self._repo = None
        self.shas = []
        self.counter = 0

    def close(self):
        if not self.keep:
            def writable(function, path, _):        # git objects are read-only on Windows
                os.chmod(path, 0o700)
                function(path)
            shutil.rmtree(self.folder, onerror=writable)

    # git
    def git(self, *args):
        when = datetime(2030, 1, 1, tzinfo=timezone.utc) + timedelta(days=self.count)
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="smoke",
                   GIT_AUTHOR_EMAIL="smoke@example.com", GIT_COMMITTER_NAME="smoke",
                   GIT_COMMITTER_EMAIL="smoke@example.com", GIT_COMMITTER_DATE=when.isoformat(),
                   GIT_AUTHOR_DATE=when.isoformat())
        done = subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=self._repo, env=env,
                              capture_output=True, text=True)
        if done.returncode:
            raise Failure(f"git {' '.join(args)}: {done.stderr.strip()}")
        return done.stdout.strip()

    @property
    def repo(self):
        if self._repo is None:
            self._repo = self.folder / "repo"
            self._repo.mkdir()
            self.git("init", "--quiet", "--initial-branch=main")
            files = {p.relative_to(PROJECT).as_posix(): p.read_text(encoding="utf-8")
                     for p in sorted(PROJECT.rglob("*")) if p.is_file()}
            for _, change in STEPS:
                if change == "empty":
                    pass
                elif change is not None:
                    files = change(files)
                for name, content in files.items():
                    target = self._repo / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(content.encode("utf-8"))
                for old in self.git("ls-files").splitlines():
                    if old not in files:
                        (self._repo / old).unlink()
                self.git("add", "--all")
                self.git("commit", "--quiet", "--allow-empty", "-m", _)
                self.count += 1
                self.shas.append(self.git("rev-parse", "HEAD"))
        return self._repo

    def sha(self, index):
        self.repo
        return self.shas[index]

    # results of the old commits
    def runs(self, index, failed=None):
        failed = FAILING.get(index, set()) if failed is None else failed
        return [{"test": test, "outcome": "failed" if test in failed else "passed",
                 "duration_s": 0.2 + 0.1 * n} for n, test in enumerate(tests_at(index))]

    def history(self, last=None):
        """The history file of the old results: every commit with a full run."""
        self.repo
        last = len(self.shas) if last is None else last
        records = [{"sha": self.shas[i], "date": self.git("show", "-s", "--format=%cI", self.shas[i]),
                    "full_run": True, "runs": self.runs(i)} for i in range(last)]
        return self.write("history.json", {"commits": records})

    def results(self, index, failed=None, name="results.json"):
        return self.write(name, {"full_run": True, "runs": self.runs(index, failed)})

    def write(self, name, data):
        path = self.folder / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    # tsel
    def tsel(self, *args, code=0):
        """Run the command line in this process; the exit code must be `code`, no traceback may show."""
        from tsel.cli import main
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                found = main([str(a) for a in args])
            except SystemExit as stop:
                found = stop.code
        text = out.getvalue() + err.getvalue()
        need("Traceback" not in text, f"tsel {" ".join(map(str, args[:1]))}: a traceback\n{text[-400:]}")
        if found != code:
            raise Failure(f"tsel {' '.join(map(str, args[:1]))}: exit {found}, expected {code}: {text.strip()[-300:]}")
        return text

    def workspace(self, llm=False, edits=(), tags=True):
        """init and the settings of this project; llm=True keeps the language model on (the fake answers)."""
        self.counter += 1
        ws = self.folder / f"ws{self.counter}"
        self.tsel("init", "--ws", ws, "--repo", self.repo)
        settings = ws / "workspace.toml"
        text = settings.read_text(encoding="utf-8")
        for old, new in (('["CHANGE_ME/**/*.c", "CHANGE_ME/**/*.h"]', '["src/*.c", "src/*.h"]'),
                         ('["CHANGE_ME/**/*.c"]', '["test/*.c"]'),
                         ("enabled = true", f"enabled = {'true' if llm else 'false'}"),
                         ("min_failures = 10", "min_failures = 0"),    # the smoke history has few failures
                         *edits):
            if old not in text:
                raise Failure(f"workspace.toml has no {old!r}")
            text = text.replace(old, new)
        settings.write_text(text, encoding="utf-8")
        if llm and tags:
            (ws / "data" / "catalog" / "tags.yaml").write_text(TAGS, encoding="utf-8")
        return ws

    def config(self, ws):
        from tsel.config import load_config
        return load_config(ws)

    def tools(self, ws):
        from tsel.assembly import build_tools
        return build_tools(self.config(ws))

    def campaign(self, ws, base, head, *extra, budget="100"):
        out = self.folder / f"campaign{self.counter}.json"
        args = ["select", "--ws", ws, "--base", self.sha(base), "--head", self.sha(head), *extra, "--out", out]
        if budget:
            args += ["--budget", budget]
        self.tsel(*args)
        return json.loads(out.read_text(encoding="utf-8"))

    def learned(self, ws, upto=3):
        """Add the tests, record results of the first commits, train: a workspace with an own model."""
        self.tsel("add-tests", "--ws", ws, "--commit", self.sha(0))
        for i in range(upto):
            self.tsel("update", "--ws", ws, "--commit", self.sha(i), "--results", self.results(i), "--no-train")
        need("model" in self.tsel("train", "--ws", ws), "train gave no model")


TAGS = """tags:
  - name: calc
    description: arithmetic helpers (limits, averages, scaling)
  - name: sensor
    description: reading and filtering the sensor samples
  - name: logging
    description: text output
"""


class FakeLlm:
    """Stands in for the model server: answers by what the prompt is about."""
    name, version = "smoke_fake", "1"

    def __init__(self, *_):
        pass

    @classmethod
    def from_settings(cls, config):
        return cls()

    def complete(self, prompt):
        if '"suggested_tags"' in prompt:
            where = prompt.split("The test case is", 1)[1].split("\n", 1)[0]
            tags = ["sensor", "calc"] if "test_sensor" in where else ["calc"]
            return json.dumps({"main": tags[:1], "slight": tags[1:], "suggested_tags": []})
        if "no_functional_change" in prompt:
            main = [tag for tag, file in (("calc", "src/calc.c"), ("sensor", "src/sensor.c"),
                                          ("logging", "src/log.c")) if file in prompt]
            return json.dumps({"main": main, "slight": [], "no_functional_change": not main})
        return json.dumps({"main": [], "slight": []})


@contextlib.contextmanager
def fake_llm():
    from tsel import registry
    old = registry.MODULES["llm"]["local_llama"]
    registry.MODULES["llm"]["local_llama"] = f"{__name__}:FakeLlm"
    try:
        yield
    finally:
        registry.MODULES["llm"]["local_llama"] = old


# ---------------------------------------------------------------- the checks

CHECKS = []


def check(name, fast=True):
    def register(function):
        CHECKS.append((name, function, fast))
        return function
    return register


# --- interfaces: one module each, called directly

@check("vcs/git_cli")
def _(w):
    from tsel.ports.vcs import VcsError
    vcs = w.tools(w.workspace()).vcs
    same(len(vcs.commits(w.sha(0), w.sha(2))), 2, "commits between two")
    same(len(vcs.main_commits(w.sha(7))), 8, "main commits")
    same([(f.path, f.status) for f in vcs.diff(w.sha(0), w.sha(1)).files], [("src/calc.c", "modified")], "diff")
    need(vcs.diff(w.sha(5), w.sha(6)).files == [], "an empty commit has an empty diff")
    need({"src/calc.c", "test/test_calc.c"} <= {f.path for f in vcs.files_at(w.sha(0)).files}, "files_at")
    need(vcs.is_on_main(w.sha(3)), "is_on_main")
    try:
        vcs.commit("0" * 40)
    except VcsError:
        return
    raise Failure("an unknown commit gave no VcsError")


@check("files/globs")
def _(w):
    tools = w.tools(w.workspace())
    listed = tools.files.list_files([f.path for f in tools.vcs.files_at(w.sha(0)).files])
    same(sorted(listed.sources), ["src/calc.c", "src/calc.h", "src/log.c", "src/log.h", "src/sensor.c", "src/sensor.h"],
         "sources")
    same(sorted(listed.tests), [CALC, SENSOR], "test files")


@check("code/parser c_raw")
def _(w):
    tools = w.tools(w.workspace())
    files = {f.path: f.content for f in tools.vcs.files_at(w.sha(0)).files}
    facts = tools.parser.parse_file("src/calc.c", files["src/calc.c"])
    same(sorted(e.name for e in facts.entities if e.kind == "function"), ["average", "clamp", "scale"], "functions")
    need(any(m.name == "clamp" and m.usage == "call" for m in facts.mentions), "scale's call of clamp not seen")
    sensor = tools.parser.parse_file("src/sensor.c", files["src/sensor.c"])
    need(any(e.kind == "isr" and e.name == "ADC_IRQHandler" for e in sensor.entities), "the interrupt handler")
    found = tools.parser.parse_file(CALC, files[CALC], True)
    same(sorted(t.name for t in found.tests), ["test_average_basic", "test_clamp_limits", "test_scale_range"], "tests")
    need(all(t.id.startswith(f"{CALC}::") for t in found.tests), "test ids are file::name")


@check("code/graph + by_hash")
def _(w):
    from tsel.pipelines.analysis import facts_at
    tools = w.tools(w.workspace())
    _, first = facts_at(tools, w.sha(0))
    _, real = facts_at(tools, w.sha(1))
    _, comment = facts_at(tools, w.sha(2))
    index = tools.indexer.build_index(first)
    by_name = {e.name: e.key for e in index.entities}
    need(any(r.source == by_name["scale"] and r.target == by_name["clamp"] and r.kind == "calls"
             for r in index.references), "no edge scale -> clamp")
    need(by_name["scale"] in index.referenced_by.get(by_name["clamp"], []), "the reverse graph")
    need(by_name["log_write"] not in index.test_map, "log_write is reached by no test")
    diff = tools.vcs.diff(w.sha(0), w.sha(1))
    same([e.name for e in tools.locator.changed_entities(first, real, diff)], ["clamp"], "changed entities")
    diff = tools.vcs.diff(w.sha(1), w.sha(2))
    same(tools.locator.changed_entities(real, comment, diff), [], "a comment changes no entity")


@check("store/local_files")
def _(w):
    from datetime import datetime, timezone
    from tsel import types as t
    store = w.tools(w.workspace()).store
    store.put_tests([t.TestCase("a.c::one", "one", "a.c", ["x"]), t.TestCase("a.c::two", "two", "a.c")])
    store.mark_inactive(["a.c::two"])
    same([x.id for x in store.tests(active_only=True)], ["a.c::one"], "active tests")
    same(store.get_test("a.c::two").active, False, "inactive test kept")
    day = datetime(2030, 1, 1, tzinfo=timezone.utc)
    store.add_runs([t.TestRun("a.c::one", "c1", day, "failed", 1.0), t.TestRun("a.c::one", "c2", day, "passed", 1.0)])
    same(len(store.runs()), 2, "runs")
    store.put_round(t.Round("c1", day))
    same(store.get_round("c1").commit, "c1", "round")
    version = store.put_model(b"blob", t.ModelMeta("m", "1"))
    same((store.get_model(version), store.latest()), (b"blob", version), "model")
    store.put("key", b"value")
    same(store.get("key"), b"value", "cache")
    need(store.get("missing") is None, "a missing cache key gives None")
    store.put_tagset(t.TagSet([t.Tag("x", "an x")]))
    same([x.name for x in store.tagset().tags], ["x"], "tag set")
    state = store.state()
    store.set_state(t.State(current_model=version, **{k: v for k, v in vars(state).items() if k != "current_model"}))
    same(store.state().current_model, version, "state")


@check("history/history_json + simulated_json")
def _(w):
    from tsel.ports.history import HistoryError
    from tsel.assembly import build_history
    config = w.config(w.workspace())
    records = list(build_history(config, w.history()).commits())
    same((len(records), records[0].full_run, len(records[1].runs)), (8, True, 5), "records")
    bad = w.write("bad.json", {"nothing": []})
    try:
        list(build_history(config, bad).commits())
    except HistoryError:
        return
    raise Failure("a file of the wrong shape gave no HistoryError")


@check("llm/tagger with a scripted model")
def _(w):
    from tsel import types as t
    from tsel.modules.llm.llm_tagger import LlmTagger
    tagset = t.TagSet([t.Tag("calc", "arithmetic"), t.Tag("sensor", "samples")])
    tagger = LlmTagger(FakeLlm())
    case = t.TestCase(CLAMP, "test_clamp_limits", CALC)
    source = (PROJECT / CALC).read_text(encoding="utf-8")
    same(tagger.tag_test(case, source, tagset).tags, ["calc"], "test tags")
    answers = ["no json here"] + ['{"main": ["calc", "invented"], "slight": [], "suggested_tags": []}'] * 9
    scripted = LlmTagger(type("Scripted", (), {"name": "s", "version": "1",
                                               "complete": lambda self, prompt: answers.pop(0)})())
    same(scripted.tag_test(case, source, tagset).tags, ["calc"], "unreadable answer asked again, unknown name dropped")


@check("features/columns of a change")
def _(w):
    from tsel.pipelines.select import select
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    rnd = select(w.tools(ws), w.sha(0), w.sha(1), 100.0)
    columns = set(rnd.features.columns)
    need({"distance_min", "static_path"} <= columns, f"graph inputs missing: {sorted(columns)[:8]}")
    same(len(rnd.features.tests), 5, "one row per active test")
    near = dict(zip(rnd.features.tests, rnd.features.values))
    row = dict(zip(rnd.features.columns, near[CLAMP]))
    same(row["distance_min"], 1.0, "a test that uses the changed function")
    need(dict(zip(rnd.features.columns, near[INIT]))["distance_min"] != 1.0, "test_sensor_init is further away")


def _synthetic():
    import random
    from tsel import types as t
    rng = random.Random(1)
    values, labels = [], []
    for i in range(600):
        near = float(i % 10 == 0)
        values.append([near, rng.random()])
        labels.append(rng.random() < (0.5 if near else 0.02))
    table = t.FeatureTable(["near", "age"], [f"a.c::t{i}" for i in range(600)], values)
    return table, labels, [1.0] * 600


def _model_check(name):
    def run(w):
        import statistics
        from tsel import registry
        model = registry.create("risk", name, ["near", "age"], "none")
        table, labels, weights = _synthetic()
        blob = model.train(table, labels, weights)
        found = model.predict(blob, table)
        same(list(found), table.tests, "one risk per row")
        need(all(0.0 <= r <= 1.0 for r in found.values()), "risks are in 0..1")
        near = statistics.fmean(r for r, row in zip(found.values(), table.values) if row[0] == 1.0)
        far = statistics.fmean(r for r, row in zip(found.values(), table.values) if row[0] == 0.0)
        need(near > 3 * far, f"the model did not learn: near {near:.3f}, far {far:.3f}")
    return run


check("risk/xgboost")(_model_check("xgboost"))
check("risk/logreg")(_model_check("logreg"))


@check("risk/fixed score, gate, merger")
def _(w):
    from tsel import types as t
    from tsel.modules.risk.fixed_score import FixedScore
    from tsel.modules.risk.min_runs import MinRuns
    from tsel.modules.risk.union import Union
    table = t.FeatureTable(["static_path", "distance_min"], ["near", "far", "none"],
                           [[1.0, 1.0], [1.0, 4.0], [0.0, None]])
    risks = FixedScore().risk(table)
    same(risks, {"near": 1.0, "far": 0.25, "none": 0.0}, "fixed score = 1 / distance")
    run = t.TestRun("a", "c", datetime(2030, 1, 1, tzinfo=timezone.utc), "failed", 1.0)
    same(MinRuns(1, 2).split(["a"], [run]), ([], ["a"]), "fewer failures than min_failures: nothing has history")
    same(MinRuns(1, 1).split(["a", "b"], [run]), (["a"], ["b"]), "history of a only")
    same(Union().merge({"a": 0.5}, {"b": 0.1}), {"a": 0.5, "b": 0.1}, "merge")
    try:
        Union().merge({"a": 0.5}, {"a": 0.1})
    except ValueError:
        return
    raise Failure("the same test in both risk lists was merged")


@check("campaign/threshold_budget")
def _(w):
    from tsel import types as t
    from tsel.modules.campaign.threshold_budget import ThresholdBudget
    settings = t.CampaignSettings(theta_lo=0.1, theta_hi=0.8)
    risks = {"a": 0.5, "b": 0.4, "c": 0.6, "d": 0.05, "e": 0.9}
    seconds = {"a": 5.0, "b": 5.0, "c": 20.0, "d": 1.0, "e": 2.0}
    built = ThresholdBudget().build(risks, seconds, 12, settings)
    same([i.test for i in built.items], ["e", "a", "b"], "theta_hi runs always, then by efficiency within the budget")
    need("d" not in [i.test for i in ThresholdBudget().build(risks, seconds, 1000, settings).items],
         "below theta_lo is never chosen")
    same(ThresholdBudget().build(risks, seconds, 0, settings.__class__(theta_lo=0.1, theta_hi=2.0)).items, [],
         "budget 0 chooses nothing")
    changes = [(risks, seconds)] * 3
    low = ThresholdBudget().average_threshold(changes, 0.05, settings)
    high = ThresholdBudget().average_threshold(changes, 0.5, settings)
    need(high <= low, "a larger target share gives a lower threshold")


# --- the command line, following MANUAL.md and HANDBOOK.md

@check("cli/init, add-tests")
def _(w):
    ws = w.workspace()
    need((ws / "workspace.toml").exists() and (ws / "data" / "catalog" / "tags.yaml").exists(), "workspace files")
    w.tsel("init", "--ws", ws, "--repo", w.repo, code=1)                    # not over an existing one
    need("5 active" in w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0)), "5 tests at the start")
    need("5 active" in w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0)), "add-tests twice")
    need("6 active" in w.tsel("add-tests", "--ws", ws, "--commit", w.sha(4)), "a new test is added")
    text = w.tsel("add-tests", "--ws", ws, "--commit", w.sha(7))
    need("5 active" in text and "1 now inactive" in text, f"a removed test goes inactive: {text.strip()}")
    need("test_sensor_init" in (ws / "data" / "catalog" / "tests.yaml").read_text(encoding="utf-8"),
         "the removed test stays in the catalog")
    w.tsel("add-tests", "--ws", ws)                                         # the tip of main


@check("cli/select cold start, LLM off")
def _(w):
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    found = w.campaign(ws, 0, 1)
    same(found["model_version"], None, "no model: the fixed score")
    tests = [i["test"] for i in found["tests"]]
    need(tests[0] == CLAMP and SCALE in tests, f"the tests of clamp come first: {tests}")
    need(all(set(i) >= {"test", "risk", "duration_s", "efficiency"} for i in found["tests"]), "campaign fields")
    need(not any("log" in t for t in tests), "a test that cannot reach the change is not chosen")
    same(w.campaign(ws, 0, 1)["tests"], found["tests"], "the same select twice gives the same campaign")
    text = w.tsel("select", "--ws", ws, "--base", w.sha(0), "--head", w.sha(3))
    need("average mode" in text and list((ws / "reports").glob("campaign-*.json")), "average mode, default file")
    recall = w.campaign(ws, 0, 3, "--recall")
    same(recall["recall"], True, "recall flag")
    need(recall["tests"], "recall mode still predicts")


@check("cli/select edge changes")
def _(w):
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    same(w.campaign(ws, 1, 2)["tests"], [], "a comment only change: nothing to run")
    same(w.campaign(ws, 5, 6)["tests"], [], "an empty commit: nothing to run")
    many = w.campaign(ws, 0, 5)["tests"]
    need({CLAMP, READS} <= {i["test"] for i in many}, "a change of several files reaches the tests of all")
    w.tsel("select", "--ws", ws, "--base", w.sha(0), "--head", "0" * 40, "--budget", "5", code=1)
    w.tsel("select", "--ws", ws, "--base", w.sha(0), "--head", w.sha(1), "--budget", "-1", code=1)


@check("cli/update, train, select with the own model")
def _(w):
    ws = w.workspace()
    w.learned(ws)
    found = w.campaign(ws, 0, 1)
    need(found["model_version"] not in (None, "default"), "the own model scores after training")
    need(CLAMP in [i["test"] for i in found["tests"]], "the test that failed before is chosen")
    text = w.tsel("update", "--ws", ws, "--commit", w.sha(4), "--results", w.results(4))
    need("runs recorded" in text and "model" in text, "update retrains")
    w.tsel("update", "--ws", ws, "--commit", w.sha(5), "--results", w.results(5), "--no-train")
    shutil.rmtree(ws / "data" / "cache")                                    # the cache can always be deleted
    same(w.campaign(ws, 0, 1)["tests"][0]["test"], CLAMP, "after deleting the cache")


@check("cli/no failures yet, passes only")
def _(w):
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    w.tsel("update", "--ws", ws, "--commit", w.sha(0), "--results", w.results(0, set()))
    need(w.campaign(ws, 0, 1)["tests"], "a campaign still comes without any failure in the history")


@check("cli/results file errors")
def _(w):
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    bad = w.write("bad_results.json", {"runs": [{"test": "no/such.c::t", "outcome": "maybe"}]})
    w.tsel("update", "--ws", ws, "--commit", w.sha(0), "--results", bad, code=1)
    w.tsel("update", "--ws", ws, "--commit", w.sha(0), "--results", w.folder / "missing.json", code=1)


@check("cli/import, replay")
def _(w):
    ws = w.workspace()
    history = w.history()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    need("8 commits imported" in w.tsel("import", "--ws", ws, "--history", history), "import")
    need("0 commits imported" in w.tsel("import", "--ws", ws, "--history", history), "import twice")
    other = w.workspace()
    text = w.tsel("replay", "--ws", other, "--history", w.history(5), "--budget", "100", "--warmup", "2",
                  "--train-every", "3")
    need("5 commits" in text and "predicted" in text, f"replay: {text.strip()}")
    w.tsel("replay", "--ws", other, "--history", w.folder / "missing.json", code=1)


@check("cli/evaluate, short", fast=False)
def _(w):
    ws = w.workspace()
    out = w.folder / "evaluation"
    text = w.tsel("evaluate", "--ws", ws, "--history", w.history(), "--test-share", "0.5", "--blocks", "1",
                  "--budgets", "50", "--budget", "50", "--out", out)
    table = (out / "results.md").read_text(encoding="utf-8")
    need("run all" in table and "fixed score" in table and "random" in table, "baselines in the tables")
    need("model" in table, "the model in the tables")
    need("tables in" in text, "evaluate says where the tables are")


@check("cli/exploration slice")
def _(w):
    ws = w.workspace(edits=(("explore_share = 0 ", "explore_share = 1.0 "),))
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    w.tsel("update", "--ws", ws, "--commit", w.sha(0), "--results", w.results(0), "--no-train")   # gives durations
    found = w.campaign(ws, 0, 1, budget="1")
    need(found.get("exploration", {}).get("tests"), f"extra random tests expected: {found}")
    same(w.campaign(ws, 0, 1, budget="1")["exploration"], found["exploration"], "the draw is repeatable")
    ran = [i["test"] for i in found["tests"] + found["exploration"]["tests"]]
    partial = w.write("partial.json", {"full_run": False, "runs": [
        {"test": t, "outcome": "failed" if t in FAILING[1] else "passed", "duration_s": 0.3} for t in ran]})
    w.tsel("update", "--ws", ws, "--commit", w.sha(1), "--results", partial, "--no-train")
    need("changes with exploration" in w.tsel("exploration", "--ws", ws), "the estimate")


@check("cli/LLM on, scripted model")
def _(w):
    with fake_llm():
        ws = w.workspace(llm=True)
        w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
        tests = (ws / "data" / "catalog" / "tests.yaml").read_text(encoding="utf-8")
        need("sensor" in tests and "calc" in tests, "tests are tagged")
        cold = w.campaign(ws, 0, 1)
        same(cold["model_version"], "default", "the built-in model scores a new workspace")
        need(CLAMP in [i["test"] for i in cold["tests"]], "the test of clamp is chosen")
        w.tsel("update", "--ws", ws, "--commit", w.sha(1), "--results", w.results(1))
        need(w.campaign(ws, 0, 3)["tests"], "a campaign with tags and history")
    ws2 = w.workspace(llm=False)                                            # one mode per workspace
    w.learned(ws2, 2)
    settings = ws2 / "workspace.toml"
    settings.write_text(settings.read_text(encoding="utf-8").replace("enabled = false", "enabled = true"),
                        encoding="utf-8")
    need("new workspace" in w.tsel("train", "--ws", ws2, code=1), "switching the mode of a used workspace is refused")


@check("cli/LLM server not running")
def _(w):
    ws = w.workspace(llm=True, edits=(('url = "http://127.0.0.1:8080"', 'url = "http://127.0.0.1:9"'),))
    text = w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0), code=1)
    need("tsel:" in text, f"a clean message: {text.strip()}")


@check("cli/settings and wrong use")
def _(w):
    ws = w.workspace()
    w.tsel("select", "--ws", w.folder / "nowhere", "--base", "a", "--head", "b", code=1)
    w.tsel("add-tests", "--ws", w.folder / "nowhere", code=1)
    w.tsel("train", "--ws", ws, code=0)                                     # nothing to train on is not an error
    w.tsel("select", "--ws", ws, code=2)                                    # missing arguments
    w.tsel(code=2)
    settings = ws / "workspace.toml"
    original = settings.read_text(encoding="utf-8")
    settings.write_text(original.replace('risk = "xgboost"', 'risk = "nonsense"'), encoding="utf-8")
    need("nonsense" in w.tsel("train", "--ws", ws, code=1), "an unknown module is named")
    settings.write_text(original + "\n[campaign\n", encoding="utf-8")
    w.tsel("train", "--ws", ws, code=1)                                     # broken toml
    settings.write_text(original.replace("theta_lo = 0.001", "theta_lo = -3"), encoding="utf-8")
    w.tsel("select", "--ws", ws, "--base", w.sha(0), "--head", w.sha(1), "--budget", "5", code=1)
    settings.write_text(original.replace('tests = ["test/*.c"]', 'tests = ["nothing/*.c"]'), encoding="utf-8")
    need("0 active" in w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0)), "wrong test patterns give 0 active tests")


@check("cli/not a git repository")
def _(w):
    empty = w.folder / "plain"
    empty.mkdir(exist_ok=True)
    ws = w.folder / "ws_plain"
    w.tsel("init", "--ws", ws, "--repo", empty)
    w.tsel("add-tests", "--ws", ws, code=1)


@check("cli/python -m tsel in a new process")
def _(w):
    done = subprocess.run([sys.executable, "-m", "tsel", "--help"], capture_output=True, text=True, cwd=w.folder,
                          env=dict(os.environ, PYTHONPATH=str(ROOT / "src")))
    need(done.returncode == 0 and "select" in done.stdout, f"--help: {done.stderr[-200:]}")
    done = subprocess.run([sys.executable, "-m", "tsel", "select"], capture_output=True, text=True, cwd=w.folder,
                          env=dict(os.environ, PYTHONPATH=str(ROOT / "src")))
    same(done.returncode, 2, "exit code of wrong arguments")


@check("snapshots/intermediates of a run")
def _(w):
    ws = w.workspace()
    w.tsel("add-tests", "--ws", ws, "--commit", w.sha(0))
    w.campaign(ws, 0, 1)
    need(any((ws / "intermediates").iterdir()), "select leaves its steps in intermediates/")


@check("contract/interface tests of tests/contract", fast=False)
def _(w):
    done = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests/contract", "-t", "."],
                          cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=str(ROOT / "src")))
    need(done.returncode == 0, "failed:\n" + done.stderr[-400:])


# ---------------------------------------------------------------- the runner

def selected(args):
    chosen = []
    for name, function, fast in CHECKS:
        if args.fast and not fast:
            continue
        if args.only and not any(fnmatch.fnmatch(name, p if any(c in p for c in "*?[") else f"*{p}*")
                                 for p in args.only):
            continue
        chosen.append((name, function))
    return chosen


def main(argv=None):
    parser = argparse.ArgumentParser(description="Quick functional check of tsel.")
    parser.add_argument("--list", action="store_true", help="list the checks and stop")
    parser.add_argument("--only", nargs="+", metavar="PATTERN", help="only checks whose name matches")
    parser.add_argument("--fast", action="store_true", help="skip the slower checks (evaluate, contract tests)")
    parser.add_argument("--keep", action="store_true", help="keep the temporary folder, print its path")
    args = parser.parse_args(argv)
    chosen = selected(args)
    if args.list:
        for name, _, fast in CHECKS:
            print(f"{name}{'' if fast else '  (slow)'}")
        return 0
    if not chosen:
        print("no check matches")
        return 1
    world = World(args.keep)
    failed = 0
    started = time.perf_counter()
    try:
        for name, function in chosen:
            begin = time.perf_counter()
            reason = None
            try:
                function(world)
            except Failure as error:
                reason = str(error)
            except Exception as error:                                      # a crash is a failure too
                frame = traceback.extract_tb(error.__traceback__)[-1]
                reason = f"{type(error).__name__}: {error} ({Path(frame.filename).name}:{frame.lineno})"
            seconds = time.perf_counter() - begin
            if reason is None:
                print(f"OK   {name} ({seconds:.1f} s)")
            else:
                failed += 1
                print(f"FAIL {name} ({seconds:.1f} s)")
                print("     " + " ".join(reason.split())[:400])
            sys.stdout.flush()
    finally:
        world.close()
        if args.keep:
            print(f"kept {world.folder}")
    print(f"{len(chosen)} checks, {len(chosen) - failed} ok, {failed} failed, {time.perf_counter() - started:.0f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
