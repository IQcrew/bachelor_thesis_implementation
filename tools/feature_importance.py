"""Feature importance of the stored XGBoost risk models: gain, cover, weight, and SHAP.

Read-only: it loads saved models and stored rounds and changes nothing in the workspace.
It needs numpy only. SHAP is TreeSHAP (path-dependent, like xgboost's pred_contribs) computed
here from the saved trees. If xgboost is installed, the margins are also checked against it.

Run from the repository root (see MANUAL / the note at the top of the output file):

    python tools/feature_importance.py ws_cjson ws_rtdrive --out docs/evaluation/feature_importance.md
    python tools/feature_importance.py ws_timing_cjson:0014 ws_timing_cjson:0015   # two models side by side

Each argument is a workspace folder, optionally ":<model id>" (default: the current model).
Evaluation rows: the stored rounds of the last --share (default 1 = all) of the workspace's
commits, inputs pre-processed the way the model learned them. Labels come from test_runs.jsonl.
"""
import argparse
import glob
import itertools
import json
import math
import os
import sys
from collections import defaultdict
from math import factorial

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from tsel.modules.features.input_transform import COLUMNS as GRAPH_MEASURE_COLUMNS, CommitLogZscore  # noqa: E402
from tsel.types import FeatureTable  # noqa: E402

# Input groups by column name. The first matching rule wins; a column nothing matches is "other"
# (and listed in the output, so a new column shows up instead of vanishing).
GROUP_RULES = [
    ("history", ("failure_rate_last_", "runs_last_", "commits_since_failure", "history_runs")),
    ("static graph", ("static_path", "distance_", "tree_size_", "max_outdegree_", "paths_", "interface_paths_")),
    ("tags and overlap", ("relevance", "tag_")),
    ("change shape", ("chg_",)),
    ("change kind", ("kind_", "label_")),
    ("test side", ("test_",)),
    ("fixed score (cold start)", ("fixed_score",)),
]


def group_of(column: str) -> str:
    for name, prefixes in GROUP_RULES:
        if column.startswith(prefixes):
            return name
    return "other"


# ---------------------------------------------------------------- reading the model

def read_model(path: str) -> list[dict]:
    """The stages of a saved tsel-xgboost model, each with its parsed trees."""
    data = json.loads(open(path, "rb").read().decode("utf-8"))
    if data["format"] != "tsel-xgboost":
        raise ValueError(f"{path}: not a tsel-xgboost model")
    stages = []
    for s in data["stages"]:
        trees = []
        if s["booster"] is not None:
            raw = json.loads(s["booster"])["learner"]["gradient_booster"]["model"]["trees"]
            trees = [{k: np.array(t[k]) for k in ("left_children", "right_children", "split_indices",
                                                  "split_conditions", "default_left", "loss_changes",
                                                  "sum_hessian")} for t in raw]
        stages.append({"columns": s["columns"], "intercept": s["intercept"], "trees": trees, "booster": s["booster"]})
    return stages


def split_nodes(tree):
    return [n for n in range(len(tree["left_children"])) if tree["left_children"][n] != -1]


def split_importance(stages, columns):
    """XGBoost's own three numbers per column: total gain, total cover, weight (number of splits)."""
    gain, cover, weight = (defaultdict(float) for _ in range(3))
    for stage in stages:
        for tree in stage["trees"]:
            for n in split_nodes(tree):
                column = stage["columns"][int(tree["split_indices"][n])]
                gain[column] += float(tree["loss_changes"][n])
                cover[column] += float(tree["sum_hessian"][n])
                weight[column] += 1
    return ({c: gain[c] for c in columns}, {c: cover[c] for c in columns}, {c: weight[c] for c in columns})


# ---------------------------------------------------------------- predictions and TreeSHAP

def _goes_left(tree, n, x):
    """Rows (a column of x) that take the left branch at node n; a missing value takes the default."""
    value = x[:, int(tree["split_indices"][n])]
    left = value < tree["split_conditions"][n]
    return np.where(np.isnan(value), bool(tree["default_left"][n]), left)


