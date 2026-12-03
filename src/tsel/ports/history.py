from collections.abc import Iterable
from typing import Protocol

from ..types import CommitRecord, SimulatedChange
from .base import Module
from .errors import ModuleError

VERSION = 1


class HistoryError(ModuleError):
    """The history cannot be read."""


class HistorySource(Module, Protocol):
    """Read old results."""

    def commits(self) -> Iterable[CommitRecord]:
        """Each commit once, with its runs, in the order of the source."""


class SimulatedSource(Module, Protocol):
    """Read simulated failing changes."""

    def changes(self) -> list[SimulatedChange]: ...
