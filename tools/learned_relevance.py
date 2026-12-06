"""Offline experiment: a learned tag relevance instead of the hand-written overlap (`relevance` column).
Changes nothing in tsel. Like tools/ablation_llm.py it takes the prepared samples and the stored tag
answers of the 5 December 2026 run, replaces ONLY the `relevance` column (the fixed score is
recomputed from it, as the tool would), and evaluates with the modules of `tsel evaluate`.
The language model is never asked.

    python tools/learned_relevance.py <eval folder> <rtdrive|cjson> [variant,variant,...]

Run from the repository root. Writes <eval folder>/learned_<p>_<variant>.pickle;
tools/learned_relevance_report.py turns them into tables.

Every learned value is causal: it uses only commits strictly before the evaluated one (one pass in
time order, so a training sample never sees its own outcomes and a held-out sample sees the earlier
held-out commits, like the history inputs do).

Variants (column `relevance` replaced):
  full         the current formula               none      no `relevance` column (control)
  cooc_max     co-occurrence: for every pair (change tag a, test tag b) the smoothed share of earlier
  cooc_sum     runs of tests with b, under changes with a, that failed ((fails + K p0) / (runs + K),
  cooc_top3    p0 = global failure rate); a (change, test) value from the pairs a x b: the maximum,
               the sum of (p - p0), the mean of the 3 largest. Unseen pairs = p0.
  idf_cos      cosine of strength x weight vectors, weight ln(1 + (n+1)/(df+1)), df = earlier changes
               carrying the tag
  idf_fail     the same, df = earlier failing (change, test) events whose change or test carries the tag
  idf_jacc     weighted Jaccard with the weights of idf_cos
  idf_cooc     idf_cos + lift/(1+lift), lift = cooc_max / p0
Training-free embeddings (no labels, no second model): tags that sit on the same change or the same test
are neighbours; PPMI of the neighbour counts, SVD to 16 dimensions (word2vec-like), rows normalised.
  emb_cos      cosine of the pooled (mean, strength-weighted) change vector and test vector
  emb_attn     one self-attention layer over the tags of the change and of the test (context mixing), then
               every test tag attends over the change tags (softmax of 5 x cosine); value = mean cosine
               of a test tag with what it attended to
  tt_pool      (supervised, the more complex option) two-tower: change vector = mean of the learned vectors
               of its tags, test vector = mean of the test tower's vectors of its tags, logistic on the dot
               product, trained on earlier (change, test) pairs failed/passed; refit every 60 commits
  tt_cross     the same with cross attention: every test tag attends over the change tags (softmax of the
               dot products), score = mean over test tags of the attended dot product
  emb_fail_*   the same, the neighbour counts also link a change's tags with the tags of tests that
               failed under it (earlier history only)
Models: "default" and "s1".."s5" (subsample 0.8 with that seed), as in ablation_llm.py.
"""
import dataclasses
import pickle
import sys
import time
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE))
from common import SPLITS, load  # noqa: E402
from tsel.pipelines import evaluate as ev, evaluate_folds as folds, evaluate_settings as sett  # noqa: E402
from tsel.pipelines.samples import older  # noqa: E402
from tsel.assembly import build_experiment  # noqa: E402
from tsel.config import load_config  # noqa: E402
from tsel.modules.features.relevance import GENERAL, SLIGHT, Relevance  # noqa: E402
from tsel.modules.llm.local_llama import LocalLlama  # noqa: E402
from tsel.modules.risk.xgboost_model import XgboostModel  # noqa: E402
from tsel.pipelines.fractions import by_count, by_time  # noqa: E402
from tsel.types import Campaign, CampaignItem, FeatureTable  # noqa: E402


def _blocked(self, prompt):
    raise RuntimeError("a request to the LLM server was blocked")


LocalLlama.complete = _blocked

