"""Each tag relevance score alone against faults: failing vs passing (change, test) pairs of held-out
history, every learned score trained on earlier commits only. No XGBoost, no LLM, minutes.

    python tools/relevance_diagnostics.py <eval folder> <rtdrive|cjson>

Time split: commits 0-25 % = only history, 25-50 % = validation (cheap hyper-parameters are chosen
here), 50-100 % = test (the held-out half of the rolling split). Writes <eval folder>/diag_<p>.pickle and
prints markdown. Imports tools/learned_relevance.py (its tower, embedding and co-occurrence code).
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np

E, project = sys.argv[1], sys.argv[2]
sys.argv = ["x", E, project, "full"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import learned_relevance as L  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

commits = L.commits
N = len(commits)
VAL, TEST = (round(N * .25), round(N * .5)), (round(N * .5), N)
BINS = 10
FIXED = ("full", "coverage", "cooc_max", "cooc_sum", "cooc_top3", "idf_cos", "emb_cos", "emb_attn",
         "emb_fail_cos", "emb_fail_attn", "tt_pool", "tt_cross")


def column_pass(wanted, upto, extra=()):
    """{variant: {sha: {test: value or None}}} over commits[:upto], causal."""
    past = L.Past()
    cols = {v: {} for v in list(wanted) + list(extra)}
    for number, c in enumerate(commits[:upto]):
        s, change, tests, context = L.prepared(c.sha)
        ids = [x.id for x in tests]
        own = [x.tags for x in tests]
        slight = [x.slight for x in tests]
        past.see_tests([(x.id, [L.AT[t] for t in x.tags if t in L.AT]) for x in tests])
        if past.commits and past.commits % L.RETRAIN == 0:
            for kind in L.TOWER:
                if kind in wanted:
                    past.tower[kind] = L.fit_tower(kind, past.log)
        if tests:
            values = L.learned(past, change, own, slight, ids, wanted)
            for v in wanted:
                if v in values:
                    cols[v][c.sha] = dict(zip(ids, values[v]))
            for name, formula in (("full", "cosine"), ("coverage", "coverage")):
                if name in extra:
                    table = L.Relevance(formula).compute(context, tests)
                    cols[name][c.sha] = dict(zip(table.tests, [r[0] for r in table.values]))
        failed = {}
        for r in s.outcomes:
            failed[r.test] = failed.get(r.test, False) or r.outcome == "failed"
        ran = [x for x in tests if x.id in failed]
        past.update(None if change is None else [L.AT[t] for t in change.tags if t in L.AT],
                    [[L.AT[t] for t in x.tags if t in L.AT] for x in ran], [failed[x.id] for x in ran])
    return cols


outcome, base = {}, {}
runs, fails = {}, {}
for c in commits:
    f = {}
    for r in L.kept[c.sha].outcomes:
        f[r.test] = f.get(r.test, False) or r.outcome == "failed"
    outcome[c.sha] = f
    base[c.sha] = {t: (fails.get(t, 0) + 0.1) / (runs.get(t, 0) + 10.0) for t in f}
    for t, x in f.items():
        runs[t] = runs.get(t, 0) + 1
        fails[t] = fails.get(t, 0) + x


def pairs(col, part):
    """rows (sha, test, failed, score, base); a missing score = -1."""
    rows = []
    for c in commits[part[0]:part[1]]:
        for t, f in outcome[c.sha].items():
            v = col.get(c.sha, {}).get(t)
            rows.append((c.sha, t, f, -1.0 if v is None else v, base[c.sha][t]))
    return rows


def stratified_auc(rows):
    """AUC inside groups of tests with a similar earlier failure rate, weighted by pos x neg."""
    order = sorted(range(len(rows)), key=lambda i: rows[i][4])
    total = weight = 0.0
    for k in range(BINS):
        part = [rows[i] for i in order[k * len(rows) // BINS:(k + 1) * len(rows) // BINS]]
        label = [r[2] for r in part]
        a, _ = L.auc_ap([r[3] for r in part], label)
        if a is not None:
            w = sum(label) * (len(label) - sum(label))
            total += a * w
            weight += w
    return total / weight if weight else None


def per_change(rows, mask=None):
    """mean percentile of the failing tests among the tests of their change (1 = top), hit@1/3/10 over
    failing commits."""
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)
    pct, hits, n = [], {1: 0, 3: 0, 10: 0}, 0
    for sha, rs in by.items():
        sc = np.array([r[3] for r in rs])
        fl = [i for i, r in enumerate(rs) if r[2] and (mask is None or mask(r))]
        if not fl or len(rs) < 2:
            continue
        n += 1
        best = len(rs)
        for i in fl:
            greater, equal = (sc > sc[i]).sum(), (sc == sc[i]).sum()
            rank = 1 + greater + (equal - 1) / 2
            best = min(best, rank)
            pct.append(1 - (rank - 1) / (len(rs) - 1))
        for k in hits:
            hits[k] += best <= k
    return float(np.mean(pct)), {k: v / n for k, v in hits.items()}, n


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def incremental(val_rows, test_rows):
    """Test AUC of a logistic model on logit(rate) alone and on logit(rate) + the score, fitted on the validation slice."""
    def x(rows, with_score):
        base_x = logit(np.array([r[4] for r in rows]))[:, None]
        return np.hstack([base_x, np.array([r[3] for r in rows])[:, None]]) if with_score else base_x
    y_val = [r[2] for r in val_rows]
    out = []
    for with_score in (False, True):
        m = LogisticRegression(C=10.0, max_iter=500).fit(x(val_rows, with_score), y_val)
        out.append(L.auc_ap(m.decision_function(x(test_rows, with_score)), [r[2] for r in test_rows])[0])
    return out


def measure(name, col, full_col):
    val, test = pairs(col, VAL), pairs(col, TEST)
    label = [r[2] for r in test]
    auc, ap = L.auc_ap([r[3] for r in test], label)
    zero = [full_col.get(r[0], {}).get(r[1]) == 0.0 for r in test]
    sub = [(r[3], r[2]) for r, z in zip(test, zero) if z]
    a0, ap0 = L.auc_ap([s for s, _ in sub], [f for _, f in sub])
    pct, hits, n = per_change(test)
    zmap = {(r[0], r[1]): z for r, z in zip(test, zero)}
    pct0, _, _ = per_change(test, lambda r: zmap[(r[0], r[1])])
    alone, both = incremental(val, test)
    return dict(auc=auc, ap=ap, auc0=a0, ap0=ap0, pct=pct, hit=hits, pct0=pct0, strat=stratified_auc(test),
                strat_val=stratified_auc(val), auc_val=L.auc_ap([r[3] for r in val], [r[2] for r in val])[0],
                rate_alone=alone, rate_plus=both, commits=n, pairs=len(test), failing=int(sum(label)),
                zero_pairs=int(sum(zero)), zero_failing=int(sum(r[2] for r, z in zip(test, zero) if z)))


if __name__ == "__main__":
    t0 = time.time()
    tuned = {}
    val_end = VAL[1]

    def val_score(col):
        return stratified_auc(pairs(col, VAL))

    # cheap hyper-parameters on the validation slice (trained on earlier commits only)
    log = []
    for k in (5.0, 20.0, 80.0):
        L.K = k
        col = column_pass(("cooc_top3",), val_end)["cooc_top3"]
        log.append(("cooc_top3", f"prior K={k:g}", val_score(col), k))
    tuned["cooc"] = max((x for x in log if x[0] == "cooc_top3"), key=lambda x: x[2])[3]
    L.K = tuned["cooc"]
    emb = []
    for d in (8, 16, 32):
        for tau in (1.0, 5.0, 10.0):
            L.DIM, L.TAU = d, tau
            cols = column_pass(("emb_cos", "emb_attn"), val_end)
            for v in ("emb_cos", "emb_attn"):
                emb.append((v, f"dim={d} tau={tau:g}", val_score(cols[v]), (d, tau)))
    log += emb
    for v in ("emb_cos", "emb_attn"):
        tuned[v] = max((x for x in emb if x[0] == v), key=lambda x: x[2])[3]
    print(f"tuning of cooc/embeddings done ({time.time() - t0:.0f}s)", flush=True)
    tower = []
    for kind in L.TOWER:
        for d in (8, 16, 32):
            for sharp in ((1.0,) if kind == "tt_pool" else (1.0, 3.0)):
                for l2 in (1e-3, 1e-2):
                    L.DIM, L.SHARP, L.L2 = d, sharp, l2
                    col = column_pass((kind,), val_end)[kind]
                    tower.append((kind, f"dim={d} sharp={sharp:g} l2={l2:g}", val_score(col), (d, sharp, l2)))
                    print(tower[-1][:3], f"({time.time() - t0:.0f}s)", flush=True)
    log += tower
    for kind in L.TOWER:
        tuned[kind] = max((x for x in tower if x[0] == kind), key=lambda x: x[2])[3]

    # final pass over everything with the chosen values
    result = {}
    cols = {}
    L.K = tuned["cooc"]
    cols.update(column_pass(("cooc_max", "cooc_sum", "cooc_top3", "idf_cos"), N, extra=("full", "coverage")))
    L.DIM, L.TAU = tuned["emb_cos"]
    cols["emb_cos"] = column_pass(("emb_cos", "emb_fail_cos"), N)["emb_cos"]
    cols["emb_fail_cos"] = column_pass(("emb_fail_cos",), N)["emb_fail_cos"]
    L.DIM, L.TAU = tuned["emb_attn"]
    c2 = column_pass(("emb_attn", "emb_fail_attn"), N)
    cols["emb_attn"], cols["emb_fail_attn"] = c2["emb_attn"], c2["emb_fail_attn"]
    L.DIM, L.SHARP, L.L2 = tuned["tt_pool"]
    cols["tt_pool"] = column_pass(("tt_pool",), N)["tt_pool"]
    L.DIM, L.SHARP, L.L2 = tuned["tt_cross"]
    cols["tt_cross"] = column_pass(("tt_cross",), N)["tt_cross"]
    cols["test failure rate"] = {c.sha: dict(base[c.sha]) for c in commits}
    for name, col in cols.items():
        result[name] = measure(name, col, cols["full"])
    pickle.dump(dict(result=result, tuned=tuned, log=log, split=(VAL, TEST)), open(Path(E) / f"diag_{project}.pickle", "wb"))
    print(f"done ({time.time() - t0:.0f}s)")
    print(tuned)
