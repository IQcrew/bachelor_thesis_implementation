from pathlib import Path
from typing import Protocol

from ..types import Campaign, ChangeContext, MethodResult, Metrics, TestCase, TestId, TestRun
from .base import Module

VERSION = 2


class Evaluator(Module, Protocol):
    """Measure a campaign."""

    def evaluate(self, campaign: Campaign, outcomes: list[TestRun]) -> Metrics: ...


class Baseline(Module, Protocol):
    """Choose tests in a simple way."""

    def choose(self, ctx: ChangeContext, tests: list[TestCase], durations: dict[TestId, float],
               budget_s: float) -> Campaign: ...


class Report(Module, Protocol):
    """Present results."""

    def write(self, results: list[MethodResult], folder: Path) -> None: ...