LEARNED = ("cooc_max", "cooc_sum", "cooc_top3", "idf_cos", "idf_fail", "idf_jacc", "idf_cooc")
EMBED = ("emb_cos", "emb_attn", "emb_fail_cos", "emb_fail_attn")
TOWER = ("tt_pool", "tt_cross")
ALL = ("full", "none") + LEARNED + EMBED + TOWER
RETRAIN, STEPS, LR, L2, SHARP = 60, 150, 0.03, 1e-3, 1.0     # supervised two-tower: refit every 60 commits, on earlier ones only
DIM, TAU, ALPHA = 16, 5.0, 0.75     # embedding size, attention sharpness, context smoothing; not tuned
MODELS = ("default", "s1", "s2", "s3", "s4", "s5")
SHARES = (1, 5, 10, 20)
AVERAGE = (1, 5)            # target of the mean share per change
COLD = (0.1, 0.2)
COLD_BLOCK = 0.2
K = 20.0                    # prior strength of the co-occurrence smoothing, in runs; not tuned
TOP = 3
AVERAGE_MODE = sett.Setting(average=True, cap=0.0, campaign=(("overhead_s", 0.0),))

project = sys.argv[2]
chosen = sys.argv[3].split(",") if len(sys.argv) > 3 else list(ALL)
assert all(v in ALL for v in chosen), chosen

config = load_config(HERE / f"ws_{project}")
assert not config.risk.default_model, 'set default_model = "" under [risk]'
exp = build_experiment(config)
records, main, commits, _, splits, _, _ = load(project, exp.tools, config)
kept = pickle.load(open(HERE / f"samples_{project}.pickle", "rb"))["real"]
answers = pickle.load(open(HERE / f"answers_{project}.pickle", "rb"))
tagset = exp.tools.store.tagset()
groups = {t.name: t.group for t in tagset.tags if t.group}
categories = {t.name: t.category for t in tagset.tags if t.category}
VOCAB = sorted(t.name for t in tagset.tags if t.category != GENERAL)
AT = {t: i for i, t in enumerate(VOCAB)}
V = len(VOCAB)


# ---- the learned values --------------------------------------------------------------------------

class Past:
    """What the earlier commits say; update() after each commit."""

    def __init__(self):
        self.runs, self.fails = np.zeros((V, V)), np.zeros((V, V))
        self.n, self.f = 0, 0                       # (change, test) runs and failures so far
        self.commits = 0
        self.df = np.zeros(V)                       # earlier changes carrying the tag
        self.df_fail = np.zeros(V)                  # earlier failing events whose change or test carries it
        self.docs = np.zeros((V, V))                # neighbours: tags on the same change or the same test
        self.links = np.zeros((V, V))               # change tag - tag of a test that failed under it
        self.seen_tests = set()
        self.log = []                               # per commit: (change tag idx, [(test tag idx, failed)])
        self.tower = {}                             # variant -> (E, F, g, b), fitted on earlier commits

    def see_tests(self, tests):
        """tests: [(id, tag idx list)]; a test's own tags are known before any run (no outcome)."""
        for tid, tags in tests:
            if tid not in self.seen_tests:
                self.seen_tests.add(tid)
                self.docs[np.ix_(tags, tags)] += 1.0

    def embeddings(self, links):
        m = self.docs + (self.links if links else 0.0)
        np.fill_diagonal(m, 0.0)
        total = m.sum()
        if total <= 0:
            return np.zeros((V, DIM))
        row = m.sum(axis=1)
        col = np.power(row, ALPHA)
        col = col / col.sum() * total
        with np.errstate(divide="ignore", invalid="ignore"):
            ppmi = np.log(m * total / (np.outer(row, col) + 1e-12) + 1e-12)
        ppmi = np.where((m > 0) & (ppmi > 0), ppmi, 0.0)
        u, sv, _ = np.linalg.svd(ppmi, full_matrices=False)
        e = u[:, :DIM] * np.sqrt(sv[:DIM])
        if e.shape[1] < DIM:
            e = np.hstack([e, np.zeros((V, DIM - e.shape[1]))])
        norm = np.linalg.norm(e, axis=1, keepdims=True)
        return np.where(norm > 1e-9, e / np.where(norm > 1e-9, norm, 1), 0.0)

    def p0(self):
        return (self.f + 0.1) / (self.n + 10.0)

    def pairs(self):
        return (self.fails + K * self.p0()) / (self.runs + K)

    def idf(self):
        return np.log(1.0 + (self.commits + 1.0) / (self.df + 1.0))

    def idf_fail(self):
        return np.log(1.0 + (self.f + 1.0) / (self.df_fail + 1.0))

    def update(self, change_idx, tests, failed):
        """tests: [(tag idx list)], failed: [bool], same order."""
        self.commits += 1
        self.log.append((None if change_idx is None else list(change_idx),
                           [(list(t), bool(f)) for t, f in zip(tests, failed)]))
        self.n += len(tests)
        self.f += sum(failed)
        if change_idx is None:
            return
        self.df[change_idx] += 1
        if len(change_idx) > 1:
            self.docs[np.ix_(change_idx, change_idx)] += 1.0
        if not len(change_idx):
            return
        tm = np.zeros((len(tests), V))
        for row, tags in enumerate(tests):
            tm[row, tags] = 1.0
        y = np.array(failed, dtype=float)
        self.runs[np.ix_(change_idx, range(V))] += tm.sum(axis=0)
        self.fails[np.ix_(change_idx, range(V))] += y @ tm
        for row in np.flatnonzero(y):
            self.df_fail[np.union1d(np.array(change_idx, dtype=int), np.array(tests[row], dtype=int))] += 1
            if tests[row]:
                self.links[np.ix_(change_idx, tests[row])] += 1.0
                self.links[np.ix_(tests[row], change_idx)] += 1.0


