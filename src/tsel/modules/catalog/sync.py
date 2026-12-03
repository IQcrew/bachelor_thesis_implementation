"""CatalogUpdater "sync": the catalog follows the tests found in the code.

New tests are added and tagged; tests whose content changed since `before` are tagged again; tests
no longer found become inactive. Tags set by a person are never touched. Without a tagger a new
test has no tags.
"""
import dataclasses

from ...ports.llm import Tagger
from ...ports.store import CatalogStore
from ...types import CatalogChange, FoundTest, TestCase


class Sync:
    name, version = "sync", "1"

    def __init__(self, store: CatalogStore, tagger: Tagger | None, sources: dict[str, str]):
        """sources: path -> content of the files the found tests are in."""
        self.store, self.tagger, self.sources = store, tagger, sources

    @classmethod
    def from_settings(cls, config, store, tagger, sources):
        return cls(store, tagger, sources)

    def update(self, found: list[FoundTest], before: list[FoundTest]) -> CatalogChange:
        entries = {test.id: test for test in self.store.tests()}
        old = {test.id: test.content_hash for test in before}
        tagset = self.store.tagset()
        changed = []
        for test in found:
            entry = entries.get(test.id)
            edited = test.id in old and old[test.id] != test.content_hash
            new = entry or TestCase(test.id, test.name, test.file)
            if self.tagger and tagset.tags and new.tagged_by == "llm" and (entry is None or edited):
                tags = self.tagger.tag_test(new, self.sources.get(test.file, ""), tagset)
                new = dataclasses.replace(new, tags=tags.tags, slight=tags.slight,
                                          suggested_tags=tags.suggested)
            new = dataclasses.replace(new, active=True)
            if new != entry:
                changed.append(new)
        present = {test.id for test in found}
        inactive = sorted(i for i, entry in entries.items() if entry.active and i not in present)
        if changed:
            self.store.put_tests(changed)
        if inactive:
            self.store.mark_inactive(inactive)
        return CatalogChange(changed, inactive)