def _paths(tree):
    """Every root-to-leaf path: (leaf value, [(node, went_left, cover ratio, split column index)])."""
    out, stack = [], [(0, [])]
    cover = tree["sum_hessian"]
    while stack:
        n, path = stack.pop()
        left, right = int(tree["left_children"][n]), int(tree["right_children"][n])
        if left == -1:
            out.append((float(tree["split_conditions"][n]), path))
            continue
        for child, went_left in ((left, True), (right, False)):
            ratio = float(cover[child] / cover[n])
            stack.append((child, path + [(n, went_left, ratio, int(tree["split_indices"][n]))]))
    return out


def margin_and_shap(stages, columns, x_by_stage_column):
    """(margin, contributions [rows x columns], expected value). contributions + expected = margin."""
    n_rows = len(next(iter(x_by_stage_column.values())))
    index = {c: i for i, c in enumerate(columns)}
    phi = np.zeros((n_rows, len(columns)))
    base = 0.0
    margin = np.zeros(n_rows)
    for stage in stages:
        x = np.column_stack([x_by_stage_column[c] for c in stage["columns"]])
        base += stage["intercept"]
        margin += stage["intercept"]
        for tree in stage["trees"]:
            left_cache = {}
            for value, path in _paths(tree):
                # per unique feature of the path: zero fraction z and one fraction o (per row)
                z, o = {}, {}
                for node, went_left, ratio, f in path:
                    if node not in left_cache:
                        left_cache[node] = _goes_left(tree, node, x)
                    takes = left_cache[node] if went_left else ~left_cache[node]
                    z[f] = z.get(f, 1.0) * ratio
                    o[f] = takes if f not in o else (o[f] & takes)
                feats = list(z)
                m = len(feats)
                leaf_at_row = np.ones(n_rows, dtype=bool)
                for f in feats:
                    leaf_at_row &= o[f]
                margin += value * leaf_at_row
                base += value * math.prod(z.values())
                for f in feats:
                    others = [g for g in feats if g != f]
                    total = np.zeros(n_rows)
                    for size in range(len(others) + 1):
                        weight = factorial(size) * factorial(m - size - 1) / factorial(m)
                        for subset in itertools.combinations(others, size):
                            term = np.full(n_rows, weight)
                            for g in others:
                                term = term * (o[g] if g in subset else z[g])
                            total += term
                    phi[:, index[stage["columns"][f]]] += value * total * (o[f] - z[f])
    return margin, phi, base


# ---------------------------------------------------------------- data

def load_rows(ws, meta, share, columns):
    """Evaluation rows: (matrix per column name, tests, commits, failed flags, number of rounds)."""
    rounds = []
    for path in glob.glob(os.path.join(ws, "data", "rounds", "*.json")):
        r = json.load(open(path))
        if r.get("features"):
            rounds.append(r)
    rounds.sort(key=lambda r: r["date"])
    rounds = rounds[int(len(rounds) * (1 - share)):]
    failed = set()
    with open(os.path.join(ws, "data", "test_runs.jsonl")) as f:
        for line in f:
            run = json.loads(line)
            if run["outcome"] == "failed":
                failed.add((run["commit"], run["test"]))
    transform = CommitLogZscore() if meta.get("input_transform") == "commit_log_zscore" else None
    values, flags = [], []
    for r in rounds:
        table = FeatureTable(r["features"]["columns"], r["features"]["tests"], r["features"]["values"])
        if transform:
            table = transform.transform(table)
        pick = [table.columns.index(c) for c in columns]
        for test, row in zip(table.tests, table.values):
            values.append([np.nan if row[i] is None else row[i] for i in pick])
            flags.append((r["commit"], test) in failed)
    x = np.array(values, dtype=float).reshape(len(values), len(columns))
    return {c: x[:, i] for i, c in enumerate(columns)}, np.array(flags, dtype=bool), len(rounds)


def check_with_xgboost(stages, x_by_column, margin):
    try:
        import xgboost
    except ImportError:
        return "xgboost not installed here, margins not cross-checked"
    total = np.zeros(len(margin))
    for stage in stages:
        total += stage["intercept"]
        if stage["booster"] is None:
            continue
        booster = xgboost.Booster()
        booster.load_model(bytearray(stage["booster"].encode("utf-8")))
        data = xgboost.DMatrix(np.column_stack([x_by_column[c] for c in stage["columns"]]),
                               base_margin=np.zeros(len(margin)))
        total += booster.predict(data, output_margin=True)
    return f"max |margin - xgboost margin| = {np.abs(total - margin).max():.2e}"


