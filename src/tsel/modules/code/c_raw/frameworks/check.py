"""Check: START_TEST(name) { } END_TEST."""
from .base import Adapter, Case, Unit, defined


class Check(Adapter):
    name = "check"
    noise = frozenset({"END_TEST"})

    def definition(self, macro, args):
        return args[0] if macro == "START_TEST" and args else None

    def cases(self, unit: Unit) -> list[Case]:
        return defined(unit, ("START_TEST",))
