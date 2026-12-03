"""ChangeGate "entities_and_flag": no functional change if no code entity changed and the language
model, when it is on, says so too."""
from ...types import ChangeTags, Entity


class EntitiesAndFlag:
    name, version = "entities_and_flag", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def no_functional_change(self, changed: list[Entity], change_tags: ChangeTags | None) -> bool:
        return not changed and (change_tags is None or change_tags.no_functional_change)
