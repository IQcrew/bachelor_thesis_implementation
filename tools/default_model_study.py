"""Study of a default model shared by C projects: train on one or two projects, test on another.

    python tools/default_model_study.py --project cjson WS HISTORY --project rtdrive WS HISTORY \
        --out docs/evaluation/default_model [--test-share 0.2] [--save-default FILE]

Each project: inputs of every commit are built once (like `tsel evaluate`, default setup of the
workspace), split into older training commits and newest held-out commits (--test-share).
Metric on the held-out changes that have a failing test: failing (change, test) pairs found among
the top 5 % / 10 % of the tests of each change, and the average precision over all pairs.

Experiments (all on the same held-out parts):
  own        trained on the project's older commits
  combined   trained on the older commits of all projects
  other      trained on the older commits of the other projects only (the honest "new project" test)
  cold       the same models on held-out inputs with the history columns blank (a new workspace)
  masked     models trained with half of the rows having blank history columns (default candidate)
  columns    other, without the tag count columns / without all tag columns
  continue   `other` (masked) as base, then own training on the first f of the older commits
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

from tsel import registry
from tsel.assembly import build_experiment
from tsel.config import load_config
from tsel.pipelines import evaluate as ev, evaluate_folds as folds, evaluate_settings as sett
from tsel.types import FeatureTable, TrainingSet

HISTORY_PREFIXES = ("failure_rate_last_", "runs_last_", "commits_since_failure")
COUNTS = ("tag_change_count", "tag_test_count")
TAGS = COUNTS + ("relevance", "aspect_risk")
FRACTIONS = (0.05, 0.1, 0.2, 0.5, 1.0)


def failing_ids(sample):
    return {r.test for r in sample.outcomes if r.outcome == "failed"}


def is_history(column):
    return column.startswith(HISTORY_PREFIXES)


def blank(table: FeatureTable) -> FeatureTable:
    """The same rows with the history columns missing: what a workspace without history sees."""
    hide = {i for i, c in enumerate(table.columns) if is_history(c)}
    return FeatureTable(list(table.columns), list(table.tests),
                        [[None if i in hide else v for i, v in enumerate(row)] for row in table.values])


def stack(parts: list[TrainingSet], prefixes: list[str]) -> TrainingSet:
    columns = parts[0].rows.columns
    rows = FeatureTable(list(columns))
    labels, weights = [], []
    for part, prefix in zip(parts, prefixes):
        if [*part.rows.columns] != [*columns]:
            raise ValueError("projects have different columns")
        rows.tests += [f"{prefix}:{t}" for t in part.rows.tests]
        rows.values += part.rows.values
        labels += part.labels
        weights += part.weights
    return TrainingSet(rows, labels, weights)


def with_masked(data: TrainingSet) -> TrainingSet:
    """Every row twice: as it is and with the history columns blank (each copy weighs half)."""
    masked = blank(data.rows)
    rows = FeatureTable(list(data.rows.columns), data.rows.tests + [f"m:{t}" for t in data.rows.tests],
                        data.rows.values + masked.values)
    return TrainingSet(rows, data.labels + data.labels, [w / 2 for w in data.weights] * 2)


class Project:
    def __init__(self, name, ws, history, test_share, progress):
        self.name = name
        config = load_config(Path(ws))
        self.exp = build_experiment(config)
        hist = registry.build("history", config, path=Path(history))
        data = folds.Data(self.exp, hist, [], test_share, 1, progress)
        self.fold = data.folds[0]
        self.run = ev.Evaluation(self.exp, data, self.fold, ev.Shared(), 20, progress)
        self.setting = sett.Setting()
        self.transform = self.run._transform(self.setting)
        self.held = []
        for sample in self.fold.test:
            if sample.tests and failing_ids(sample):
                table = self.transform.transform(self.run._table(self.run.shared.test_tables, self.setting, sample))
                self.held.append((table, failing_ids(sample)))
        self.train = self.run._training_set(self.setting, self.fold.train)
        progress(f"{name}: {len(self.fold.train)} training commits, {sum(self.train.labels)} failing rows, "
                 f"{len(self.held)} held-out changes with a failure")

    def training(self, commits=None) -> TrainingSet:
        if commits is None:
            return self.train
        return self.run._training_set(self.setting, commits)


def metrics(risk_of, held):
    """risk_of(table) -> {test: risk}."""
    found5 = found10 = total = 0
    scores, labels = [], []
    for table, failed in held:
        risk = risk_of(table)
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
    return {"failures": total, "top5": round(found5 / total, 3), "top10": round(found10 / total, 3), "ap": round(ap, 3)}


def fixed_risk(table):
    i = table.columns.index("fixed_score")
    return {t: (row[i] or 0.0) for t, row in zip(table.tests, table.values)}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--project", nargs=3, action="append", metavar=("NAME", "WS", "HISTORY"), required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--test-share", type=float, default=0.2)
    p.add_argument("--save-default", type=Path, help="write the masked model trained on all projects here")
    args = p.parse_args()
    progress = lambda text: print(text, file=sys.stderr, flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    projects = [Project(n, w, h, args.test_share, progress) for n, w, h in args.project]
    module = lambda cols=None: projects[0].exp.risk("xgboost", cols, "none")
    results = []

    def record(experiment, trained_on, project, variant, row):
        results.append({"experiment": experiment, "trained_on": trained_on, "test": project.name,
                        "variant": variant, **row})
        progress(json.dumps(results[-1]))
        (args.out / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

    def fit(sets, masked=False, drop=(), base=None):
        data = stack(sets, [str(i) for i in range(len(sets))]) if len(sets) > 1 else sets[0]
        if masked:
            data = with_masked(data)
        cols = [c for c in data.rows.columns if c not in drop]
        mod = module(cols)
        return mod, mod.train(data.rows, data.labels, data.weights, base)

    def score(model, project, cold=False):
        mod, blob = model
        return metrics(lambda t: mod.predict(blob, blank(t) if cold else t), project.held)

    for target in projects:
        others = [q for q in projects if q is not target]
        for cold in (False, True):
            situation = "cold" if cold else "with history"
            record("baseline", "-", target, f"fixed score, {situation}",
                   metrics(fixed_risk, target.held))
            own = fit([target.train])
            record("own", target.name, target, f"unmasked, {situation}", score(own, target, cold))
            own_m = fit([target.train], masked=True)
            record("own", target.name, target, f"masked, {situation}", score(own_m, target, cold))
            if others:
                names = "+".join(q.name for q in others)
                other = fit([q.train for q in others])
                record("other", names, target, f"unmasked, {situation}", score(other, target, cold))
                other_m = fit([q.train for q in others], masked=True)
                record("other", names, target, f"masked, {situation}", score(other_m, target, cold))
                for label, drop in (("no tag counts", COUNTS), ("no tag columns", TAGS)):
                    model = fit([q.train for q in others], masked=True, drop=drop)
                    record("columns", names, target, f"masked, {label}, {situation}", score(model, target, cold))
            if len(projects) > 1:
                every = "+".join(q.name for q in projects)
                comb = fit([q.train for q in projects], masked=True)
                record("combined", every, target, f"masked, {situation}", score(comb, target, cold))
                comb_u = fit([q.train for q in projects])
                record("combined", every, target, f"unmasked, {situation}", score(comb_u, target, cold))

    # continue: the default of the other projects, then own training on a growing part of the history
    if len(projects) > 1:
        for target in projects:
            others = [q for q in projects if q is not target]
            base = fit([q.train for q in others], masked=True)
            train = target.fold.train
            for f in FRACTIONS:
                subset = train[:max(2, round(len(train) * f))]
                data = target.training(subset)
                failing = int(sum(data.labels))
                row = {"fraction": f, "commits": len(subset), "failing_rows": failing}
                if failing == 0 or failing == len(data.labels):
                    for variant in ("own only", "default + own"):
                        record("continue", target.name, target, variant, {**row, "failures": None})
                    record("continue", target.name, target, "default only", {**row, **score(base, target)})
                    continue
                mod = module()
                scratch = (mod, mod.train(data.rows, data.labels, data.weights))
                stacked = (mod, mod.train(data.rows, data.labels, data.weights, base[1]))
                record("continue", target.name, target, "own only", {**row, **score(scratch, target)})
                record("continue", target.name, target, "default + own", {**row, **score(stacked, target)})
                record("continue", target.name, target, "default only", {**row, **score(base, target)})

    if args.save_default:
        mod, blob = fit([q.train for q in projects], masked=True)
        args.save_default.write_bytes(blob)
        progress(f"default model written: {args.save_default} ({len(blob)} bytes)")


if __name__ == "__main__":
    main()
