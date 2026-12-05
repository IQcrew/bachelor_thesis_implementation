"""Tables from the results of tools/ablation_llm.py, and the check of the "full" variant against the
stored tables of docs/evaluation/2026-12-05/. Run from the repository root:

    python tools/ablation_report.py <eval folder>

Prints the check and writes <eval folder>/tables.md (the tables of llm_ablation.md).
"""
import json
import pickle
import sys
from pathlib import Path
from statistics import fmean

import numpy as np

HERE = Path(sys.argv[1])
DOCS = Path("docs/evaluation/2026-12-05")
PROJECTS = (("rtdrive", "rtdrive"), ("cjson", "cJSON"))
FILES = {("rtdrive", "single"): "rtdrive", ("rtdrive", "rolling"): "rtdrive_rolling",
         ("cjson", "single"): "cjson_single", ("cjson", "rolling"): "cjson_rolling"}
SEEDS = ("s1", "s2", "s3", "s4", "s5")
RANKED = ("time 1", "time 5", "time 10", "time 20", "count 10")
BUDGETS = ("budget 1", "budget 5", "budget 10", "budget 20")
HEADS = {"time 1": "1 % time", "time 5": "5 % time", "time 10": "10 % time", "time 20": "20 % time",
         "count 10": "10 % tests", "budget 1": "budget 1 %", "budget 5": "budget 5 %",
         "budget 10": "budget 10 %", "budget 20": "budget 20 %"}
ROWS = (("model: full", "full", "model"), ("model: no LLM", "no_llm", "model"),
        ("model: no relevance", "no_relevance", "model"), ("fixed score: with tags", "full", "fixed"),
        ("fixed score: static only", "no_llm", "fixed"))
OTHERS = ("failure rate", "most recent failure", "shortest first", "random")

out = {p: pickle.load(open(HERE / f"ablation_{p}.pickle", "rb")) for p, _ in PROJECTS}


def cells(project, split, variant, model, method, metric):
    found = out[project]["results"].get((split, variant, model, method, metric))
    return found


def total(found, what="caught"):
    changes, repeats = found
    if what == "caught":
        return sum(c[1] for c in changes) / repeats
    if what == "commits":
        return sum(c[1] > 0 for c in changes if c[2]) / repeats
    if what == "failures":
        return sum(c[2] for c in changes) / repeats
    return sum(c[2] > 0 for c in changes) / repeats          # failing commits


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def number(x):
    return f"{x:.0f}"


def check():
    """Every number of "full" that the stored tables also have."""
    same, different = 0, []
    for (project, split), name in FILES.items():
        stored = json.load(open(DOCS / f"{name}.json", encoding="utf-8"))
        by_name = {(t, r["method"]): r for t, rows in stored.items() for r in rows}
        pairs = []
        for share in (5, 10, 20):
            pairs.append((("budget", f"{share} %: model"), ("model", f"budget {share}")))
            pairs.append((("budget", f"{share} %: fixed score only"), ("fixed", f"budget {share}")))
        pairs.append((("budget", "20 %: failure rate"), ("failure rate", "budget 20")))
        for share in (1, 5, 10, 20):
            for kind, metric in (("fractions by time", f"time {share}"), ("fractions by count", "count 10")):
                if metric == "count 10" and share != 10:
                    continue
                pairs.append(((kind, f"{share} %: model without simulated"), ("model", metric)))
                pairs.append(((kind, f"{share} %: fixed score only"), ("fixed", metric)))
        for key, (method, metric) in pairs:
            a = by_name[key]
            b = cells(project, split, "full", "default", method, metric)
            got = (total(b), total(b, "commits"))
            want = (a["caught"], a["failing_changes_caught"])
            if abs(got[0] - want[0]) < 0.51 and abs(got[1] - want[1]) < 0.51:
                same += 1
            else:
                different.append(f"{name} {key}: stored {want}, now {got}")
    return same, different


def values(project, split, variant, method, metric, what):
    """(default model, [the seeds])"""
    base = total(cells(project, split, variant, "default", method, metric), what)
    seeds = [total(cells(project, split, variant, s, method, metric), what) for s in SEEDS] \
        if method == "model" else []
    return base, seeds


def value_table(project, split, metrics, what, others=True):
    rows = []
    for label, variant, method in ROWS:
        rows.append([label] + [number(values(project, split, variant, method, m, what)[0]) for m in metrics])
    if others:
        for name in OTHERS:
            found = [cells(project, split, "full", "default", name, m) for m in metrics]
            if all(found):
                rows.append([name] + [number(total(f, what)) for f in found])
    return table(["method"] + [HEADS[m] for m in metrics], rows)


