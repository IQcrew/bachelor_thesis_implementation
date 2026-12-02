from typing import Protocol

from ..types import CatalogChange, FoundTest
from .base import Module

VERSION = 1


class CatalogUpdater(Module, Protocol):
    """Bring the catalog in line with the parsed tests.

    Its Tagger, CatalogStore and the sources are given to it when it is created.
    """

    def update(self, found: list[FoundTest], before: list[FoundTest]) -> CatalogChange:
        """Add and tag new tests, mark missing ones inactive, keep tagged_by: person."""
