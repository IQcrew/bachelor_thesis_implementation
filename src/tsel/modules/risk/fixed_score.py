"""ColdStartScorer "fixed_score": a hand-set formula over the static and relevance inputs, 0-1.
It is not a probability.

The score is the mean of the static part (1 / shortest distance: 1 if the test uses a changed
entity or is itself changed, 0 if it reaches none) and the relevance score. A missing part is left
out; with neither the score is 0. The exact formula is open in the README.
"""
from ...types import FeatureTable, TestId

COLUMN = "fixed_score"


def as_column(scores: dict[TestId, float], tests: list[TestId]) -> FeatureTable:
    """The scores as an input group, so that the model gets the fixed score too."""
    return FeatureTable([COLUMN], list(tests), [[scores[test]] for test in tests])


class FixedScore:
    name, version = "fixed_score", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def risk(self, rows: FeatureTable) -> dict[TestId, float]:
        result = {}
        for test, values in zip(rows.tests, rows.values):
            row = dict(zip(rows.columns, values))
            parts = [p for p in (_static(row), row.get("relevance")) if p is not None]
            result[test] = sum(parts) / len(parts) if parts else 0.0
        return result


def _static(row: dict) -> float | None:
    if row.get("static_path") is None:
        return None
    distance = row.get("distance_min")
    if not row["static_path"] or distance is None:
        return 0.0
    return 1.0 / max(1.0, distance)