# ---------------------------------------------------------------- one model

def analyse(ws, model_id, share):
    models = os.path.join(ws, "data", "models")
    if model_id is None:
        model_id = json.load(open(os.path.join(ws, "data", "state.json")))["current_model"]
    if not model_id:
        return {"ws": ws, "error": "no trained model (state.json current_model is empty): run `tsel train` first"}
    meta = json.load(open(os.path.join(models, f"{model_id}.json")))
    stages = read_model(os.path.join(models, f"{model_id}.bin"))
    columns = meta["features"]
    x, failed, n_rounds = load_rows(ws, meta, share, columns)
    margin, phi, base = margin_and_shap(stages, columns, x)
    xm = np.column_stack([x[c] for c in columns])
    additivity = float(np.abs(phi.sum(axis=1) + base - margin).max())
    gain, cover, weight = split_importance(stages, columns)
    shap_abs = np.abs(phi).mean(axis=0)
    rows = []
    for i, c in enumerate(columns):
        seen = ~np.isnan(xm[:, i])
        spread = float(np.nanstd(xm[:, i])) if seen.any() else 0.0
        corr = (float(np.corrcoef(xm[seen, i], phi[seen, i])[0, 1])
                if seen.sum() > 2 and spread > 0 and phi[seen, i].std() > 0 else float("nan"))
        rows.append({"column": c, "group": group_of(c),
                     "pre": meta.get("input_transform") == "commit_log_zscore" and c in GRAPH_MEASURE_COLUMNS,
                     "gain": gain[c], "cover": cover[c], "weight": weight[c], "shap": float(shap_abs[i]),
                     "shap_failed": float(phi[failed, i].mean()) if failed.any() else float("nan"),
                     "corr": corr, "missing": float(1 - seen.mean()), "constant": bool(seen.any() and spread == 0)})
    groups = defaultdict(lambda: defaultdict(float))
    for r, i in zip(rows, range(len(rows))):
        g = groups[r["group"]]
        for k in ("gain", "cover", "weight"):
            g[k] += r[k]
        g["columns"] += 1
    for name in groups:     # group SHAP: add the columns up per row first, then take the size
        idx = [i for i, r in enumerate(rows) if r["group"] == name]
        groups[name]["shap"] = float(np.abs(phi[:, idx].sum(axis=1)).mean())
        groups[name]["shap_failed"] = float(phi[failed][:, idx].sum(axis=1).mean()) if failed.any() else float("nan")
    return {"ws": ws, "model": model_id, "meta": meta, "rows": rows, "groups": dict(groups), "n_rows": len(margin),
            "n_failed": int(failed.sum()), "n_rounds": n_rounds, "n_trees": sum(len(s["trees"]) for s in stages),
            "n_stages": len(stages), "additivity": additivity, "xgboost_check": check_with_xgboost(stages, x, margin),
            "unknown": [r["column"] for r in rows if r["group"] == "other"]}


# ---------------------------------------------------------------- output

def pct(values):
    total = sum(values)
    return [100 * v / total if total else 0.0 for v in values]


def fmt_corr(v):
    return "n/a" if v != v else f"{v:+.2f}"


