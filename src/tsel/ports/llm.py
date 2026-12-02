from typing import Protocol

from ..types import ChangeTags, Diff, SourceFile, TagSet, TestCase
from .base import Module

VERSION = 1


class LlmClient(Module, Protocol):
    """Answer a prompt."""

    def complete(self, prompt: str) -> str: ...


class Tagger(Module, Protocol):
    """Assign tags from the fixed set."""

    def tag_change(self, diff: Diff, tagset: TagSet) -> ChangeTags:
        """With the "no functional change" flag."""

    def tag_test(self, test: TestCase, source: str, tagset: TagSet) -> list[str]: ...


class TagSetDrafter(Module, Protocol):
    """Propose a tag set."""

    def draft_tagset(self, sources: list[SourceFile]) -> TagSet: ...


class RelevanceRater(Module, Protocol):
    """Rate a test for a change, 0-1 (later)."""

    def rate(self, diff: Diff, test: TestCase, source: str) -> float: ...