def _padded(rows):
    width = max(1, max((len(r) for r in rows), default=1))
    idx = np.zeros((len(rows), width), dtype=int)
    mask = np.zeros((len(rows), width))
    for i, r in enumerate(rows):
        idx[i, :len(r)] = r
        mask[i, :len(r)] = 1.0
    return idx, mask


def _score(kind, E, F, A, ma, B, mb):
    """Score of each pair and what the backward pass needs."""
    ea, fb = E[A], F[B]                                   # n x Ta x d, n x Tb x d
    if kind == "tt_pool":
        c = (ea * ma[..., None]).sum(1) / ma.sum(1, keepdims=True)
        t = (fb * mb[..., None]).sum(1) / mb.sum(1, keepdims=True)
        return (c * t).sum(1), (ea, fb, c, t)
    z = np.einsum("nad,nbd->nab", ea, fb)
    zz = np.where(ma[:, :, None] > 0, SHARP * z, -1e9)
    p = np.exp(zz - zz.max(1, keepdims=True))
    p = p / p.sum(1, keepdims=True)
    sb = (p * z).sum(1)                                   # n x Tb
    return (sb * mb).sum(1) / mb.sum(1), (ea, fb, z, p, sb)


def _grads(kind, E, F, A, ma, B, mb, cache, ds):
    """ds: d loss / d score per pair. Gradients of E and F."""
    gE, gF = np.zeros_like(E), np.zeros_like(F)
    if kind == "tt_pool":
        ea, fb, c, t = cache
        dc = ds[:, None] * t / ma.sum(1, keepdims=True)    # n x d, per member after the mask
        dt = ds[:, None] * c / mb.sum(1, keepdims=True)
        np.add.at(gE, A, dc[:, None, :] * ma[..., None])
        np.add.at(gF, B, dt[:, None, :] * mb[..., None])
        return gE, gF
    ea, fb, z, p, sb = cache
    dsb = ds[:, None] * mb / mb.sum(1, keepdims=True)      # n x Tb
    dz = dsb[:, None, :] * p * (1.0 + SHARP * (z - sb[:, None, :])) * ma[:, :, None]
    np.add.at(gE, A, np.einsum("nab,nbd->nad", dz, fb))
    np.add.at(gF, B, np.einsum("nab,nad->nbd", dz, ea))
    return gE, gF


