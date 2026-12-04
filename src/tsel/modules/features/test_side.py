"""FeatureProvider "test_side": what is known about each test by itself.

Its level from the folder (unit 0, driver 1, integration 2, system 3; missing elsewhere), and from
its older runs (the same ones as for "history") the median duration, the number of runs and of
failures, and whether the last one failed.
"""
from statistics import median

from ...types import ChangeContext, FeatureTable, TestCase
from .history import usable

LEVELS = {"unit": 0.0, "driver": 1.0, "integration": 2.0, "system": 3.0}


class TestSide:
    name, version = "test_side", "1"
    uses_runs = True            # to be computed again where the runs differ

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        runs = sorted((r for r in usable(ctx.runs)
                       if r.date < ctx.head.date and r.commit != ctx.head.sha), key=lambda r: r.date)
        by_test = {}
        for run in runs:
            by_test.setdefault(run.test, []).append(run)
        values = []
        for test in tests:
            own = by_test.get(test.id, [])
            level = next((LEVELS[part] for part in test.file.split("/")[:-1] if part in LEVELS), None)
            durations = [r.duration_s for r in own if r.duration_s is not None]
            values.append([
                level, float(median(durations)) if durations else None, float(len(own)),
                float(sum(r.outcome == "failed" for r in own)),
                float(own[-1].outcome == "failed") if own else None])
        columns = ["test_level", "test_duration_s", "test_runs", "test_failures", "test_failed_last"]
        return FeatureTable(columns, [test.id for test in tests], values)
