"""A macro that runs a test function, e.g. Unity's RUN_TEST(name). The macros come from the settings."""
from .base import Adapter, Case, Unit, calls, function_name


class RunMacro(Adapter):
    name = "run_macro"

    def __init__(self, macros):
        self.macros = frozenset(macros)

    def cases(self, unit: Unit) -> list[Case]:
        found = (function_name(args[0]) for _, args in calls(unit.tokens, self.macros.__contains__))
        return [Case(name, name) for name in found if name]
