"""Tables from the results of tools/learned_relevance.py.

    python tools/learned_relevance_report.py <eval folder> [<folder with ablation_<p>.pickle of 5 Dec>]

Prints the check of "full" against the stored ablation (if the folder is given) and writes
<eval folder>/learned_tables.md.
"""
import pickle
import sys
from pathlib import Path
from statistics import fmean

import numpy as np

HERE = Path(sys.argv[1])
OLD = Path(sys.argv[2]) if len(sys.argv) > 2 else None
PROJECTS = (("rtdrive", "rtdrive"), ("cjson", "cJSON"))
SPLITS = (("rolling", "rolling"), ("single", "single"), ("cold 10%", "cold 10 %"), ("cold 20%", "cold 20 %"))
SEEDS = ("s1", "s2", "s3", "s4", "s5")
ROWS = (("full", "current formula"), ("none", "no relevance column"), ("cooc_max", "co-occurrence, max"),
        ("cooc_sum", "co-occurrence, sum"), ("cooc_top3", "co-occurrence, top-3 mean"),
        ("idf_cos", "IDF cosine (changes)"), ("idf_fail", "IDF cosine (failing events)"),
        ("idf_jacc", "IDF weighted Jaccard"), ("idf_cooc", "IDF cosine + co-occurrence"),
        ("emb_cos", "embedding, cosine of pooled vectors"), ("emb_attn", "embedding, attention"),
        ("emb_fail_cos", "embedding + failure links, cosine"), ("emb_fail_attn", "embedding + failure links, attention"))
NOISE_METRICS = (("model", "average 5"), ("model", "average 1"), ("model", "budget 1"), ("model", "budget 5"),
                 ("model", "time 1"), ("model", "time 5"))

data = {}
for p, _ in PROJECTS:
    for v, _ in ROWS:
        f = HERE / f"learned_{p}_{v}.pickle"
        if f.exists():
            data[p, v] = pickle.load(open(f, "rb"))
have = [v for v, _ in ROWS if all((p, v) in data for p, _ in PROJECTS)]


def cells(p, v, split, model, method, metric):
    return data[p, v]["results"][(split, model, method, metric)]


def caught(c):
    return sum(x[1] for x in c)


def commits_caught(c):
    return sum(x[1] > 0 for x in c if x[2])


def share(c):
    return 100 * fmean(x[4] / x[5] for x in c if x[5])


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def total_line(p, split):
    c = cells(p, "full", split, "default", "model", "budget 5")
    return caught(c), sum(1 for x in c if x[2] and False) + len({x[0] for x in c if x[2]})


def check():
    if OLD is None:
        return
    same, bad = 0, []
    for p, _ in PROJECTS:
        old = pickle.load(open(OLD / f"ablation_{p}.pickle", "rb"))["results"]
        for split in ("rolling", "single", "cold 10%", "cold 20%"):
            for model in ("default", "s1"):
                for metric in ("budget 1", "budget 5", "budget 10", "budget 20", "time 1", "time 5", "time 10",
                               "time 20", "count 10"):
                    a = old[(split, "full", model, "model", metric)][0]
                    b = cells(p, "full", split, model, "model", metric)
                    ok = [x[:4] for x in a] == [x[:4] for x in b]
                    same += ok
                    if not ok:
                        bad.append((p, split, model, metric))
    print(f"check of full against the stored ablation: {same} cells equal, different: {bad}")


def failures_table(metric_key, label):
    out = []
    for kind in ("failures", "commits"):
        head = ["variant"] + [f"{name} {sl}" for _, name in PROJECTS for _, sl in SPLITS]
        rows = []
        for v, name in ROWS:
            if v not in have:
                continue
            row = [name]
            for p, _ in PROJECTS:
                for split, _ in SPLITS:
                    c = cells(p, v, split, "default", "model", metric_key)
                    if kind == "failures":
                        row.append(f"{caught(c)} ({share(c):.1f}%)" if metric_key.startswith("average") else f"{caught(c)}")
                    else:
                        row.append(f"{commits_caught(c)}" + (f" ({share(c):.1f}%)" if metric_key.startswith("average") else ""))
            rows.append(row)
        totals = ["total"] + [str(sum(x[2] for x in cells(p, "full", split, "default", "model", metric_key)))
                              if kind == "failures" else
                              str(sum(1 for x in cells(p, "full", split, "default", "model", metric_key) if x[2]))
                              for p, _ in PROJECTS for split, _ in SPLITS]
        rows.append(totals)
        out += [f"### {label}: {'failures caught' if kind == 'failures' else 'failing commits caught'}", ""]
        out += table(head, rows)
    return out


