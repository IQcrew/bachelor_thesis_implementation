from abc import ABC, abstractmethod
from typing import Protocol, TypeVar

from .base import Module
from .errors import ModuleError

VERSION = 1
Value = TypeVar("Value")


class SnapshotError(ModuleError):
    """A snapshot cannot be written."""


class SnapshotRun(ABC):
    """The snapshots of one run of a pipeline, given by RunSnapshots.start(); not a module of its
    own. Used with "with": leaving it ends the run, also when a step failed."""

    @abstractmethod
    def step(self, name: str, value: Value) -> Value:
        """Keep what a step produced (plain data) and return it unchanged."""

    def __enter__(self) -> "SnapshotRun":
        return self

    @abstractmethod
    def __exit__(self, kind, error, trace) -> None: ...


class NoSnapshots(SnapshotRun):
    """Keeps nothing: the run of a pipeline that has no snapshots."""

    def step(self, name: str, value: Value) -> Value:
        return value

    def __exit__(self, kind, error, trace) -> None:
        pass


class RunSnapshots(Module, Protocol):
    """Keep what each step of the latest runs produced, for a person to read. The tool never reads
    it back."""

    def start(self, command: str, info: dict | None = None) -> SnapshotRun:
        """info: what the run was asked to do. Older runs beyond the number to keep are deleted."""
