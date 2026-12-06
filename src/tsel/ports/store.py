"""Six narrow interfaces, one kind of data each. One adapter may implement all of them."""
from datetime import datetime
from typing import Protocol

from ..types import ModelMeta, Round, State, TagSet, TestCase, TestId, TestRun
from .base import Module
from .errors import ModuleError

VERSION = 1


class StoreError(ModuleError):
    """Stored data cannot be read or written, or is not valid."""


class CatalogStore(Module, Protocol):
    """Keep the test catalog and the tag set."""

    def tests(self, active_only: bool = False) -> list[TestCase]:
        """Sorted by id."""

    def get_test(self, test: TestId) -> TestCase | None: ...

    def put_tests(self, tests: list[TestCase]) -> None:
        """Add or replace entries by id; other entries stay."""

    def mark_inactive(self, tests: list[TestId]) -> None:
        """StoreError, and no change, if one is not in the catalog."""

    def tagset(self) -> TagSet: ...

    def put_tagset(self, tagset: TagSet) -> None: ...


class RunStore(Module, Protocol):
    """Keep the test runs."""

    def add_runs(self, runs: list[TestRun]) -> None:
        """Appends; the same run added twice is stored twice."""

    def runs(self, before: datetime | None = None, after: datetime | None = None,
             test: TestId | None = None, commit: str | None = None,
             provisional: bool | None = False,
             selected_by_tool: bool | None = None) -> list[TestRun]:
        """Ordered by date. before and after are strict. Filters: None = both."""


class RoundStore(Module, Protocol):
    """Keep what the tool did for each change."""

    def put_round(self, rnd: Round) -> None:
        """Replaces an earlier round of the same commit."""

    def get_round(self, commit: str) -> Round | None: ...

    def rounds(self) -> list[Round]:
        """Ordered by date."""


class ModelStore(Module, Protocol):
    """Keep model versions; none is ever overwritten."""

    def put_model(self, blob: bytes, meta: ModelMeta) -> str:
        """Save as a new version and return it."""

    def get_model(self, version: str) -> bytes | None: ...

    def meta(self, version: str) -> ModelMeta | None: ...

    def versions(self) -> list[str]:
        """Oldest first."""

    def latest(self) -> str | None:
        """The newest; the one in use is in StateStore."""


class CacheStore(Module, Protocol):
    """Keep immutable cache entries."""

    def get(self, key: str) -> bytes | None: ...

    def put(self, key: str, value: bytes) -> None:
        """A second put of a key changes nothing."""


class StateStore(Module, Protocol):
    """Keep the last analysed main commit and the model in use."""

    def state(self) -> State: ...

    def set_state(self, state: State) -> None: ...


class Store(CatalogStore, RunStore, RoundStore, ModelStore, CacheStore, StateStore, Protocol):
    """All six, as one adapter implements them (what a pipeline works with)."""
