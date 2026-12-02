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
        """efficiency = risk / duration; items in decreasing efficiency."""
