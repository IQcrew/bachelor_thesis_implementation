"""Tag relevance with the algorithm of a small language model (numpy, trained on earlier history only).

A change and a test are written as one short "sentence" of tag tokens: [change tags] SEP [test tags].
A one-layer transformer encoder (token + segment embeddings, single-head self-attention with learned
Q/K/V/O projections, residual, output tied to the tag embeddings) is trained like BERT: hide one tag,
predict it from the others. Training sentences are the earlier failing events (change tags + the
tags of a test that failed under it), the earlier changes alone, and every test alone, so the model
learns which tags occur together and how the surrounding tags shift a tag's meaning (contextual
vectors). Relevance of (change, test) = how much the change's tags raise the probability of the test's
tags: mean over the test's tags b of log P(b | change tags, other test tags) - log P(b | other test tags)
(contextual pointwise mutual information). Variant "uniform": the attention weights are fixed to a
plain average of the tags (a bag-of-tags, CBOW-like context) instead of learned.

    python tools/token_lm_relevance.py <eval folder> <rtdrive|cjson>

Needs the validation/test split and measures of tools/relevance_diagnostics.py; adds its rows to
<eval folder>/diag_<p>.pickle.
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np

E_DIR, project = sys.argv[1], sys.argv[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import relevance_diagnostics as D  # noqa: E402
import learned_relevance as L  # noqa: E402

V = L.V
SEP, MASK, PAD = V, V + 1, V + 2
RETRAIN = 60


class TagLM:
    def __init__(self, d=32, attn=True, seed=0):
        self.d, self.attn = d, attn
        r = np.random.default_rng(seed)
        s = 1 / np.sqrt(d)
        self.p = dict(E=r.normal(0, .3, (V + 2, d)), S=r.normal(0, .3, (2, d)), b=np.zeros(V),
                      Wq=r.normal(0, s, (d, d)), Wk=r.normal(0, s, (d, d)), Wv=r.normal(0, s, (d, d)),
                      Wo=r.normal(0, s, (d, d)))

    def forward(self, tok, seg, m):
        """tok (B,L) with PAD=V+2 entries; m (B,) position whose logits we want."""
        p, d = self.p, self.d
        pad = tok == PAD
        X = p["E"][np.where(pad, 0, tok)] + p["S"][seg]
        Q, K, Vv = X @ p["Wq"], X @ p["Wk"], X @ p["Wv"]
        if self.attn:
            sc = np.einsum("bid,bjd->bij", Q, K) / np.sqrt(d)
            sc = np.where(pad[:, None, :], -1e9, sc)
            A = np.exp(sc - sc.max(-1, keepdims=True))
            A /= A.sum(-1, keepdims=True)
        else:
            A = (~pad)[:, None, :] / np.maximum((~pad).sum(1), 1)[:, None, None] * np.ones((1, tok.shape[1], 1))
        C = A @ Vv
        H = X + C @ p["Wo"]
        h = H[np.arange(len(tok)), m]
        logits = h @ p["E"][:V].T + p["b"]
        return logits, (tok, seg, m, pad, X, Q, K, Vv, A, C, h)

    def backward(self, cache, dlogits):
        p, d = self.p, self.d
        tok, seg, m, pad, X, Q, K, Vv, A, C, h = cache
        g = {k: np.zeros_like(v) for k, v in p.items()}
        g["b"] = dlogits.sum(0)
        g["E"][:V] += dlogits.T @ h
        dh = dlogits @ p["E"][:V]
        dH = np.zeros_like(X)
        dH[np.arange(len(tok)), m] = dh
        dX = dH.copy()
        dC = dH @ p["Wo"].T
        g["Wo"] = np.einsum("bld,ble->de", C, dH)
        dVv = np.einsum("bij,bid->bjd", A, dC)
        dQ = dK = 0.0
        if self.attn:
            dA = np.einsum("bid,bjd->bij", dC, Vv)
            dsc = A * (dA - (dA * A).sum(-1, keepdims=True))
            dQ = np.einsum("bij,bjd->bid", dsc, K) / np.sqrt(d)
            dK = np.einsum("bij,bid->bjd", dsc, Q) / np.sqrt(d)
            g["Wq"] = np.einsum("bld,ble->de", X, dQ)
            g["Wk"] = np.einsum("bld,ble->de", X, dK)
            dX = dX + dQ @ p["Wq"].T + dK @ p["Wk"].T
        g["Wv"] = np.einsum("bld,ble->de", X, dVv)
        dX = dX + dVv @ p["Wv"].T
        dX = np.where(pad[..., None], 0.0, dX)
        np.add.at(g["E"], np.where(pad, 0, tok), dX)
        np.add.at(g["S"], cache[1], dX)
        return g

    def fit(self, sentences, steps=300, batch=128, lr=0.01, seed=0):
        r = np.random.default_rng(seed)
        sentences = [x for x in sentences if x[0] or x[1]]
        m_, v_ = {k: np.zeros_like(x) for k, x in self.p.items()}, {k: np.zeros_like(x) for k, x in self.p.items()}
        for step in range(1, steps + 1):
            pick = r.integers(0, len(sentences), batch)
            seqs = [sentences[i] for i in pick]
            tok, seg, tags = pad_batch(seqs)
            pos = np.array([r.choice(np.flatnonzero(t)) for t in tags])
            y = tok[np.arange(len(tok)), pos].copy()
            tok[np.arange(len(tok)), pos] = MASK
            logits, cache = self.forward(tok, seg, pos)
            P = np.exp(logits - logits.max(1, keepdims=True))
            P /= P.sum(1, keepdims=True)
            P[np.arange(len(y)), y] -= 1
            grads = self.backward(cache, P / len(y))
            for k, x in self.p.items():
                gk = grads[k] + 1e-4 * x
                m_[k] = 0.9 * m_[k] + 0.1 * gk
                v_[k] = 0.999 * v_[k] + 0.001 * gk ** 2
                x -= lr * (m_[k] / (1 - 0.9 ** step)) / (np.sqrt(v_[k] / (1 - 0.999 ** step)) + 1e-8)

    def logprob(self, tok, seg, pos, target):
        logits, _ = self.forward(tok, seg, pos)
        logits = logits - logits.max(1, keepdims=True)
        return logits[np.arange(len(target)), target] - np.log(np.exp(logits).sum(1))


def pad_batch(seqs):
    """seqs: [(change idx, test idx)] -> tok, seg, is-a-tag mask (before any masking)."""
    rows = [list(a[:10]) + [SEP] + list(b[:10]) for a, b in seqs]
    segs = [[0] * len(a[:10]) + [1] * (1 + len(b[:10])) for a, b in seqs]
    width = max(len(r) for r in rows)
    tok = np.full((len(rows), width), PAD)
    seg = np.zeros((len(rows), width), dtype=int)
    for i, (r, s) in enumerate(zip(rows, segs)):
        tok[i, :len(r)] = r
        seg[i, :len(s)] = s
    return tok, seg, (tok < V)


def pmi(model, change, tests):
    """Per test: mean over its tags of log P(b | change, rest) - log P(b | rest); None for a test without tags."""
    seqs, owner, target = [], [], []
    for i, b in enumerate(tests):
        for j, t in enumerate(b[:10]):
            rest = list(b[:10])
            rest[j] = MASK
            seqs += [(change, rest), ([], rest)]
            owner.append(i)
            target.append(t)
    if not seqs:
        return [None] * len(tests)
    tok, seg, _ = pad_batch(seqs)
    pos = np.array([min(len(s[0][:10]), len(tok[0])) + 1 + int(np.flatnonzero(np.array(s[1][:10]) == MASK)[0]) for s in seqs])
    lp = model.logprob(tok, seg, pos, np.repeat(target, 2))
    gain = lp[0::2] - lp[1::2]
    out = [[] for _ in tests]
    for o, gn in zip(owner, gain):
        out[o].append(gn)
    return [float(np.mean(x)) if x else None for x in out]


def column_pass(upto, d, attn, steps=300):
    """{sha: {test: value}} for commits[:upto], model refit every 60 commits on earlier ones."""
    cols, sentences, test_seen, model = {}, [], set(), None
    for number, c in enumerate(D.commits[:upto]):
        s, change, tests, context = L.prepared(c.sha)
        a = [L.AT[t] for t in change.tags if t in L.AT] if change is not None else None
        tags = {x.id: [L.AT[t] for t in x.tags if t in L.AT] for x in tests}
        for tid, tg in tags.items():
            if tid not in test_seen and tg:
                test_seen.add(tid)
                sentences.append(([], tg))
        if number and number % RETRAIN == 0:
            model = TagLM(d, attn)
            model.fit(sentences, steps=steps)
        if tests:
            if a is None:
                cols[c.sha] = {x.id: None for x in tests}
            elif model is None:
                cols[c.sha] = {x.id: None for x in tests}
            elif not a:
                cols[c.sha] = {x.id: (0.0 if tags[x.id] else None) for x in tests}
            else:
                vals = pmi(model, a, [tags[x.id] for x in tests])
                cols[c.sha] = dict(zip([x.id for x in tests], vals))
        if a is not None:
            sentences.append((a, []))
            failed = {}
            for r in s.outcomes:
                failed[r.test] = failed.get(r.test, False) or r.outcome == "failed"
            for tid, f in failed.items():
                if f and tags.get(tid):
                    sentences.append((a, tags[tid]))
    return cols


if __name__ == "__main__":
    t0 = time.time()
    path = Path(E_DIR) / f"diag_{project}.pickle"
    saved = pickle.load(open(path, "rb"))
    grid = []
    for d in (16, 32):
        for steps in (300, 1500):
            for attn in (True, False):
                col = column_pass(D.VAL[1], d, attn, steps)
                grid.append(("lm", f"dim={d} steps={steps} attention={'learned' if attn else 'uniform'}",
                             D.stratified_auc(D.pairs(col, D.VAL)), (d, attn, steps)))
                print(grid[-1][:3], f"({time.time() - t0:.0f}s)", flush=True)
    best = {flag: max((x for x in grid if x[3][1] == flag), key=lambda x: x[2])[3] for flag in (True, False)}
    saved["lm_tuned"] = best
    saved["log"] = [x for x in saved["log"] if x[0] != "lm"] + grid
    fullcol = D.column_pass((), D.N, extra=("full",))["full"]
    for name, flag in (("lm_attn", True), ("lm_uniform", False)):
        col = column_pass(D.N, *best[flag])
        saved["result"][name] = D.measure(name, col, fullcol)
    pickle.dump(saved, open(path, "wb"))
    print("done", f"({time.time() - t0:.0f}s)", best)
