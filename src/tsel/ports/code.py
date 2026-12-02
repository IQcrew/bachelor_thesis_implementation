from typing import Protocol

from ..types import CodeIndex, Diff, Entity, FileFacts
from .base import Module

VERSION = 2


class SourceParser(Module, Protocol):
    """Turn one file into facts. Pure; a bad file gives partial facts and a warning, not an error."""

    def parse_file(self, path: str, content: str) -> FileFacts: ...


class CodeIndexer(Module, Protocol):
    """Link the facts into a dependency graph."""

    def build_index(self, facts: list[FileFacts]) -> CodeIndex: ...


class ChangeLocator(Module, Protocol):
    """Find the changed entities: added, removed (as they were) and modified."""

    def changed_entities(self, old: list[FileFacts], new: list[FileFacts], diff: Diff) -> list[Entity]:
        """The diff says which files to compare. Sorted by key; empty if no code changed."""
