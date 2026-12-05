"""HistoryGate "min_runs": a test with fewer than min_runs history runs has no history. While the
workspace has fewer than min_failures failures, no test has.

bypass=False is for the little-history variants that send such tests through the model (see the
history feature provider); min_failures still holds then.
"""
from collections import Counter

from ...types import TestId, TestRun
from ..features.history import usable


class MinRuns:
    name, version = "min_runs", "1"

    def __init__(self, min_runs: int = 1, min_failures: int = 0, bypass: bool = True):
        self.min_runs, self.min_failures, self.bypass = min_runs, min_failures, bypass

    @classmethod
    def from_settings(cls, config, little: str = "bypass"):
        return cls(config.risk.min_runs, config.risk.min_failures, little == "bypass")

    def enough_failures(self, runs: list[TestRun]) -> bool:
        return sum(r.outcome == "failed" for r in usable(runs)) >= self.min_failures

    def split(self, tests: list[TestId], runs: list[TestRun]) -> tuple[list[TestId], list[TestId]]:
        """(with history, without), each in the given order. runs: only older ones."""
        history = usable(runs)
        if not self.enough_failures(runs):
            return [], list(tests)
        needed = self.min_runs if self.bypass else 0
        counts = Counter(r.test for r in history)
        return ([t for t in tests if counts[t] >= needed],
                [t for t in tests if counts[t] < needed])
