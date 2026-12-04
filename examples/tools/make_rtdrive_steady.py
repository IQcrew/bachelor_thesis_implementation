"""Generate rtdrive as a finished library whose pull requests change source code.

The first commit holds the whole library and its tests (the last state of make_rtdrive.py).
Then follow PULL_REQUESTS pull requests that change src/ only. Each makes a few harmless rewrites
(the same spread of sizes for every kind) and is one of:
  tidy      nothing else, behaves as before
  change    also one fault that no test notices; taken back some pull requests later
  bug       also one to four faults that make tests fail
  fix       also puts the lines of the open bug back (at once, or one or two pull requests later)
Those numbered in NEW_TEST_AT also add a test, which was held back from the first commit.

First every single fault of the library is tried on its own (kept in --screen), so that bugs can
be chosen to break mostly one or two tests, now and then more, never more than half of them.
Every commit is built and tested here, and the results are written as the history file; each of its
entries has an extra "generated" field with the kind. Same seed, same pull requests.

    python make_rtdrive_steady.py [--out ../rtdrive] [--history ../history/rtdrive.history.json]
                                  [--screen ../_build/rtdrive.screen.json] [--seed 1] [--force]
"""
import argparse
import datetime as dt
import json
import os
import queue
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
import collect_history
import make_rtdrive
from simulate.accept import Result
from simulate.faults import apply, find_faults
from simulate.repo import Repo

HERE = Path(__file__).resolve().parent
PROJECT = collect_history.PROJECTS["rtdrive"]
PULL_REQUESTS = 800
HELD_BACK = tuple((f"test/{name}.c", -1) for name in (
    "unit/test_control", "driver/test_gpio", "unit/test_filter", "driver/test_pwm",
    "unit/test_trig", "driver/test_adc", "unit/test_svm", "driver/test_dma"))
NEW_TEST_AT = (50, 150, 250, 350, 450, 550, 650, 750)
BUG_SHARE = 0.75             # of the pull requests while no bug is open
CHANGE_SHARE = 0.3          # of the others while no bug is open
FIX_DELAY = ((0, 0.75), (1, 0.17), (2, 0.08))       # pull requests between a bug and its fix
SIZES = ((1, 0.45), (2, 0.25), (3, 0.15), (5, 0.1), (8, 0.05))      # harmless rewrites per pull request
# how many tests a bug breaks: fewest, most, share of the bugs
BREAKS = ((1, 2, 0.75), (3, 5, 0.14), (6, 15, 0.08), (16, 55, 0.03))
MAX_FAIL_FRACTION = 0.5
TRIES = 8
WORKERS = 8

# behaviour stays: more parentheses around a value or a condition
_TIDY = [re.compile(p) for p in (
    r"^(\s*return )(?!\()([^;]+)(;\s*)$",
    r"^(\s*(?:[A-Za-z_]\w*)(?:(?:->|\.)\w+|\[[^\]]*\])* = )(?![({])([^;{}]*[-+*/&|<>?][^;{}]*)(;\s*)$",
    r"^(\s*(?:\} else )?if \()(?!\()(.*(?:[<>=!]=|&&|\|\|| [<>] ).*)(\) \{\s*)$",
)]


_UNTIDY = [re.compile(p) for p in (
    r"^(\s*return )\((.+)\)(;\s*)$",
    r"^(\s*(?:[A-Za-z_]\w*)(?:(?:->|\.)\w+|\[[^\]]*\])* = )\((.+)\)(;\s*)$",
    r"^(\s*(?:\} else )?if \()\((.+)\)(\) \{\s*)$",
)]


def tidy_lines(text: str) -> list[tuple[int, str]]:
    found = []
    for number, line in enumerate(text.split("\n"), 1):
        for pattern in _TIDY:
            match = pattern.match(line)
            if match and "//" not in line and "/*" not in line:
                found.append((number, f"{match[1]}({match[2]}){match[3]}"))
        for pattern in _UNTIDY:
            match = pattern.match(line)
            if match and "//" not in line and "/*" not in line and _balanced(match[2]):
                found.append((number, f"{match[1]}{match[2]}{match[3]}"))
    return found


def _balanced(inner: str) -> bool:
    """The parentheses around `inner` belong together."""
    depth = 0
    for char in inner:
        depth += {"(": 1, ")": -1}.get(char, 0)
        if depth < 0:
            return False
    return depth == 0


