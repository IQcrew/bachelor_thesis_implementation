"""ChangeLocator: compare the entity hashes of the old and the new facts. Lines do not matter."""
from ...types import Diff, Entity, FileFacts


class ByHash:
    name = "by_hash"
    version = "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def changed_entities(self, old: list[FileFacts], new: list[FileFacts], diff: Diff) -> list[Entity]:
        """Added and modified entities as they are now, removed ones as they were; by key."""
        paths = {p for f in diff.files for p in (f.path, f.old_path) if p}
        before, after = _by_key(old, paths), _by_key(new, paths)
        changes = []
        for key in sorted(before.keys() | after.keys()):
            was, now = before.get(key), after.get(key)
            if was is None or now is None or was[1] != now[1]:
                changes.append((now or was)[0])
        return changes


def _by_key(facts: list[FileFacts], paths: set[str]) -> dict[str, tuple[Entity, set[str]]]:
    found: dict[str, tuple[Entity, set[str]]] = {}
    for file in facts:
        if file.path in paths:
            for entity in file.entities:
                found.setdefault(entity.key, (entity, set()))[1].add(entity.hash)
    return found
