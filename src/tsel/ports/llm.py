from typing import Protocol

from ..types import ChangeLabels, ChangeTags, Diff, SourceFile, TagSet, TestCase, TestTags
from .base import Module
from .errors import ModuleError

VERSION = 1


class LlmError(ModuleError):
    """The model cannot be reached, or gave no usable answer."""


class LlmClient(Module, Protocol):
    """Answer a prompt."""

    def complete(self, prompt: str) -> str: ...


class Tagger(Module, Protocol):
    """Assign tags from the fixed set."""

    def tag_change(self, diff: Diff, tagset: TagSet, impact: list[str] | None = None) -> ChangeTags:
        """With the "no functional change" flag. impact: one line per changed function, saying what
        uses it (from the call graph); the tagger may name the features of those users as slight."""

    def classify_change(self, diff: Diff) -> ChangeLabels:
        """Its kind, from the closed list; asked only if the change_labels inputs are on."""

    def tag_test(self, test: TestCase, source: str, tagset: TagSet) -> TestTags:
        """Tags of the set, and suggestions for tags it lacks."""


class TagSetDrafter(Module, Protocol):
    """Propose a tag set."""

    def draft_tagset(self, sources: list[SourceFile]) -> TagSet: ...


class RelevanceRater(Module, Protocol):
    """Rate a test for a change, 0-1 (later)."""

    def rate(self, diff: Diff, test: TestCase, source: str) -> float: ...