def take_test(text: str, which: int) -> tuple[str, str]:
    """(the file without one of its tests, the name of that test)."""
    names = re.findall(r"T_RUN\((\w+)\);", text)
    name = names[which]
    without = re.sub(rf"\nstatic void {name}\(void\)\n\{{\n.*?\n\}}\n", "", text, count=1, flags=re.S)
    without = re.sub(rf"\n[ \t]*T_RUN\({name}\);", "", without, count=1)
    if name in without:
        sys.exit(f"cannot take {name} out")
    return without, name


class Builder:
    """Builds a commit in one folder that is kept: only changed files are compiled again, and the
    test programs are linked and run side by side. Gives what simulate.run.Build gives."""

    def __init__(self, cc: str, repo: Repo, root: Path):
        self.cc, self.repo, self.root, self.sha = cc, repo, root, None
        self.includes = [arg for inc in PROJECT["includes"] for arg in ("-I", inc)]
        self.stale = set()                      # sources whose object does not match the file
        self.results = {}                       # sha -> {test id: (outcome, seconds)}

    @staticmethod
    def obj(source: str) -> str:
        return "_obj/" + source.replace("/", "_")[:-2] + ".o"

    def cc_run(self, args: list[str]) -> bool:
        return subprocess.run([self.cc, *args], cwd=self.root, capture_output=True).returncode == 0

    def run(self, sha: str) -> tuple[Result, int]:
        if self.sha is None:
            shutil.rmtree(self.root, ignore_errors=True)
            collect_history.checkout(self.repo.path, sha, self.root)
            (self.root / "_obj").mkdir()
            changed = collect_history.tree_files(self.root)
        else:
            changed = self.repo.changed_files(self.sha, sha)
            for path in changed:
                (self.root / path).write_bytes(self.repo.read(sha, path))
        self.sha = sha
        files = collect_history.tree_files(self.root)
        tests = [f for f in files if re.match(PROJECT["tests"], f)]
        sources = [f for f in files if re.match(PROJECT["sources"], f)]
        self.stale |= {f for f in changed if f in sources or f in tests}
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            def compile_one(source):
                ok = self.cc_run([*PROJECT["flags"], *self.includes, "-c", source, "-o", self.obj(source)])
                return source, ok
            todo = sorted(self.stale)
            broken = [source for source, ok in pool.map(compile_one, todo) if not ok]
            if broken:
                return Result({}), len(broken)
            relink = tests if self.stale & set(sources) else sorted(self.stale)
            self.stale = set()
            objects = [self.obj(s) for s in sources]

            def link(test):
                return self.cc_run([self.obj(test), *objects, "-o", self.obj(test)[:-2] + ".exe", "-lm"])
            if not all(pool.map(link, relink)):
                self.stale = set(relink)
                return Result({}), 1

            def execute(test):
                return test, collect_history.run_program(self.root, test, self.obj(test)[:-2] + ".exe")
        # one program at a time, so that durations are not disturbed
        results = {f"{test}::{name}": found for test, names in map(execute, tests)
                   for name, found in names.items()}
        outcomes = {test: outcome for test, (outcome, _) in results.items()}
        self.results[sha] = results
        expected = sum(len(re.findall(r"T_RUN\(\w+\);", (self.root / f).read_text("utf-8"))) for f in tests)
        if len(outcomes) < expected:            # a crash took tests with it
            return Result(outcomes), 1
        return Result(outcomes), 0


def draw(rng: random.Random, weighted) -> int:
    return rng.choices([v for v, _ in weighted], [w for _, w in weighted])[0]