def fit_tower(kind, pairs, seed=0):
    """Logistic two-tower on the pairs of earlier commits (positives all, 1 in 4 negatives, weight 4)."""
    rng = np.random.default_rng(seed)
    a_rows, b_rows, y, w = [], [], [], []
    for change, tests in pairs:
        if not change:
            continue
        for tags, failed in tests:
            if not tags or (not failed and rng.random() > 0.25):
                continue
            a_rows.append(change)
            b_rows.append(tags)
            y.append(float(failed))
            w.append(1.0 if failed else 4.0)
    if sum(y) < 5:
        return None
    A, ma = _padded(a_rows)
    B, mb = _padded(b_rows)
    y, w = np.array(y), np.array(w)
    E = rng.normal(0, 0.3, (V, DIM))
    F = rng.normal(0, 0.3, (V, DIM))
    g, b0 = 1.0, np.log(w[y > 0].sum() / w[y == 0].sum())
    params = [E, F, np.array([g]), np.array([b0])]
    m = [np.zeros_like(x) for x in params]
    v = [np.zeros_like(x) for x in params]
    total = w.sum()
    for step in range(1, STEPS + 1):
        s, cache = _score(kind, params[0], params[1], A, ma, B, mb)
        logit = params[2][0] * s + params[3][0]
        pr = 1 / (1 + np.exp(-logit))
        dl = w * (pr - y) / total
        gE, gF = _grads(kind, params[0], params[1], A, ma, B, mb, cache, dl * params[2][0])
        grads = [gE + L2 * params[0], gF + L2 * params[1], np.array([(dl * s).sum()]), np.array([dl.sum()])]
        for i, (x, gr) in enumerate(zip(params, grads)):
            m[i] = 0.9 * m[i] + 0.1 * gr
            v[i] = 0.999 * v[i] + 0.001 * gr ** 2
            x -= LR * (m[i] / (1 - 0.9 ** step)) / (np.sqrt(v[i] / (1 - 0.999 ** step)) + 1e-8)
    return params


def towers(past, change, own, kinds):
    """{variant: [value per test]} with the last fitted towers: sigmoid of the logit."""
    out = {}
    a = [AT[t] for t in change.tags if t in AT]
    for kind in kinds:
        model = past.tower.get(kind)
        vals = []
        for tags in own:
            b = [AT[t] for t in tags if t in AT]
            if not b:
                vals.append(None)
            elif model is None or not a:
                vals.append(past.p0())
            else:
                A, ma = _padded([a])
                B, mb = _padded([b])
                s, _ = _score(kind, model[0], model[1], A, ma, B, mb)
                vals.append(float(1 / (1 + np.exp(-(model[2][0] * s[0] + model[3][0])))))
        out[kind] = vals
    return out


def strengths(tags, slight, vector):
    for t in tags:
        if t in AT:
            vector[AT[t]] = SLIGHT if t in slight else 1.0
    return vector


def _softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)


def _embedded(e, change, own, own_slight):
    """(cosine of the pooled vectors, attention value) per test, for the embedding matrix e."""
    a = [t for t in change.tags if t in AT]
    sa = np.array([SLIGHT if t in change.slight else 1.0 for t in a])
    xa = e[[AT[t] for t in a]] if a else np.zeros((0, DIM))
    pooled_c = (sa[:, None] * xa).sum(axis=0) if a else np.zeros(DIM)
    if a:
        xa = xa + _softmax(TAU * xa @ xa.T) @ xa        # context mixing among the change's tags
    cos, attn = [], []
    for tags, slight in zip(own, own_slight):
        b = [t for t in tags if t in AT]
        if not b:
            cos.append(None)
            attn.append(None)
            continue
        sb = np.array([SLIGHT if t in slight else 1.0 for t in b])
        xb = e[[AT[t] for t in b]]
        pooled_t = (sb[:, None] * xb).sum(axis=0)
        n = np.linalg.norm(pooled_c) * np.linalg.norm(pooled_t)
        cos.append(float(pooled_c @ pooled_t / n) if n > 1e-9 else 0.0)
        if not a:
            attn.append(0.0)
            continue
        xb = xb + _softmax(TAU * xb @ xb.T) @ xb
        mixed = _softmax(TAU * xb @ xa.T) @ xa          # every test tag attends over the change's tags
        nb = np.linalg.norm(xb, axis=1) * np.linalg.norm(mixed, axis=1)
        sim = np.where(nb > 1e-9, (xb * mixed).sum(axis=1) / np.where(nb > 1e-9, nb, 1), 0.0)
        attn.append(float((sb * sim).sum() / sb.sum()))
    return cos, attn


