"""Criterion: Test(suite, name) { }, ParameterizedTest(parameter, suite, name), Theory(...)."""
from .base import Adapter, Case, Unit, defined

_SUITE_AT = {"Test": 0, "ParameterizedTest": 1, "Theory": 1}    # argument of the suite; the name follows


class Criterion(Adapter):
    name = "criterion"

    def definition(self, macro, args):
        at = _SUITE_AT.get(macro)
        if at is None or len(args) < at + 2 or not (args[at].isidentifier() and args[at + 1].isidentifier()):
            return None
        return f"{args[at]}.{args[at + 1]}"

    def cases(self, unit: Unit) -> list[Case]:
        return defined(unit, _SUITE_AT)
