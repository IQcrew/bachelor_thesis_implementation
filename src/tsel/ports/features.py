from typing import Protocol

from ..types import ChangeContext, FeatureTable, TestCase, TestId, TestRun
from .base import Module

VERSION = 1


class FeatureProvider(Module, Protocol):
    """Compute one input group."""

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        """One row per test, in the given order."""


class InputBuilder(Module, Protocol):
    """Join the groups into one row per test."""

    def join(self, groups: list[FeatureTable]) -> FeatureTable: ...


class InputTransform(Module, Protocol):
    """Rescale the inputs of one change for the model."""

    def transform(self, table: FeatureTable) -> FeatureTable:
        """The rows of all tests of one change. Same columns and tests; the input stays."""


class DurationProvider(Module, Protocol):
    """Give the duration of each test."""

    def durations(self, tests: list[TestId], runs: list[TestRun]) -> dict[TestId, float]: ...