def learned(past, change, own, own_slight, ids, wanted):
    """{variant: [value or None per test]} from what `past` knows. change: TestTags or None;
    own: per test its tag list."""
    out = {v: [None] * len(ids) for v in LEARNED + EMBED + TOWER}
    if change is None:
        return out
    kinds = [k for k in TOWER if k in wanted]
    if kinds:
        out.update(towers(past, change, own, kinds))
    for links, (c_name, a_name) in ((False, ("emb_cos", "emb_attn")), (True, ("emb_fail_cos", "emb_fail_attn"))):
        if c_name in wanted or a_name in wanted:
            out[c_name], out[a_name] = _embedded(past.embeddings(links), change, own, own_slight)
    if not set(wanted) & set(LEARNED):
        return out
    a = [AT[t] for t in change.tags if t in AT]
    c = strengths(change.tags, change.slight, np.zeros(V))
    tm = np.zeros((len(ids), V))
    tmb = np.zeros((len(ids), V))
    for i in range(len(ids)):
        strengths(own[i], own_slight[i], tm[i])
        tmb[i] = tm[i] > 0
    p0 = past.p0()
    pm = past.pairs()
    w, wf = past.idf(), past.idf_fail()
    carried = tmb.sum(axis=0) > 0
    kit = {}
    for name, weight in (("idf_cos", w), ("idf_fail", wf)):
        a_vec = c * weight * carried
        t_mat = tm * weight
        norm = np.sqrt((a_vec ** 2).sum()) * np.sqrt((t_mat ** 2).sum(axis=1))
        with np.errstate(divide="ignore", invalid="ignore"):
            cos = np.where(norm > 0, t_mat @ a_vec / norm, 0.0)
        kit[name] = np.minimum(1.0, cos)
    a_vec, t_mat = c * w, tm * w
    upper = np.maximum(a_vec[None, :], t_mat).sum(axis=1)
    kit["idf_jacc"] = np.where(upper > 0, np.minimum(a_vec[None, :], t_mat).sum(axis=1) / np.where(upper > 0, upper, 1), 0.0)
    for i in range(len(ids)):
        b = np.flatnonzero(tmb[i])
        if not len(b):
            continue
        if a:
            sub = pm[np.ix_(a, b)].ravel()
            top = np.sort(sub)[-TOP:]
            mx, sm, tp = float(sub.max()), float((sub - p0).sum()), float(top.mean())
        else:
            mx, sm, tp = p0, 0.0, p0
        out["cooc_max"][i], out["cooc_sum"][i], out["cooc_top3"][i] = mx, sm, tp
        for name in ("idf_cos", "idf_fail", "idf_jacc"):
            out[name][i] = float(kit[name][i])
        lift = mx / p0
        out["idf_cooc"][i] = float(kit["idf_cos"][i]) + lift / (1.0 + lift)
    return out


def prepared(sha):
    s = kept[sha]
    change = answers["tags"].get(sha)
    tests = [dataclasses.replace(x, tags=answers["tests"][x.id].tags, slight=answers["tests"][x.id].slight)
             if x.id in answers["tests"] else x for x in s.tests]
    context = dataclasses.replace(s.context, change_tags=change, tag_groups=groups, tag_categories=categories)
    return s, change, tests, context


def build_samples(wanted=ALL):
    """{variant: {sha: Sample}} in one causal pass, for the variants wanted (and full)."""
    past = Past()
    variants = [v for v in ALL if v in wanted or v == "full"]
    samples = {v: {} for v in variants}
    column = {}                 # variant -> sha -> {test: value}, for the diagnostics
    for c in commits:
        s, change, tests, context = prepared(c.sha)
        ids = [x.id for x in tests]
        own = [x.tags for x in tests]
        own_slight = [x.slight for x in tests]
        full = Relevance().compute(context, tests) if tests else None
        past.see_tests([(x.id, [AT[t] for t in x.tags if t in AT]) for x in tests])
        if past.commits and past.commits % RETRAIN == 0:
            for kind in TOWER:
                if kind in wanted:
                    past.tower[kind] = fit_tower(kind, past.log)
        values = learned(past, change, own, own_slight, ids, wanted) if tests else {}
        for variant in variants:
            features, scores = dict(s.groups), s.scores
            if tests:
                if variant == "full":
                    table = full
                elif variant == "none":
                    keep = [i for i, n in enumerate(full.columns) if n != "relevance"]
                    table = FeatureTable([full.columns[i] for i in keep], full.tests,
                                         [[row[i] for i in keep] for row in full.values])
                else:
                    table = FeatureTable(full.columns, full.tests, [list(r) for r in full.values])
                    for row, value in zip(table.values, values[variant]):
                        row[0] = value
                if variant != "none":
                    features["relevance"] = table
                    shown = table
                    if variant in LEARNED + EMBED + TOWER:       # the fixed score is a mean with a 0-1 part
                        shown = FeatureTable(table.columns, table.tests, [
                            [None if r[0] is None else min(1.0, max(0.0, r[0]))] + r[1:] for r in table.values])
                        features_for_score = dict(features, relevance=shown)
                    else:
                        features_for_score = features
                else:                   # as ablation_llm.py: the group stays, without the column
                    features["relevance"] = table
                    features_for_score = features
                scores = exp.tools.cold_start.risk(exp.tools.input_builder.join(list(features_for_score.values())))
            nothing = s.no_change and (change is None or change.no_functional_change)
            samples[variant][c.sha] = dataclasses.replace(
                s, tests=tests, context=context, groups=features, scores=scores, no_change=nothing)
            if variant != "none" and tests:
                column.setdefault(variant, {})[c.sha] = dict(zip(table.tests, [r[0] for r in table.values]))
        failed = {}
        for r in s.outcomes:
            failed[r.test] = failed.get(r.test, False) or r.outcome == "failed"
        ran = [x for x in tests if x.id in failed]
        past.update(None if change is None else [AT[t] for t in change.tags if t in AT],
                    [[AT[t] for t in x.tags if t in AT] for x in ran], [failed[x.id] for x in ran])
    return samples, column