class Generator:
    def __init__(self, repo: Path, work: Path, seed: int, cc: str):
        self.repo, self.work, self.cc = Repo(repo), work, cc
        self.builder = Builder(cc, self.repo, work / "tree")
        self.rng = random.Random(seed)
        self.when = dt.datetime(2025, 9, 1, 9, 0, tzinfo=dt.timezone.utc)

    def write_first(self) -> dict[str, str]:
        """The first commit; returns the full test files that were cut."""
        commits = make_rtdrive.read_commits()
        order = {key: i for i, (key, _) in enumerate(commits)}
        files, full = {}, {}
        for path in sorted(make_rtdrive.TEMPLATE.rglob("*")):
            if path.is_file():
                rel = path.relative_to(make_rtdrive.TEMPLATE).as_posix()
                content = make_rtdrive.render(path.read_text("utf-8"), rel, len(order) - 1, order, set())
                if content is not None:
                    files[rel] = content.replace("@SIN_TABLE@", make_rtdrive.sine_table())
        for rel, which in HELD_BACK:
            full[rel] = files[rel]
            files[rel], _ = take_test(files[rel], which)
        self.repo.path.mkdir(parents=True)
        make_rtdrive.git(self.repo.path, "init", "-q", "-b", "main")
        make_rtdrive.git(self.repo.path, "config", "core.autocrlf", "false")
        for rel, content in files.items():
            target = self.repo.path / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
        env = os.environ | {
            f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
            for key, value in (("NAME", make_rtdrive.AUTHOR[0]), ("EMAIL", make_rtdrive.AUTHOR[1]),
                               ("DATE", self.when.isoformat()))}
        make_rtdrive.git(self.repo.path, "add", "-A")
        make_rtdrive.git(self.repo.path, "-c", "commit.gpgsign=false", "commit", "-q", "-m",
                         "Library and tests", env=env)
        return full

    def run(self, sha: str):
        return self.builder.run(sha)

    def head(self) -> str:
        return self.repo._text("rev-parse", "HEAD")

    def read(self, path: str) -> str:
        return self.repo.read("HEAD", path).decode("utf-8")

    def commit_of(self, files: dict[str, str], message: str) -> str:
        head = self.head()
        return self.repo.write_commit(head, {p: t.encode("utf-8") for p, t in files.items()},
                                      head, self.when, message)

    def accept(self, sha: str) -> None:
        self.repo._git("update-ref", "refs/heads/main", sha)
        self.repo._git("reset", "-q", "--hard", sha)

    def sources(self) -> list[str]:
        return [f for f in self.repo._text("ls-files", "src").splitlines() if f.endswith(".c")]


def screen(gen: Generator, out: Path) -> list[dict]:
    """Try every single fault of the first commit; [{path, line, old, new, failed}] of those that
    build and run all tests."""
    base = gen.head()
    key = f"{base}"
    if out.exists():
        kept = json.loads(out.read_text("utf-8"))
        if kept["base"] == key:
            return kept["faults"]
    candidates = []
    for path in gen.sources():
        text = gen.read(path)
        lines = text.split("\n")
        for fault in find_faults(text):
            if fault.text != lines[fault.line - 1]:
                candidates.append((path, text, fault))
    builders = queue.Queue()
    for i in range(WORKERS):
        builder = Builder(gen.cc, gen.repo, gen.work / f"screen{i}")
        builder.run(base)
        builders.put(builder)
    done = []

    def one(candidate):
        path, text, fault = candidate
        sha = gen.repo.write_commit(base, {path: apply(text, fault).encode("utf-8")}, base, gen.when, "screen")
        builder = builders.get()
        try:
            result, broken = builder.run(sha)
            builder.results.clear()
        finally:
            builders.put(builder)
        done.append(1)
        if len(done) % 50 == 0:
            print(f"screened {len(done)}/{len(candidates)}", flush=True)
        if broken or not result.outcomes:
            return None
        return {"path": path, "line": fault.line, "old": text.split("\n")[fault.line - 1], "new": fault.text,
                "failed": sorted(t for t, o in result.outcomes.items() if o == "failed")}

    with ThreadPoolExecutor(WORKERS) as pool:
        faults = [f for f in pool.map(one, candidates) if f]
    for i in range(WORKERS):
        shutil.rmtree(gen.work / f"screen{i}", ignore_errors=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"base": key, "faults": faults}), encoding="utf-8")
    return faults


