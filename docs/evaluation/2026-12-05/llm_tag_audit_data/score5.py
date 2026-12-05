r"""Scores retag_all_<project>.jsonl (retag5.py). Run from the repository root with the repository's python.

Judge-free part: for every failing commit not among the 30 judged ones, the tests are ordered by the
repository's tag overlap (column "relevance") of the commit's change tags with the stored test tags;
rank = share of passing tests below a failing test (ties half; 0.5 = random, 1 = first), averaged over
the failing tests of the commit. Difference to A with a 95 % paired bootstrap interval over commits.
Judged part: precision and recall on the 30 judged changes per project (judge.py)."""
import json
import pickle
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "src"]
from judge import CH                                                               # noqa: E402
from tsel.assembly import build_tools                                              # noqa: E402
from tsel.config import load_config                                                # noqa: E402
from tsel.modules.features.relevance import _overlap, _strengths, _weights         # noqa: E402

NAMES = ["stored", "A", "B", "C", "G", "H", "I", "vote", "union", "vote+C"]


def combine(row):
    """name -> (tags, slight) for one commit."""
    pick = lambda a: (set(a["tags"]), set(a["slight"]))
    a = pick(row["A"])
    if row.get("no_call"):
        return {name: a for name in NAMES[1:]}
    out = {name: pick(row[name]) for name in "ABGHI"}
    added = set(row["C"]) - a[0]
    out["C"] = (a[0] | added, a[1] | added)
    three = [a, pick(row["S2"]), pick(row["S3"])]
    every = set().union(*(t for t, _ in three))
    slight = {t for t in every if 2 * sum(t in s for _, s in three) > sum(t in x for x, _ in three)}
    voted = {t for t in every if sum(t in x for x, _ in three) >= 2}
    out["vote"] = (voted, slight & voted)
    out["union"] = (every, slight)
    out["vote+C"] = (voted | added, (slight & voted) | (added - voted))
    return out


def main():
    pooled = {name: [] for name in NAMES}
    for project in ("cjson", "rtdrive"):
        tools = build_tools(load_config(f"ws_{project}"))
        general = {t.name for t in tools.store.tagset().tags if t.category == "general"}
        stored = pickle.load(open(f"docs/evaluation/default_model/stored_answers/answers_{project}.pickle", "rb"))
        tests = {k: _strengths(v.tags, v.slight, general) for k, v in stored["tests"].items()}
        history = {h["sha"]: h for h in
                   json.loads(Path(f"examples/history/{project}.history.json").read_text())["commits"]}
        rows = {r["sha"]: r for r in map(json.loads, (HERE / f"retag_all_{project}.jsonl").read_text().splitlines())}
        sample = json.loads((HERE / f"sample_{project}.json").read_text())
        judged = sample["fail"] + sample["pass"]
        answers = {sha: combine(r) for sha, r in rows.items()}
        for sha in rows:
            old = stored["tags"].get(sha)
            answers[sha]["stored"] = (set(old.tags), set(old.slight)) if old else (set(), set())
        ranks = {name: [] for name in NAMES}
        zero, best, count = dict.fromkeys(NAMES, 0), dict.fromkeys(NAMES, 0), dict.fromkeys(NAMES, 0)
        for sha in rows:
            if sha in judged:
                continue
            runs = {r["test"]: r["outcome"] for r in history[sha]["runs"]}
            own = {k: v for k, v in tests.items() if k in runs}
            failed = [k for k in own if runs[k] != "passed"]
            passed = [k for k in own if runs[k] == "passed"]
            if not failed or not passed:
                continue
            weights = _weights(list(own.values()))
            for name in NAMES:
                tags, slight = answers[sha][name]
                change = _strengths(sorted(tags), slight, general)
                score = {k: _overlap(change, v, weights) or 0.0 for k, v in own.items()}
                shares = [sum((score[p] < score[f] - 1e-12) + 0.5 * (abs(score[p] - score[f]) <= 1e-12)
                              for p in passed) / len(passed) for f in failed]
                ranks[name].append(sum(shares) / len(shares))
                zero[name] += all(score[f] == 0 for f in failed)
                best[name] += max(shares) >= 0.9
                count[name] += len(tags)
        n = len(ranks["A"])
        print(f"== {project}: {len(rows)} commits tagged, {n} failing commits scored")
        print("name    rank   diff to A [95 %]          no overlap  a failing test in top 10 %  tags  | judged P / R  tags")
        for name in NAMES:
            pooled[name] += ranks[name]
            tp = got = want = 0
            for i, sha in enumerate(judged):
                m, s, _ = CH[project][i]
                tags = answers[sha][name][0]
                tp += len(tags & set(m + s)); got += len(tags); want += len(m + s)
            print(f"{name:7} {sum(ranks[name]) / n:.3f}  {interval(ranks[name], ranks['A'])}  {zero[name] / n:8.0%}"
                  f"  {best[name] / n:14.0%}  {count[name] / n:14.2f}  | {tp / got:.2f} / {tp / want:.2f}  {got / 30:.2f}")
    print("== both")
    for name in NAMES:
        print(f"{name:7} {sum(pooled[name]) / len(pooled[name]):.3f}  {interval(pooled[name], pooled['A'])}")


def interval(x, base, rounds=4000):
    diff = [a - b for a, b in zip(x, base)]
    rng = random.Random(1)
    means = sorted(sum(rng.choices(diff, k=len(diff))) / len(diff) for _ in range(rounds))
    return f"{sum(diff) / len(diff):+.3f} [{means[rounds // 40]:+.3f}, {means[-rounds // 40]:+.3f}]"


main()