# ---- the diagnostics -----------------------------------------------------------------------------

def auc_ap(score, label):
    """AUC (ties averaged) and average precision."""
    label = np.asarray(label, dtype=bool)
    score = np.asarray(score, dtype=float)
    pos = int(label.sum())
    if not pos or pos == len(label):
        return None, None
    order = np.argsort(score, kind="mergesort")
    sorted_scores = score[order]
    ranks = np.empty(len(score))
    start = 0
    while start < len(score):
        end = start
        while end + 1 < len(score) and sorted_scores[end + 1] == sorted_scores[start]:
            end += 1
        ranks[order[start:end + 1]] = (start + end) / 2 + 1
        start = end + 1
    auc = (ranks[label].sum() - pos * (pos + 1) / 2) / (pos * (len(label) - pos))
    by = np.argsort(-score, kind="mergesort")
    hits = label[by]
    ap = float((np.cumsum(hits)[hits] / (np.flatnonzero(hits) + 1)).mean())
    return float(auc), ap


def diagnostics(column, held):
    """Per held-out part: pairs (commit, test) pooled; score alone against failing; on pairs that share no tag
    under the current formula; and the test's own earlier failure rate as the reference."""
    outcome = {}
    base = {}
    runs, fails = {}, {}
    for c in commits:
        failed = {}
        for r in kept[c.sha].outcomes:
            failed[r.test] = failed.get(r.test, False) or r.outcome == "failed"
        outcome[c.sha] = failed
        base[c.sha] = {t: (fails.get(t, 0) + 0.1) / (runs.get(t, 0) + 10.0) for t in failed}
        for t, f in failed.items():
            runs[t] = runs.get(t, 0) + 1
            fails[t] = fails.get(t, 0) + f
    result = {}
    for part, shas in held.items():
        rows = [(sha, t, f) for sha in shas for t, f in outcome[sha].items()]
        label = [f for _, _, f in rows]
        zero = [column["full"].get(sha, {}).get(t) == 0.0 for sha, t, _ in rows]
        info = dict(pairs=len(rows), failing=int(sum(label)), zero_pairs=int(sum(zero)),
                    zero_failing=int(sum(f for f, z in zip(label, zero) if z)),
                    missing=int(sum(column["full"].get(sha, {}).get(t) is None for sha, t, _ in rows)))
        for variant in column:
            score = [-1.0 if column[variant].get(sha, {}).get(t) is None else column[variant][sha][t] for sha, t, _ in rows]
            info[variant] = auc_ap(score, label)
            only = [(s, f) for s, f, z in zip(score, label, zero) if z]
            info[variant + " | no shared tag"] = auc_ap([s for s, _ in only], [f for _, f in only]) if only else (None, None)
        info["test failure rate"] = auc_ap([base[sha][t] for sha, t, _ in rows], label)
        only = [(base[sha][t], f) for (sha, t, f), z in zip(rows, zero) if z]
        info["test failure rate | no shared tag"] = auc_ap([s for s, _ in only], [f for _, f in only])
        result[part] = info
    return result


# ---- the evaluation ------------------------------------------------------------------------------

