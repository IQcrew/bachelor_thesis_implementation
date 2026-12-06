from typing import Protocol

from ..types import Campaign, CampaignSettings, ChangeTags, Entity, TestId
from .base import Module

VERSION = 1


class ChangeGate(Module, Protocol):
    """Decide "no functional change"."""

    def no_functional_change(self, changed: list[Entity], change_tags: ChangeTags | None) -> bool:
        """change_tags None = language model off."""


class CampaignBuilder(Module, Protocol):
    """Choose the tests in order."""

    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign:
        """efficiency = risk / duration (an implementation may add an overhead to the duration, here
        and only here); items in decreasing efficiency."""

    def average_threshold(self, changes: list[tuple[dict[TestId, float], dict[TestId, float]]],
                          target: float, settings: CampaignSettings) -> float:
        """The min_score at which these earlier changes (risks, durations) use `target` of their
        suite time on average (average mode)."""

    def with_settings(self, **changes) -> "CampaignBuilder":
        """The same builder with some of its settings changed (average mode, comparisons)."""
