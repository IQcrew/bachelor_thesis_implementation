"""RiskMerger "union": one list from the two, which share no test."""
from ...types import TestId


class Union:
    name, version = "union", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def merge(self, with_history: dict[TestId, float],
              without: dict[TestId, float]) -> dict[TestId, float]:
        both = sorted(with_history.keys() & without.keys())
        if both:
            raise ValueError(f"tests in both risk lists: {both}")
        return {**with_history, **without}