def exp_of(model):
    if model == "default":
        return exp
    params = {"seed": int(model[1:]), "subsample": 0.8, "colsample_bytree": 0.8}
    return dataclasses.replace(exp, risk=lambda name, columns, weight: XgboostModel(columns, weight, params=params))


def cell(change):
    return (change.commit, change.overall.caught, change.overall.caught + change.overall.missed,
            change.new.caught, change.overall.time_s, change.full_time_s)


def evaluate_variants(samples, chosen):
    runs = sorted((dataclasses.replace(r, date=c.date) for c in commits for r in records[c.sha].runs),
                  key=lambda r: r.date)
    failed = []
    for c in commits:
        outcomes = {}
        for r in records[c.sha].runs:
            outcomes[r.test] = outcomes.get(r.test, False) or r.outcome == "failed"
        failed.append(outcomes)
    new = dict(zip((c.sha for c in commits), folds.new_failures(failed)))
    parts = {"rolling": splits["rolling"], "single": splits["single"]}
    assert set(parts) == set(SPLITS)
    for share in COLD:
        at, size = round(len(commits) * share), round(len(commits) * COLD_BLOCK)
        parts[f"cold {share:.0%}"] = [(commits[:at], commits[at:at + size])]
    started = time.time()
    for variant in chosen:
        out = dict(results={}, info={})
        for split, blocks in parts.items():
            data = folds.Data.__new__(folds.Data)
            data.runs, data.new, data.sim, data.folds = runs, new, {}, []
            for train, block in blocks:
                training = [samples[variant][c.sha] for c in train]
                data.folds.append(folds.Fold(training, [samples[variant][c.sha] for c in block], {}, median(
                    sum(r.duration_s or 0.0 for r in s.outcomes) for s in training)))
            shared = ev.Shared()
            for model in MODELS:
                shared.windows = {}
                for fold in data.folds:
                    e = ev.Evaluation(exp_of(model), data, fold, shared, 20, lambda text: None)

                    def add(method, metric, changes):
                        out["results"].setdefault((split, model, method, metric), []).extend(cell(c) for c in changes)

                    for share in SHARES:
                        add("model", f"budget {share}", e.tool(sett.Setting(), share))
                        if model == "default":
                            add("fixed", f"budget {share}", e.tool(sett.Setting(fixed_only=True), share))
                    for share in AVERAGE:
                        add("model", f"average {share}", e.tool(AVERAGE_MODE, share))
                    for method, setting in (("model", sett.TODAY), ("fixed", sett.Setting(fixed_only=True))):
                        if method == "fixed" and model != "default":
                            continue
                        trained = None if setting.fixed_only else e.model(setting)
                        gate = e.exp.gate(setting.little, e._min_runs(setting), e.exp.min_failures
                                          if setting.min_failures is None else setting.min_failures)
                        taken = {}
                        for sample in fold.test:
                            past = older(runs, sample.context.head.date)
                            risks, durations = e._risks(setting, sample, past, trained, gate)
                            by_risk = sorted(risks, key=lambda x: (-risks[x], durations[x], x))
                            per_second = sorted(risks, key=lambda x: (-risks[x] / durations[x], durations[x], x))
                            picked = [(f"time {p}", by_time(per_second, durations, p)) for p in SHARES]
                            picked.append(("count 10", by_count(by_risk, 10, len(durations)) if durations else []))
                            for metric, tests in picked:
                                campaign = Campaign([CampaignItem(x, 0.0, durations[x], 0.0) for x in tests], 0.0)
                                taken.setdefault(metric, []).append(e.measure(sample, campaign, Campaign([], 0.0)))
                        for metric, changes in taken.items():
                            add(method, metric, changes)
                print(f"{project} {variant} {split} {model} ({time.time() - started:.0f}s)", flush=True)
            out["info"][split] = [dict(train=len(a), test=len(b)) for a, b in blocks]
        yield variant, out


if __name__ == "__main__":
    t0 = time.time()
    samples, column = build_samples(chosen)
    print(f"values computed ({time.time() - t0:.0f}s)", flush=True)
    held = {name: [c.sha for _, block in splits[name] for c in block] for name in ("rolling", "single")}
    diag = diagnostics(column, held)
    for variant, out in evaluate_variants(samples, chosen):
        out["diagnostics"] = diag
        out["k"] = K
        pickle.dump(out, open(HERE / f"learned_{project}_{variant}.pickle", "wb"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)
