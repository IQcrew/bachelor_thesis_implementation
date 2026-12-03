"""Simulated failing changes as extra training rows. Their runs are never recorded, so they are
no history and nothing is evaluated on them.

A change is used only if the commit it was made from has recorded runs on main, so that training
never sees a change made from a commit the model may be asked about later. Its inputs are built
like those of a real change, as if it were made when that commit was: from the runs before it.
"""
import dataclasses
import json
import random
from dataclasses import dataclass

from ..ports.snapshot import SnapshotRun
from ..serialize import from_dict, to_dict
from ..types import FeatureTable, Round, SimulatedChange, TrainingSet
from .common import analyse, build_inputs, training_rounds
from .tools import Simulated, Tools


class _Silent(SnapshotRun):
    def step(self, name, value):
        return value

    def __exit__(self, kind, error, trace):
        pass


def pick_simulated(pool: list[SimulatedChange], train_commits: set, n_real: int, share: float,
                   seed: int = 1) -> list[SimulatedChange]:
    """So many changes made from training commits that they are `share` of real + simulated, as
    far as there are (the rule of examples/tools/simulate/sample.py)."""
    if not 0 <= share < 1:
        raise ValueError(f"the simulated share must be at least 0 and below 1, not {share}")
    eligible = [c for c in pool if c.source_commit in train_commits]
    wanted = min(round(share * n_real / (1 - share)), len(eligible))
    chosen = set(random.Random(seed).sample(range(len(eligible)), wanted))
    return [c for i, c in enumerate(eligible) if i in chosen]


def merge(data: TrainingSet, more: TrainingSet, weight: float) -> TrainingSet:
    """The rows of `more` added to `data`, their weights scaled."""
    if not data.labels:
        return TrainingSet(more.rows, more.labels, [w * weight for w in more.weights])
    if not more.labels:
        return data
    place = {column: i for i, column in enumerate(more.rows.columns)}
    rows = FeatureTable(data.rows.columns, data.rows.tests + more.rows.tests, data.rows.values + [
        [values[place[c]] if c in place else None for c in data.rows.columns] for values in more.rows.values])
    return TrainingSet(rows, data.labels + more.labels,
                       data.weights + [w * weight for w in more.weights])


def add_simulated(tools: Tools, data: TrainingSet) -> TrainingSet:
    """data, the training set of the stored runs, with the rows of simulated changes."""
    simulated: Simulated = tools.simulated
    real = {run.commit for run in tools.store.runs(provisional=False)}
    rounds, runs = [], []
    for change in pick_simulated(simulated.changes, real, len(real), simulated.share):
        date = tools.vcs.commit(change.source_commit).date
        rounds.append(_round(tools, change, date))
        runs += [dataclasses.replace(run, date=date, provisional=False) for run in change.runs]
    return merge(data, tools.training_set.build(training_rounds(tools.input_transform, rounds), runs),
                 simulated.weight)


def _round(tools: Tools, change: SimulatedChange, date) -> Round:
    """The inputs of a simulated change, kept in the cache: they are costly and do not change
    unless the older runs, the modules or the history variant do."""
    older = len(tools.store.runs(before=date))
    modules = ",".join(f"{k}={v}" for k, v in sorted(tools.module_versions().items()))
    key = f"simulated:{change.sha}:{tools.history_variant}:{older}:{modules}"
    kept = tools.store.get(key)
    if kept is not None:
        table = from_dict(FeatureTable, json.loads(kept))
    else:
        analysis = analyse(tools, change.parent, change.sha, _Silent())
        analysis.head = dataclasses.replace(analysis.head, date=date)
        table = build_inputs(tools, analysis, _Silent()).table
        tools.store.put(key, json.dumps(to_dict(table)).encode("utf-8"))
    return Round(change.sha, date, features=table)
