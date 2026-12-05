r"""Compares the two formulas of the column "relevance" (cosine, coverage) on stored tags; no model is
asked. Run from the repository root with the repository's python.

Tag sets: "stored" = change and test tags of the 4 December evaluation (all commits); "C" = change tags
of today's tagger (retag_all, variant C: failing commits and the judged ones only), test tags as stored."""
import json
import pickle
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "src"]
from tsel import types as t                                                        # noqa: E402
from tsel.assembly import build_tools                                              # noqa: E402
from tsel.config import load_config                                                # noqa: E402
from tsel.modules.features.relevance import Relevance                              # noqa: E402

FORMULAS = ("cosine", "coverage")
LEVELS = ("nothing shared", "group only", "some change tags", "all change tags")
BANDS = (("0", 0, 0), ("0 - 0.25", 0, .25), ("0.25 - 0.5", .25, .5), ("0.5 - 0.75", .5, .75), ("0.75 - 1", .75, 1))


def interval(diff, rounds=4000):
    rng = random.Random(1)
    means = sorted(sum(rng.choices(diff, k=len(diff))) / len(diff) for _ in range(rounds))
    return f"{sum(diff) / len(diff):+.3f} [{means[rounds // 40]:+.3f}, {means[-rounds // 40]:+.3f}]"


def level(change, own, carried, groups):
    asked = set(change) & carried
    matched = asked & set(own)
    if matched:
        return LEVELS[3] if matched == asked else LEVELS[2]
    near = {groups[x] for x in own if x in groups}
    return LEVELS[1] if any(groups.get(x) in near for x in asked) else LEVELS[0]


def run(project, source):
    tagset = build_tools(load_config(f"ws_{project}")).store.tagset()
    groups = {x.name: x.group for x in tagset.tags if x.group}
    categories = {x.name: x.category for x in tagset.tags if x.category}
    general = {x for x, c in categories.items() if c == "general"}
    platform = {x for x, c in categories.items() if c == "platform"}
    near = {k: v for k, v in groups.items() if k not in general | platform}
    stored = pickle.load(open(f"docs/evaluation/default_model/stored_answers/answers_{project}.pickle", "rb"))
    if source == "stored":
        changes = stored["tags"]
    else:
        changes = {}
        for row in map(json.loads, (HERE / f"retag_all_{project}.jsonl").read_text().splitlines()):
            a, added = row["A"], row.get("C", [])
            changes[row["sha"]] = t.ChangeTags(a["tags"] + [x for x in added if x not in a["tags"]],
                                               a["no_functional_change"], a["slight"] + added)
    history = json.loads(Path(f"examples/history/{project}.history.json").read_text())["commits"]
    res = {f: dict(commit=[], pairs=[], zero=0, top=0, bands={b[0]: [0, 0] for b in BANDS}) for f in FORMULAS}
    levels = {x: [0, 0] for x in LEVELS}
    for h in history:
        found = changes.get(h["sha"])
        runs = {r["test"]: r["outcome"] for r in h["runs"]}
        ids = [k for k in stored["tests"] if k in runs]
        if found is None or not ids:
            continue
        tests = [t.TestCase(k, k, k, tags=stored["tests"][k].tags, slight=stored["tests"][k].slight) for k in ids]
        context = t.ChangeContext("", t.CommitInfo(h["sha"], [], h["date"]), t.Diff("", ""), change_tags=found,
                                  tag_groups=groups, tag_categories=categories)
        failed = [i for i, k in enumerate(ids) if runs[k] != "passed"
                  and h.get("generated", {}).get("kind", "bug") == "bug"]
        passed = [i for i, k in enumerate(ids) if runs[k] == "passed"]
        carried = {x for test in tests for x in test.tags if x not in general}
        change = [x for x in found.tags if x not in general]
        scored = [i for i, test in enumerate(tests) if set(test.tags) - general]     # others have no value
        for i in scored:
            cell = levels[level(change, set(tests[i].tags) - general, carried, near)]
            cell[0] += runs[ids[i]] != "passed"
            cell[1] += 1
        for formula in FORMULAS:
            column = [row[0] or 0.0 for row in Relevance(formula).compute(context, tests).values]
            r = res[formula]
            for i in scored:
                name = next(b for b, low, high in BANDS if (column[i] == 0 if b == "0" else low < column[i] <= high + 1e-9))
                r["bands"][name][0] += runs[ids[i]] != "passed"
                r["bands"][name][1] += 1
            if failed and passed:
                shares = [sum((column[p] < column[f] - 1e-12) + 0.5 * (abs(column[p] - column[f]) <= 1e-12)
                              for p in passed) / len(passed) for f in failed]
                r["commit"].append(sum(shares) / len(shares))
                r["pairs"] += shares
                r["top"] += sum(x >= 0.9 for x in shares)
                r["zero"] += sum(column[f] == 0 for f in failed)
    return res, levels


pooled = {}
for source in ("stored", "C"):
    for project in ("cjson", "rtdrive"):
        res, levels = run(project, source)
        a, b = res["cosine"], res["coverage"]
        print(f"== {project}, change tags: {source}: {len(a['commit'])} failing commits, {len(a['pairs'])} failing pairs")
        for formula, r in res.items():
            print(f"{formula:9} rank per commit {sum(r['commit']) / len(r['commit']):.3f}  top 10 % of failing pairs "
                  f"{r['top'] / len(r['pairs']):.1%}  failing pairs at 0 {r['zero'] / len(r['pairs']):.1%}")
        print("coverage - cosine, rank:", interval([y - x for x, y in zip(a["commit"], b["commit"])]))
        pooled.setdefault(source, []).extend(y - x for x, y in zip(a["commit"], b["commit"]))
        if source == "stored":                  # failure rates need passing commits too
            print("failure rate by match level:", {k: f"{f / n:.2%} of {n}" for k, (f, n) in levels.items() if n})
            for formula, r in res.items():
                print(f"failure rate by score, {formula}:", {k: f"{f / n:.2%} of {n}" for k, (f, n) in r["bands"].items() if n})
for source, diff in pooled.items():
    print("both,", source, interval(diff))
