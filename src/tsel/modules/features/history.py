"""FeatureProvider "history": the inputs of each test from its older runs, see README "History".

`little` picks the variant of README "Tests with little history" (fewer than min_runs runs):
bypass (such a test skips the model, so nothing is changed here), empty (its failure rates are
missing), median or mean (they are filled from the tests with enough history, and the column
history_runs tells a filled value from a real one). The HistoryGate takes the same setting.
"""
from datetime import timedelta
from statistics import fmean, median

from ...types import ChangeContext, FeatureTable, TestCase, TestId, TestRun

LITTLE = ("bypass", "empty", "median", "mean")


def usable(runs: list[TestRun]) -> list[TestRun]:
    """The runs that count as history: of commits on main and not chosen by the tool."""
    return [r for r in runs if not r.selected_by_tool and not r.provisional]


class History:
    name, version = "history", "1"

    def __init__(self, windows: list[int], days: list[int], min_runs: int = 1, little: str = "bypass"):
        if little not in LITTLE:
            raise ValueError(f"little history must be one of {LITTLE}, not {little!r}")
        self.windows, self.days = list(windows), list(days)
        self.min_runs, self.little = min_runs, little

    @classmethod
    def from_settings(cls, config, little: str = "bypass"):
        variant = config.active_history()
        return cls(variant.windows, variant.days, config.risk.min_runs, little)

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        runs = sorted((r for r in usable(ctx.runs)
                       if r.date < ctx.head.date and r.commit != ctx.head.sha), key=lambda r: r.date)
        by_test: dict[TestId, list[TestRun]] = {}
        for run in runs:
            by_test.setdefault(run.test, []).append(run)
        age = _ages(ctx, runs)

        columns = ([f"failure_rate_last_{n}" for n in self.windows]
                   + [f"runs_last_{d}_days" for d in self.days] + ["commits_since_failure"])
        values, counts = [], []
        for test in tests:
            own = by_test.get(test.id, [])
            rates = [_rate(own[-n:]) for n in self.windows]
            activity = [float(sum(r.date >= ctx.head.date - timedelta(days=d) for r in own))
                        for d in self.days]
            since = [age[r.commit] for r in own if r.outcome == "failed" and r.commit in age]
            values.append(rates + activity + [float(min(since)) if since else None])
            counts.append(len(own))
        self._little_history(values, counts)
        if self.little in ("median", "mean"):
            columns.append("history_runs")
            for row, count in zip(values, counts):
                row.append(float(count))
        return FeatureTable(columns, [test.id for test in tests], values)

    def _little_history(self, values: list[list], counts: list[int]) -> None:
        """Replace the failure rates (the first columns) of the tests with little history."""
        if self.little == "bypass":
            return
        statistic = {"median": median, "mean": fmean}.get(self.little)
        for column in range(len(self.windows)):
            known = [row[column] for row, count in zip(values, counts)
                     if count >= self.min_runs and row[column] is not None]
            fill = statistic(known) if statistic and known else None
            for row, count in zip(values, counts):
                if count < self.min_runs:
                    row[column] = fill


def _rate(runs: list[TestRun]) -> float | None:
    """(failures + 1) / (runs + 2); missing without runs."""
    if not runs:
        return None
    return (sum(r.outcome == "failed" for r in runs) + 1) / (len(runs) + 2)


def _ages(ctx: ChangeContext, runs: list[TestRun]) -> dict[str, int]:
    """Commit of a run -> commits of main from it to the change (the one before the change: 1).

    A commit that is not listed (a side branch) counts as the newest listed commit run before it.
    """
    position = {sha: i for i, sha in enumerate(ctx.commits)}
    head = position.get(ctx.head.sha, len(ctx.commits))
    ages, newest = {}, None
    for run in runs:                                    # oldest first
        here = position.get(run.commit)
        if here is not None:
            newest = here if newest is None else max(newest, here)
        else:
            here = newest
        if here is not None and here < head:
            ages[run.commit] = head - here
    return ages