def budget_table():
    out = ["### Fixed time budget per change: failures caught (rolling | single: 1 / 5 / 10 / 20 %; cold: 5 %)", ""]
    for p, pname in PROJECTS:
        head = [pname] + [f"roll {b}" for b in (1, 5, 10, 20)] + [f"single {b}" for b in (1, 5, 10, 20)] \
            + ["cold 10 % (5)", "cold 20 % (5)"]
        rows = []
        for v, name in ROWS:
            if v not in have:
                continue
            row = [name]
            for split in ("rolling", "single"):
                row += [str(caught(cells(p, v, split, "default", "model", f"budget {b}"))) for b in (1, 5, 10, 20)]
            row += [str(caught(cells(p, v, s, "default", "model", "budget 5"))) for s in ("cold 10%", "cold 20%")]
            rows.append(row)
        rows.append(["total"] + [str(sum(x[2] for x in cells(p, "full", s, "default", "model", "budget 5")))
                                 for s in ("rolling",) * 4 + ("single",) * 4 + ("cold 10%", "cold 20%")])
        out += table(head, rows)
    return out


def ranking_table():
    out = ["### Order of the tests, first 1 / 5 % of suite time: failures caught | failing commits caught", ""]
    head = ["variant"] + [f"{name} {sl} {m} %" for _, name in PROJECTS for _, sl in SPLITS[:2] for m in (1, 5)]
    rows = []
    for v, name in ROWS:
        if v not in have:
            continue
        row = [name]
        for p, _ in PROJECTS:
            for split in ("rolling", "single"):
                for m in (1, 5):
                    c = cells(p, v, split, "default", "model", f"time {m}")
                    row.append(f"{caught(c)} \\| {commits_caught(c)}")
        rows.append(row)
    return out + table(head, rows)


def auc_table():
    out = ["### Score alone, failing vs passing (change, test) pairs of the held-out commits: AUC (average precision)", ""]
    for p, pname in PROJECTS:
        d = {}
        for v, _ in ROWS:
            if (p, v) in data:
                for part, info in data[p, v]["diagnostics"].items():
                    d.setdefault(part, {}).update(info)
        head = [pname] + [f"{split} all pairs" for split in ("rolling", "single")] \
            + [f"{split} pairs sharing no tag" for split in ("rolling", "single")]
        rows = []
        for v, name in ROWS:
            if v == "none" or v not in d["rolling"]:
                continue
            row = [name]
            for suffix in ("", " | no shared tag"):
                for split in ("rolling", "single"):
                    a, ap = d[split][v + suffix]
                    row.append("-" if a is None else f"{a:.3f} ({ap:.3f})")
            rows.append(row)
        row = ["(reference) the test's own earlier failure rate"]
        for suffix in ("", " | no shared tag"):
            for split in ("rolling", "single"):
                a, ap = d[split]["test failure rate" + suffix]
                row.append(f"{a:.3f} ({ap:.3f})")
        rows.append(row)
        info = d["rolling"], d["single"]
        rows.append(["pairs (failing)"] + [f"{i['pairs']} ({i['failing']})" for i in info]
                    + [f"{i['zero_pairs']} ({i['zero_failing']})" for i in info])
        out += table(head, rows)
    return out


def bootstrap(a, b, what, draws=10000):
    value = (lambda c: c[1]) if what == "caught" else (lambda c: float(c[1] > 0))
    d = np.array([value(x) - value(y) for x, y in zip(a, b) if x[2]], dtype=float)
    if not len(d):
        return 0.0, 0.0, 0.0
    pick = np.random.default_rng(0).integers(0, len(d), (draws, len(d)))
    low, high = np.percentile(d[pick].sum(axis=1), [2.5, 97.5])
    return d.sum(), low, high


