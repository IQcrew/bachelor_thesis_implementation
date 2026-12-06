"""Learning curve of the risk model: train on a growing part of the older commits, measure on the
same newest commits every time.

    python tools/learning_curve.py --ws <ws> --history <history.json> --out <file.json> [--test-share 0.2]

Inputs of every commit are built once (like `tsel evaluate`, default setup of the workspace). Training
sets: the first f of the training commits (a project that starts), the last f (the ones next to the
held-out part), and 3 random draws of f. Metric on the held-out changes that have a failing test:
failing (change, test) pairs found among the top 5 % / 10 % of the tests of each change, and the
average precision over all pairs. Training failing rows and failing commits are recorded too.
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np

from tsel import registry
from tsel.assembly import build_experiment
from tsel.config import load_config
from tsel.pipelines import evaluate as ev, evaluate_folds as folds, evaluate_settings as sett
from tsel.types import FeatureTable

FRACTIONS = (0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0)


def failing_ids(sample):
    return {r.test for r in sample.outcomes if r.outcome == "failed"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ws", type=Path, required=True)
    p.add_argument("--history", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--test-share", type=float, default=0.2)
    args = p.parse_args()
    progress = lambda text: print(text, file=sys.stderr, flush=True)
    config = load_config(args.ws)
    exp = build_experiment(config)
    history = registry.build("history", config, path=args.history)
    data = folds.Data(exp, history, [], args.test_share, 1, progress)
    fold = data.folds[0]
    run = ev.Evaluation(exp, data, fold, ev.Shared(), 20, progress)
    setting = sett.Setting()
    transform = run._transform(setting)

    # held-out tables, transformed once
    held = []
    for sample in fold.test:
        if not sample.tests or not failing_ids(sample):
            continue
        table = transform.transform(run._table(run.shared.test_tables, setting, sample))
        held.append((table, failing_ids(sample)))
    progress(f"{len(fold.train)} training commits, {len(held)} held-out changes with a failure")

    def measure(model):
        module, blob = model
        found5 = found10 = total = 0
        scores, labels = [], []
        for table, failed in held:
            risk = module.predict(blob, table)
            tests = list(table.tests)
            order = sorted(range(len(tests)), key=lambda i: (-risk[tests[i]], i))
            ranked = [tests[i] in failed for i in order]
            n = len(tests)
            found5 += sum(ranked[:max(1, round(n * 0.05))])
            found10 += sum(ranked[:max(1, round(n * 0.10))])
            total += sum(ranked)
            scores += [risk[t] for t in tests]
            labels += [t in failed for t in tests]
        y, s = np.array(labels), np.array(scores)
        o = np.argsort(-s, kind="stable")
        hits = np.cumsum(y[o])
        ap = float((hits / np.arange(1, len(y) + 1))[y[o]].mean()) if y.any() else 0.0
        return total, found5 / total, found10 / total, ap

    train = fold.train
    results = []
    rng = random.Random(0)
    for f in FRACTIONS:
        k = max(2, round(len(train) * f))
        plans = [("first", train[:k]), ("last", train[-k:])]
        plans += [(f"random{d}", sorted(rng.sample(train, k), key=lambda s: s.context.head.date)) for d in range(3)]
        for kind, subset in plans:
            data_set = run._training_set(setting, subset)
            failing = int(sum(data_set.labels))
            row = {"fraction": f, "kind": kind, "commits": len(subset), "rows": len(data_set.labels),
                   "failing_rows": failing,
                   "failing_commits": sum(bool(failing_ids(s)) for s in subset),
                   "columns": len(data_set.rows.columns) if data_set.labels else 0}
            if failing == 0 or failing == len(data_set.labels):
                row.update(total=0, recall5=None, recall10=None, ap=None)
            else:
                module = exp.risk("xgboost", None, "none")
                model = (module, module.train(data_set.rows, data_set.labels, data_set.weights))
                total, r5, r10, ap = measure(model)
                row.update(total=total, recall5=r5, recall10=r10, ap=ap)
            results.append(row)
            progress(json.dumps(row))
            args.out.write_text(json.dumps(results, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