def difference(project, split, variant, method, metric, what, draws=10000):
    """full minus variant: (difference, low, high of a 95 % bootstrap over failing commits, seed
    differences)."""
    a = cells(project, split, "full", "default", method, metric)[0]
    b = cells(project, split, variant, "default", method, metric)[0]
    assert [c[0] for c in a] == [c[0] for c in b]
    value = (lambda c: c[1]) if what == "caught" else (lambda c: float(c[1] > 0))
    d = np.array([value(x) - value(y) for x, y in zip(a, b) if x[2]], dtype=float)
    pick = np.random.default_rng(0).integers(0, len(d), (draws, len(d)))
    low, high = np.percentile(d[pick].sum(axis=1), [2.5, 97.5])
    seeds = []
    if method == "model":
        seeds = [total(cells(project, split, "full", s, method, metric), what)
                 - total(cells(project, split, variant, s, method, metric), what) for s in SEEDS]
    return d.sum(), low, high, seeds


def above_noise(diff, low, high, seeds):
    sure = low > 0 or high < 0
    return sure and all(s * diff > 0 for s in seeds)


def difference_cell(d):
    diff, low, high, seeds = d
    text = f"{diff:+.0f} [{low:+.0f}, {high:+.0f}]"
    if seeds:
        text += f"; seeds {fmean(seeds):+.0f} ({min(seeds):+.0f}..{max(seeds):+.0f})"
    return f"**{text}**" if above_noise(*d) else text


def difference_table(project, split, metrics, what="caught"):
    rows = []
    for label, variant, method in (("model: full − no LLM", "no_llm", "model"),
                                   ("model: full − no relevance", "no_relevance", "model"),
                                   ("fixed: tags − static only", "no_llm", "fixed")):
        rows.append([label] + [difference_cell(difference(project, split, variant, method, m, what))
                               for m in metrics])
    return table(["difference"] + [HEADS[m] for m in metrics], rows)


def seed_table(project, split, metrics):
    rows = []
    for label, variant, method in ROWS[:3]:
        row = [label]
        for m in metrics:
            seeds = values(project, split, variant, method, m, "caught")[1]
            row.append(f"{fmean(seeds):.0f} ({min(seeds):.0f}-{max(seeds):.0f})")
        rows.append(row)
    return table(["method (5 seeds)"] + [HEADS[m] for m in metrics], rows)


def heading(project, name, split):
    info = out[project]["info"][split]
    some = cells(project, split, "full", "default", "model", "budget 20")
    text = (f"{name} {split}: {total(some, 'failures'):.0f} failures in "
            f"{total(some, 'failing'):.0f} failing commits")
    if split.startswith("cold"):
        i = info[0]
        text += (f"; trained on the first {i['train']} commits ({i['train_failures']} failures in "
                 f"{i['train_failing']} commits), measured on the next {i['test']}")
    return text


metrics = RANKED + BUDGETS
lines = []
for split in ("rolling", "single"):
    for project, name in PROJECTS:
        lines += [f"## {heading(project, name, split)}", "", "Failures caught:", ""]
        lines += value_table(project, split, RANKED, "caught")
        lines += value_table(project, split, BUDGETS, "caught")
        lines += ["Failing commits caught (at least one of its failures):", ""]
        lines += value_table(project, split, ("time 1", "time 5", "time 10", "count 10", "budget 5", "budget 20"),
                             "commits")
        lines += ["Failures caught, full minus variant:", ""]
        lines += difference_table(project, split, RANKED)
        lines += difference_table(project, split, BUDGETS)
        lines += ["Failing commits caught, full minus variant:", ""]
        lines += difference_table(project, split, ("time 1", "time 10", "count 10", "budget 20"), "commits")
        lines += ["Training noise (subsample and column sample 0.8):", ""]
        lines += seed_table(project, split, RANKED)
        lines += seed_table(project, split, BUDGETS)
for split in [s for s in out["cjson"]["info"] if s.startswith("cold")]:
    for project, name in PROJECTS:
        lines += [f"## {heading(project, name, split)}", "", "Failures caught:", ""]
        lines += value_table(project, split, ("time 5", "time 10", "time 20", "count 10", "budget 5", "budget 20"),
                             "caught", others=False)
        lines += ["Full minus variant:", ""]
        lines += difference_table(project, split, ("time 5", "time 10", "count 10", "budget 5", "budget 20"))