def noise_table(what):
    metrics = [m for m in NOISE_METRICS]
    out = [f"### Against the current formula, {'failures' if what == 'caught' else 'failing commits'} caught: "
           f"difference of the default model [95 % bootstrap]; seeds mean (range). Bold = above noise "
           f"(interval excludes 0 and all 5 seeds agree)", ""]
    for p, pname in PROJECTS:
        for split, sl in SPLITS[:2] + SPLITS[2:]:
            head = [f"{pname} {sl}"] + [m[1] for m in metrics] + ["above noise"]
            rows = []
            for v, name in ROWS:
                if v in ("full",) or v not in have:
                    continue
                row, above = [name], 0
                for method, metric in metrics:
                    a = cells(p, v, split, "default", method, metric)
                    b = cells(p, "full", split, "default", method, metric)
                    diff, low, high = bootstrap(a, b, what)
                    seeds = []
                    for s in SEEDS:
                        sa = cells(p, v, split, s, method, metric)
                        sb = cells(p, "full", split, s, method, metric)
                        f = caught if what == "caught" else commits_caught
                        seeds.append(f(sa) - f(sb))
                    sure = (low > 0 or high < 0) and all(x * diff > 0 for x in seeds)
                    above += sure
                    text = f"{diff:+.0f} [{low:+.0f}, {high:+.0f}]; {fmean(seeds):+.0f} ({min(seeds):+.0f}..{max(seeds):+.0f})"
                    row.append(f"**{text}**" if sure else text)
                rows.append(row + [f"{above} of {len(metrics)}"])
            out += table(head, rows)
    return out


def noise_summary():
    """One row per variant: over the 8 data sets (2 projects x 4 splits) and 6 metrics."""
    out = ["### Summary against the current formula (default model, 8 data sets x 6 metrics)", ""]
    head = ["variant", "failures: cells above noise (of 48)", "failing commits: above noise (of 48)",
            "cells better / worse (failures)", "mean difference per data set: avg 5 % / avg 1 % / budget 1 %"]
    rows = []
    for v, name in ROWS:
        if v == "full" or v not in have:
            continue
        sure = {"caught": 0, "commits": 0}
        better = worse = 0
        mean = {m: [] for m in ("average 5", "average 1", "budget 1")}
        for what, f in (("caught", caught), ("commits", commits_caught)):
            for p, _ in PROJECTS:
                for split, _ in SPLITS:
                    for method, metric in NOISE_METRICS:
                        a = cells(p, v, split, "default", method, metric)
                        b = cells(p, "full", split, "default", method, metric)
                        diff, low, high = bootstrap(a, b, what)
                        seeds = [f(cells(p, v, split, s, method, metric)) - f(cells(p, "full", split, s, method, metric))
                                 for s in SEEDS]
                        sure[what] += (low > 0 or high < 0) and all(x * diff > 0 for x in seeds)
                        if what == "caught":
                            better += diff > 0
                            worse += diff < 0
                            if metric in mean:
                                mean[metric].append(diff)
        rows.append([name, str(sure["caught"]), str(sure["commits"]), f"{better} / {worse}"]
                    + [" / ".join(f"{fmean(mean[m]):+.1f}" for m in mean)])
    return out + table(head, rows)


def seed_spread():
    out = ["### Training noise of the current formula (5 seeds, subsample 0.8): min-max of failures caught", ""]
    head = ["data"] + [m[1] for m in NOISE_METRICS]
    rows = []
    for p, pname in PROJECTS:
        for split, sl in SPLITS:
            row = [f"{pname} {sl}"]
            for method, metric in NOISE_METRICS:
                vals = [caught(cells(p, "full", split, s, method, metric)) for s in SEEDS]
                row.append(f"{min(vals)}-{max(vals)}")
            rows.append(row)
    return out + table(head, rows)


check()
lines = []
lines += failures_table("average 5", "Average mode, target 5 % of suite time (caught, mean share)")
lines += failures_table("average 1", "Average mode, target 1 % of suite time (caught, mean share)")
lines += noise_summary() + budget_table() + ranking_table() + auc_table() + noise_table("caught") + noise_table("commits") + seed_spread()
(HERE / "learned_tables.md").write_text("\n".join(lines), encoding="utf-8")
print("written", HERE / "learned_tables.md")