def render(result):
    out = []
    if "error" in result:
        return [f"## {result['ws']}", "", f"No model to analyse: {result['error']}.", ""]
    m, rows = result["meta"], result["rows"]
    out += [f"## {result['ws']}, model {result['model']}", "",
            f"Trained on commit `{m['trained_on'][:8]}`, pre-processing `{m.get('input_transform', 'none (stored before the setting existed)')}`, "
            f"{result['n_trees']} trees in {result['n_stages']} stage(s), {len(rows)} columns. "
            f"SHAP on {result['n_rows']} rows of the last {result['n_rounds']} stored rounds, {result['n_failed']} of them failing "
            f"(rows are in the model's training range, so this describes the model, not unseen data).",
            f"Checks: SHAP + expected value equals the margin within {result['additivity']:.1e}; {result['xgboost_check']}.", ""]
    g_gain, g_cover, g_weight = (dict(zip(result["groups"], pct([g[k] for g in result["groups"].values()])))
                                 for k in ("gain", "cover", "weight"))
    g_shap = dict(zip(result["groups"], pct([g["shap"] for g in result["groups"].values()])))
    out += ["### By input group (share of the total, %)", "",
            "| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for name in sorted(result["groups"], key=lambda n: -g_shap[n]):
        g = result["groups"][name]
        out.append(f"| {name} | {int(g['columns'])} | {g_gain[name]:.1f} | {g_cover[name]:.1f} | {g_weight[name]:.1f} "
                   f"| {g_shap[name]:.1f} | {g['shap_failed']:+.2f} |")
    for key in ("gain", "cover", "weight", "shap"):
        pcts = pct([r[key] for r in rows])
        for r, p in zip(rows, pcts):
            r[key + "_pct"] = p
    ranked = sorted(rows, key=lambda r: -r["shap"])
    head = ["| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |",
            "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]

    def line(rank, r):
        flag = " (pre-processed)" if r["pre"] else ""
        return (f"| {rank} | `{r['column']}`{flag} | {r['group']} | {r['gain_pct']:.1f} | {r['cover_pct']:.1f} | {r['weight_pct']:.1f} "
                f"| {r['shap_pct']:.1f} | {fmt_corr(r['corr'])} | {r['shap_failed']:+.2f} | {100 * r['missing']:.0f} |")
    if len(ranked) <= 30:
        out += ["", f"### All {len(ranked)} columns, by SHAP", ""] + head
        out += [line(i + 1, r) for i, r in enumerate(ranked)]
    else:
        out += ["", "### Top 15 columns, by SHAP", ""] + head + [line(i + 1, r) for i, r in enumerate(ranked[:15])]
        out += ["", "### Bottom 15 columns, by SHAP", ""] + head
        out += [line(len(ranked) - 14 + i, r) for i, r in enumerate(ranked[-15:])]
    never = [r["column"] for r in rows if r["weight"] == 0]
    constant = [r["column"] for r in rows if r["constant"]]
    empty = [r["column"] for r in rows if r["missing"] == 1.0]
    out += ["", f"Never used in a split: {', '.join(f'`{c}`' for c in never) or 'none'}.",
            f"Constant on the evaluation rows: {', '.join(f'`{c}`' for c in constant) or 'none'}.",
            f"Always missing on the evaluation rows: {', '.join(f'`{c}`' for c in empty) or 'none'}."]
    if result["unknown"]:
        out.append(f"Columns without a group (add a rule to GROUP_RULES): {', '.join(result['unknown'])}.")
    out.append("")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("targets", nargs="+", help="workspace folder, optionally :<model id>")
    p.add_argument("--share", type=float, default=1.0, help="last share of the stored rounds used as rows (1 = all)")
    p.add_argument("--out", help="write the markdown here (always printed too)")
    a = p.parse_args()
    out = ["# Feature importance of the risk models", "",
           "Made by `python tools/feature_importance.py " + " ".join(a.targets) + "`. "
           "gain = how much the splits on a column cut the training loss, cover = how many (hessian-weighted) rows pass "
           "through them, weight = number of splits; all as a share of the model total. SHAP % = mean absolute "
           "contribution of the column to the log-odds, as a share of the total. corr > 0 means a higher value "
           "raises the risk. Failing rows are few: treat small differences as noise, and columns that carry the "
           "same information (e.g. `distance_*`, `paths_*`) share their importance among themselves.", "",
           "Caveats: (1) few failing rows, so the order of columns with small shares is unstable; retraining on the same "
           "data with another pre-processing already reorders them. (2) Correlated columns split their importance "
           "arbitrarily; read the group totals first. (3) The rows are in the model's own training range. (4) A column "
           "that is missing on most rows (`missing %`) matters only for the few rows that have it. (5) Rerun after every "
           "`tsel train`; compare models only if they were trained on the same inputs and the same pre-processing.",
           "", "Rerun from the repository root: `python tools/feature_importance.py ws_cjson ws_rtdrive --out "
           "docs/evaluation/feature_importance.md` (`ws_x:0014` picks another model, `--share 0.25` only the last quarter of "
           "the stored rounds). New columns are picked up from the model; give them a group in GROUP_RULES at the top "
           "of the script, otherwise they appear under \"other\".", ""]
    for t in a.targets:
        ws, _, model = t.partition(":")
        out += render(analyse(ws, model or None, a.share))
    text = "\n".join(out)
    print(text)
    if a.out:
        with open(a.out, "x" if not os.path.exists(a.out) else "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
