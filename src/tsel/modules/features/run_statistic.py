"""DurationProvider "run_statistic": the median or mean of the recorded durations of each test."""
from statistics import fmean, median

from ...types import TestId, TestRun

STATISTICS = {"median": median, "mean": fmean}
SHORTEST_S = 1e-6       # efficiency divides by the duration


class RunStatistic:
    name, version = "run_statistic", "1"

    def __init__(self, statistic: str = "median", default_s: float = 0.0):
        if statistic not in STATISTICS:
            raise ValueError(f"duration statistic must be median or mean, not {statistic!r}")
        self.statistic, self.default_s = STATISTICS[statistic], default_s

    @classmethod
    def from_settings(cls, config):
        return cls(config.campaign.duration_stat, config.campaign.default_duration_s)

    def durations(self, tests: list[TestId], runs: list[TestRun]) -> dict[TestId, float]:
        """A test without one gets default_s, or if that is 0 the median of the known tests
        (1 s if no duration is known at all)."""
        found: dict[TestId, list[float]] = {}
        for run in runs:
            if run.duration_s is not None:
                found.setdefault(run.test, []).append(run.duration_s)
        known = {test: self.statistic(values) for test, values in found.items()}
        default = self.default_s or (median(known.values()) if known else 1.0)
        return {test: max(float(known.get(test, default)), SHORTEST_S) for test in tests}
