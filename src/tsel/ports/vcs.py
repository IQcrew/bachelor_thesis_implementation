from typing import Protocol

from ..types import CommitInfo, Diff, SourceTree
from .base import Module
from .errors import ModuleError

VERSION = 1


class VcsError(ModuleError):
    """The repository or a revision cannot be read."""


class VersionControl(Module, Protocol):
    """Read commits, diffs and files from the repository."""

    def commits(self, base: str, head: str) -> list[CommitInfo]:
        """Reachable from head and not from base, parents first; base "" = all."""

    def main_commits(self, until: str) -> list[CommitInfo]:
        """The first parents of until, oldest first."""

    def is_on_main(self, commit: str) -> bool:
        """Reachable from the main branch."""

    def commit(self, sha: str) -> CommitInfo: ...

    def diff(self, base: str, head: str) -> Diff:
        """Changes from base to head; base "" is the empty tree."""

    def files_at(self, commit: str) -> SourceTree:
        """The source and test files of the project (patterns of the settings) that are text."""
