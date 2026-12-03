"""TrainingSetBuilder "from_rounds": the inputs each round kept, labelled with what then happened.

One row per commit and test that ran on it; failed once = failed. Only runs of commits on main
count (provisional ones are left out), also runs the tool chose: their outcomes are real. All rows
weigh the same. The columns are those of the newest round, so they follow the current settings.
"""
from ...types import FeatureTable, Round, TestRun, TrainingSet


class FromRounds:
    name, version = "from_rounds", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def build(self, rounds: list[Round], runs: list[TestRun]) -> TrainingSet:
        failed: dict[tuple, bool] = {}
        for run in runs:
            if not run.provisional:
                key = (run.commit, run.test)
                failed[key] = failed.get(key, False) or run.outcome == "failed"
        kept = sorted((r for r in rounds if r.features is not None), key=lambda r: (r.date, r.commit))
        if not kept:
            return TrainingSet()
        columns = list(kept[-1].features.columns)
        rows, labels = FeatureTable(columns), []
        for rnd in kept:
            for test, values in zip(rnd.features.tests, rnd.features.values):
                if (rnd.commit, test) in failed:
                    row = dict(zip(rnd.features.columns, values))
                    rows.tests.append(test)
                    rows.values.append([row.get(c) for c in columns])
                    labels.append(failed[rnd.commit, test])
        if not labels:
            return TrainingSet()
        return TrainingSet(rows, labels, [1.0] * len(labels))
