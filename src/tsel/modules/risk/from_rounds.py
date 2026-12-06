"""TrainingSetBuilder "from_rounds": the inputs each round kept, labelled with what then happened.

One row per commit and test that ran on it; failed once = failed. Only runs of commits on main
count (provisional ones are left out), also runs the tool chose: their outcomes are real. The columns
are those of the newest round, so they follow the current settings.

All rows weigh 1, except the explored ones (Round.exploration, see pipelines/explore.py): a test the
campaign did not choose but the exploration drew weighs 1 / its pick probability, at most
`explore_max_weight`, so it stands for the unchosen tests that were not drawn. Those have no row.
A commit with a full run needs no weights.
"""
from ...types import FeatureTable, Round, TestRun, TrainingSet


class FromRounds:
    name, version = "from_rounds", "1"

    def __init__(self, max_weight: float = 20.0):
        self.max_weight = max_weight

    @classmethod
    def from_settings(cls, config):
        return cls(config.campaign.explore_max_weight)

    def build(self, rounds: list[Round], runs: list[TestRun]) -> TrainingSet:
        failed: dict[tuple, bool] = {}
        full = {run.commit for run in runs if run.full_run}
        for run in runs:
            if not run.provisional:
                key = (run.commit, run.test)
                failed[key] = failed.get(key, False) or run.outcome == "failed"
        kept = sorted((r for r in rounds if r.features is not None), key=lambda r: (r.date, r.commit))
        if not kept:
            return TrainingSet()
        columns = list(kept[-1].features.columns)
        rows, labels, weights = FeatureTable(columns), [], []
        for rnd in kept:
            explored = {} if rnd.exploration is None or rnd.commit in full else {
                item.test: min(1 / rnd.exploration.probability, self.max_weight) for item in rnd.exploration.items}
            for test, values in zip(rnd.features.tests, rnd.features.values):
                if (rnd.commit, test) in failed:
                    row = dict(zip(rnd.features.columns, values))
                    rows.tests.append(test)
                    rows.values.append([row.get(c) for c in columns])
                    labels.append(failed[rnd.commit, test])
                    weights.append(explored.get(test, 1.0))
        if not labels:
            return TrainingSet()
        return TrainingSet(rows, labels, weights)
