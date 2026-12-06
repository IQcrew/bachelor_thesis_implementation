"""word2vec (skip-gram with negative sampling, numpy) over tag sets, trained on earlier history only.

Sentences: the tag set of every earlier change, of every test, and (variant "fail") the union of a change's
tags and the tags of a test that failed under it. Every two tags of a sentence are (centre, context).
Relevance of (change, test) = cosine of the mean input vectors of the change's and the test's tags.

    python tools/sgns_relevance.py <eval folder> <rtdrive|cjson>

Adds rows sgns and sgns_fail to <eval folder>/diag_<p>.pickle (see tools/relevance_diagnostics.py).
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
RETRAIN, NEG = 60, 5


def train(sentences, d, epochs, seed=0, lr=0.02, batch=256):
    r = np.random.default_rng(seed)
    centre, context = [], []
    for s in sentences:
        for a in s:
            for b in s:
                if a != b:
                    centre.append(a)
                    context.append(b)
    W = r.normal(0, 0.1, (V, d))
    C = np.zeros((V, d))
    if not centre:
        return W
    centre, context = np.array(centre), np.array(context)
    freq = np.bincount(context, minlength=V).astype(float) ** 0.75 + 1e-9
    freq /= freq.sum()
    for epoch in range(epochs):
        order = r.permutation(len(centre))
        for i in range(0, len(order), batch):
            idx = order[i:i + batch]
            c, o = centre[idx], context[idx]
            n = r.choice(V, (len(idx), NEG), p=freq)
            wc = W[c]
            pos = 1 / (1 + np.exp(-np.clip((wc * C[o]).sum(1), -10, 10)))
            neg = 1 / (1 + np.exp(-np.clip(np.einsum("bd,bkd->bk", wc, C[n]), -10, 10)))
            gW = (pos - 1)[:, None] * C[o] + np.einsum("bk,bkd->bd", neg, C[n])
            np.add.at(C, o, -lr * (pos - 1)[:, None] * wc)
            np.add.at(C, n, -lr * neg[..., None] * wc[:, None, :])
            np.add.at(W, c, -lr * gW)
    return W


def cosine(W, a, tests):
    ca = W[a].mean(0)
    out = []
    for b in tests:
        if not b:
            out.append(None)
            continue
        tb = W[b].mean(0)
        n = np.linalg.norm(ca) * np.linalg.norm(tb)
        out.append(float(ca @ tb / n) if n > 1e-9 else 0.0)
    return out


def column_pass(upto, d, epochs, fail):
    cols, sentences, seen, W = {}, [], set(), None
    for number, c in enumerate(D.commits[:upto]):
        s, change, tests, _ = L.prepared(c.sha)
        a = [L.AT[t] for t in change.tags if t in L.AT] if change is not None else None
        tags = {x.id: [L.AT[t] for t in x.tags if t in L.AT] for x in tests}
        for tid, tg in tags.items():
            if tid not in seen and len(tg) > 1:
                seen.add(tid)
                sentences.append(tg)
        if number and number % RETRAIN == 0:
            W = train(sentences, d, epochs)
        if tests:
            ids = [x.id for x in tests]
            cols[c.sha] = dict(zip(ids, cosine(W, a, [tags[i] for i in ids]) if W is not None and a else
                                   [(None if (W is None or a is None or not tags[i]) else 0.0) for i in ids]))
        if a is not None:
            if len(a) > 1:
                sentences.append(a)
            if fail:
                failed = {}
                for r in s.outcomes:
                    failed[r.test] = failed.get(r.test, False) or r.outcome == "failed"
                for tid, f in failed.items():
                    if f and tags.get(tid):
                        sentences.append(sorted(set(a) | set(tags[tid])))
    return cols


if __name__ == "__main__":
    t0 = time.time()
    path = Path(E_DIR) / f"diag_{project}.pickle"
    saved = pickle.load(open(path, "rb"))
    fullcol = D.column_pass((), D.N, extra=("full",))["full"]
    saved["sgns_tuned"] = {}
    for name, fail in (("sgns", False), ("sgns_fail", True)):
        grid = []
        for d in (16, 32):
            for epochs in (5, 20):
                col = column_pass(D.VAL[1], d, epochs, fail)
                grid.append((name, f"dim={d} epochs={epochs}", D.stratified_auc(D.pairs(col, D.VAL)), (d, epochs)))
                print(grid[-1][:3], f"({time.time() - t0:.0f}s)", flush=True)
        best = max(grid, key=lambda x: x[2])[3]
        saved["sgns_tuned"][name] = best
        saved["log"] = [x for x in saved["log"] if x[0] != name] + grid
        saved["result"][name] = D.measure(name, column_pass(D.N, *best, fail), fullcol)
        pickle.dump(saved, open(path, "wb"))
    print("done", f"({time.time() - t0:.0f}s)", saved["sgns_tuned"])
