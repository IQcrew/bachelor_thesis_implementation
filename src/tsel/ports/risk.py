from typing import Protocol

from ..types import FeatureTable, Round, TestId, TestRun, TrainingSet
from .base import Module

VERSION = 1


class HistoryGate(Module, Protocol):
    """Split tests by history."""

    def split(self, tests: list[TestId], runs: list[TestRun]) -> tuple[list[TestId], list[TestId]]:
        """(with history, without)."""

    def enough_failures(self, runs: list[TestRun]) -> bool:
        """Whether the history holds enough failures to leave the default model behind."""


class RiskModel(Module, Protocol):
    """Learn the risk score and predict it. Stateless; only the model itself reads the bytes."""

    feature_names: list[str]

    def train(self, rows: FeatureTable, labels: list[bool], weights: list[float],
              base: bytes | None = None) -> bytes: ...

    def predict(self, model: bytes, rows: FeatureTable) -> dict[TestId, float]: ...


class ColdStartScorer(Module, Protocol):
    """Risk score of tests without history."""

    def risk(self, rows: FeatureTable) -> dict[TestId, float]:
        """0-1, no training."""


class RiskMerger(Module, Protocol):
    """Merge the two risk lists into one."""

    def merge(self, with_history: dict[TestId, float],
              without: dict[TestId, float]) -> dict[TestId, float]: ...


class TrainingSetBuilder(Module, Protocol):
    """Make the training rows."""

    def build(self, rounds: list[Round], runs: list[TestRun]) -> TrainingSet: ...