(HERE / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

same, different = check()
print(f"full against the stored tables: {same} equal, {len(different)} different")
print("\n".join(different))
for project, name in PROJECTS:
    info = out[project]["info"]
    print(name, "commits skipped by the gate:", info["no_change"], "| no LLM score == no relevance score:",
          info["static_only"])
    for key, columns in out[project]["columns"].items():
        if key[1] == "default":
            print(key[0], len(columns), "columns")
counts = {}
for split in ("rolling", "single"):
    for project, _ in PROJECTS:
        for variant, method in (("no_llm", "model"), ("no_relevance", "model"), ("no_llm", "fixed")):
            for what in ("caught",):
                for m in metrics:
                    d = difference(project, split, variant, method, m, what)
                    key = (variant, method)
                    n = counts.setdefault(key, [0, 0, 0])
                    n[0] += above_noise(*d) and d[0] > 0
                    n[1] += above_noise(*d) and d[0] < 0
                    n[2] += 1
print("above noise (full better, full worse, cells):", counts)


# The short document: the tables of llm_ablation.md. Its text is in tools/ablation_text.md.

SPLIT_KEYS = [(p, n, s) for s in ("rolling", "single") for p, n in PROJECTS]
SHORT = (("full", "full", "model"), ("no LLM", "no_llm", "model"), ("no relevance", "no_relevance", "model"),
         ("fixed, with tags", "full", "fixed"), ("fixed, static only", "no_llm", "fixed"))


def failing(project, split, what):
    return total(cells(project, split, "full", "default", "model", "budget 20"), what)


def wide(metrics, what, baselines=False):
    rows = []
    for project, name, split in SPLIT_KEYS:
        where = f"{name} {split} ({failing(project, split, 'failures' if what == 'caught' else 'failing'):.0f})"
        for label, variant, method in SHORT:
            rows.append([where, label] + [number(values(project, split, variant, method, m, what)[0]) for m in metrics])
        if baselines:
            for other in OTHERS:
                rows.append([where, other] + [number(total(cells(project, split, "full", "default", other, m), what))
                                              for m in metrics])
    return table(["data (total)", "method"] + [HEADS[m] for m in metrics], rows)


def seeds_wide(metrics):
    rows = []
    for project, name, split in SPLIT_KEYS:
        for label, variant, method in SHORT[:3]:
            row = [f"{name} {split}", label]
            for m in metrics:
                s = values(project, split, variant, method, m, "caught")[1]
                row.append(f"{fmean(s):.0f} ({min(s):.0f}-{max(s):.0f})")
            rows.append(row)
    return table(["data", "model"] + [HEADS[m] for m in metrics], rows)


def differences_wide(metrics):
    rows = []
    for project, name, split in SPLIT_KEYS:
        for label, variant, method in (("model − no LLM", "no_llm", "model"),
                                       ("model − no relevance", "no_relevance", "model"),
                                       ("fixed − static only", "no_llm", "fixed")):
            rows.append([f"{name} {split}", label] + [difference_cell(difference(project, split, variant, method, m,
                                                                                 "caught")) for m in metrics])
    return table(["data", "full minus variant"] + [HEADS[m] for m in metrics], rows)


def cold(metrics):
    rows, notes = [], []
    for split in [s for s in out["cjson"]["info"] if s.startswith("cold")]:
        for project, name in PROJECTS:
            i = out[project]["info"][split][0]
            where = f"{name} {split}"
            notes.append(f"{where}: trained on the first {i['train']} commits ({i['train_failures']} failures in "
                         f"{i['train_failing']} commits), measured on the next {i['test']} "
                         f"({failing(project, split, 'failures'):.0f} failures in "
                         f"{failing(project, split, 'failing'):.0f} commits).")
            for label, variant, method in (SHORT[0], SHORT[1], SHORT[3], SHORT[4]):
                row = [where, label]
                for m in metrics:
                    base, s = values(project, split, variant, method, m, "caught")
                    row.append(f"{base:.0f}" + (f" ({min(s):.0f}-{max(s):.0f})" if s else ""))
                rows.append(row)
            rows.append([where, "**full − no LLM**"] + [difference_cell(difference(
                project, split, "no_llm", "model", m, "caught")) for m in metrics])
    return ["- " + n for n in notes] + [""] + table(["data", "method"] + [HEADS[m] for m in metrics], rows)


parts = {
    "RANKED": wide(RANKED, "caught"),
    "BUDGET": wide(BUDGETS, "caught", baselines=True),
    "COMMITS": wide(("time 1", "time 5", "time 10", "time 20", "count 10", "budget 5", "budget 20"), "commits"),
    "SEEDS_RANKED": seeds_wide(RANKED),
    "SEEDS_BUDGET": seeds_wide(BUDGETS),
    "DIFF_RANKED": differences_wide(RANKED),
    "DIFF_BUDGET": differences_wide(BUDGETS),
    "COLD": cold(("time 5", "time 10", "time 20", "count 10", "budget 5", "budget 20")),
}
text = Path("tools/ablation_text.md").read_text(encoding="utf-8")
for key, rows in parts.items():
    text = text.replace("{" + key + "}", "\n".join(rows).rstrip())
(DOCS / "llm_ablation.md").write_bytes(text.replace("\r\n", "\n").encode("utf-8"))