class Plan:
    """The pull requests, one at a time, on top of the current head."""

    def __init__(self, gen: Generator, faults: list[dict]):
        self.gen, self.rng = gen, gen.rng
        self.silent = [f for f in faults if not f["failed"]]
        self.loud = [f for f in faults if f["failed"]]
        self.bug: dict[tuple, str] = {}         # (path, line) -> the line before the bug
        self.changes: dict[tuple, str] = {}     # the same for the unnoticed faults
        self.wait = 0

    def usable(self, fault: dict, files: dict) -> bool:
        spot = fault["path"], fault["line"]
        return (spot not in self.bug and spot not in self.changes
                and self.lines(files, fault["path"])[fault["line"] - 1] == fault["old"])

    def lines(self, files: dict, path: str) -> list[str]:
        if path not in files:
            files[path] = self.gen.read(path).split("\n")
        return files[path]

    def put(self, files: dict, path: str, line: int, new: str) -> str:
        lines = self.lines(files, path)
        old, lines[line - 1] = lines[line - 1], new
        return old

    def tidy(self, files: dict) -> None:
        sources = self.gen.sources()
        random.Random(7).shuffle(sources)                       # which files are the busy ones
        weights = [1 / (i + 1) ** 0.7 for i in range(len(sources))]
        for _ in range(draw(self.rng, SIZES)):
            path = self.rng.choices(sources, weights)[0]
            options = [(n, new) for n, new in tidy_lines("\n".join(self.lines(files, path)))
                       if (path, n) not in self.bug and (path, n) not in self.changes]
            if options:
                line, new = self.rng.choice(options)
                self.put(files, path, line, new)

    def add_bug(self, files: dict) -> list[dict]:
        """One to four faults whose failing tests, taken together, are as many as drawn."""
        low, high, _ = self.rng.choices(BREAKS, [w for *_, w in BREAKS])[0]
        usable = [f for f in self.loud if self.usable(f, files) and len(f["failed"]) <= high]
        self.rng.shuffle(usable)
        # a fault that is in the range on its own, mostly; several together now and then
        alone = [f for f in usable if len(f["failed"]) >= low]
        chosen, failed = [], set()
        if alone and (low == 1 or self.rng.random() < 0.7):
            chosen, failed = [alone[0]], set(alone[0]["failed"])
        else:
            for fault in sorted(usable, key=lambda f: -len(f["failed"])
                                + self.rng.random() * max(2, low)):
                union = failed | set(fault["failed"])
                if len(union) > high or union == failed:
                    continue
                if any((c["path"], c["line"]) == (fault["path"], fault["line"]) for c in chosen):
                    continue
                chosen.append(fault)
                failed = union
                if len(failed) >= low or len(chosen) == 4:
                    break
        return chosen

    def revert(self, files: dict, kept: dict) -> None:
        for (path, line), old in kept.items():
            self.put(files, path, line, old)
        kept.clear()

    def next(self, number: int, extra: dict[str, str]) -> tuple[str, str, list[str], int]:
        """(kind, commit, failed tests, number of faults)."""
        if self.bug and (self.wait == 0 or number == PULL_REQUESTS or extra):
            kind = "fix"
        elif self.bug:
            self.wait -= 1
            kind = "tidy"
        elif number < PULL_REQUESTS and not extra and self.rng.random() < BUG_SHARE:
            kind = "bug"
        else:
            kind = "change" if self.rng.random() < CHANGE_SHARE else "tidy"
        # an unnoticed fault does not stay for ever
        old_changes = [spot for spot in self.changes if self.rng.random() < 0.2] if not self.bug else []
        for attempt in range(TRIES):
            files: dict[str, list[str]] = {}
            faults, touched = [], None
            if kind == "fix":
                path = next(iter(self.bug))[0]
                for (p, line), old in self.bug.items():
                    self.put(files, p, line, old)
            for spot in old_changes:
                self.put(files, spot[0], spot[1], self.changes[spot])
            if kind == "bug":
                faults = self.add_bug(files)
            elif kind == "change":
                options = [f for f in self.silent if self.usable(f, files)]
                faults = [self.rng.choice(options)] if options else []
            for fault in faults:
                self.put(files, fault["path"], fault["line"], fault["new"])
            saved = self.changes, self.bug
            taken = {(f["path"], f["line"]) for f in faults}
            self.changes = {**self.changes, **{s: "" for s in taken}}       # keep tidy off these lines
            self.tidy(files)
            self.changes, self.bug = saved
            if faults:
                touched = faults[0]["path"], faults[0]["old"]
            elif files:
                touched = next(iter(files)), None
            else:
                continue
            where = touched[0]
            subject = f"{Path(where).stem}: {'fix' if kind == 'fix' else 'update'}"
            content = {p: "\n".join(lines) for p, lines in files.items()}
            sha = self.gen.commit_of({**content, **extra}, subject)
            result, broken = self.gen.run(sha)
            failed = sorted(t for t, o in result.outcomes.items() if o == "failed")
            total = len(result.outcomes)
            if broken or len(failed) > MAX_FAIL_FRACTION * total:
                good = False
            elif kind == "bug":
                good = bool(failed)
            elif self.bug and kind == "tidy":
                good = True
            else:
                good = not failed
            if good:
                break
            if kind in ("tidy", "fix", "change") and attempt >= 1 and self.changes:
                old_changes = list(self.changes)        # take every unnoticed fault back
            if kind == "change" and attempt >= 3:
                kind = "tidy"
        else:
            sys.exit(f"pull request {number}: no {kind} found, failing: {failed[:5]}")
        before = self.gen.head()
        originals = {(f["path"], f["line"]): self.gen.read(f["path"]).split("\n")[f["line"] - 1] for f in faults}
        for spot in old_changes:
            self.changes.pop(spot, None)
        if kind == "fix":
            self.bug.clear()
        elif kind == "bug":
            self.bug.update(originals)
            self.wait = draw(self.rng, FIX_DELAY)
        elif kind == "change":
            self.changes.update(originals)
        assert before == self.gen.head()
        return kind, sha, failed, len(faults)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=HERE.parent / "rtdrive")
    parser.add_argument("--history", type=Path, default=HERE.parent / "history" / "rtdrive.history.json")
    parser.add_argument("--screen", type=Path, default=HERE.parent / "_build" / "rtdrive.screen.json")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--force", action="store_true", help="delete an existing --out")
    parser.add_argument("--work", type=Path, default=HERE.parent / "_build" / "steady")
    args = parser.parse_args()
    if args.out.exists():
        if not args.force:
            sys.exit(f"{args.out} exists; use --force to rebuild it")
        make_rtdrive.remove_tree(args.out)
    args.work.mkdir(parents=True, exist_ok=True)

    gen = Generator(args.out, args.work, args.seed, shutil.which("gcc"))
    full_tests = gen.write_first()
    result, broken = gen.run(gen.head())
    if broken or "failed" in result.outcomes.values():
        sys.exit("the first commit does not pass")
    plan = Plan(gen, screen(gen, args.screen))
    print(f"{len(plan.loud)} faults break a test, {len(plan.silent)} are not noticed", flush=True)

    held = [rel for rel, _ in HELD_BACK]
    history = []

    def record(sha: str, parent: str, info: dict) -> None:
        history.append({
            "sha": sha, "parent": parent, "date": gen.when.strftime("%Y-%m-%dT%H:%M:%SZ"), "full_run": True,
            "generated": info,
            "runs": [{"test": t, "outcome": o, "duration_s": round(s, 7)}
                     for t, (o, s) in gen.builder.results[sha].items()]})
        gen.builder.results.clear()
        if len(history) % 20 == 1 or len(history) > PULL_REQUESTS:
            args.history.write_text(json.dumps({"commits": history}, indent=1) + "\n", encoding="utf-8",
                                    newline="\n")

    record(gen.head(), "", {"kind": "base"})
    kinds, red, new_red, sizes, before = Counter(), 0, 0, [], set()
    for number in range(1, PULL_REQUESTS + 1):
        gen.when += dt.timedelta(hours=gen.rng.randint(1, 18), minutes=gen.rng.randint(0, 59))
        extra = {}
        if number in NEW_TEST_AT:
            rel = held[NEW_TEST_AT.index(number)]
            extra = {rel: full_tests[rel]}
        kind, sha, failed, count = plan.next(number, extra)
        parent = gen.head()
        gen.accept(sha)
        record(sha, parent, {"kind": kind, "faults": count})
        kinds[kind] += 1
        red += bool(failed)
        newly = set(failed) - before
        before = set(failed)
        if newly:
            new_red += 1
            sizes.append(len(newly))
        print(f"{number}/{PULL_REQUESTS} {kind}{' +test' if extra else ''} failing {len(failed)}", flush=True)
    shutil.rmtree(args.work, ignore_errors=True)
    spread = {f"{low}-{high}": sum(low <= s <= high for s in sizes) for low, high, _ in BREAKS}
    spread["more"] = sum(s > BREAKS[-1][1] for s in sizes)
    print(f"{PULL_REQUESTS} pull requests written to {args.out}: {dict(kinds)}; {red} with a failing test, "
          f"{new_red} with a newly failing one; newly failing tests per such pull request: {spread}")


if __name__ == "__main__":
    main()
