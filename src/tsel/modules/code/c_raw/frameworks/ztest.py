"""Zephyr's ztest: ZTEST(suite, name) { } and its variants. A test also uses the functions that
ZTEST_SUITE(suite, predicate, setup, before, after, teardown) of the same file names."""
from .base import Adapter, Case, Unit, calls, function_name

_DEFINES = ("ZTEST", "ZTEST_USER", "ZTEST_F", "ZTEST_USER_F", "ZTEST_P", "ZTEST_USER_P")


class Ztest(Adapter):
    name = "ztest"

    def definition(self, macro, args):
        return f"{args[0]}.{args[1]}" if macro in _DEFINES and len(args) == 2 else None

    def cases(self, unit: Unit) -> list[Case]:
        suites = {}
        for _, args in calls(unit.tokens, "ZTEST_SUITE".__eq__):
            suites[function_name(args[0])] = tuple(
                n for n in map(function_name, args[1:]) if n and n != "NULL")
        return [Case(d.name, d.name, suites.get(d.name.split(".")[0], ()))
                for d in unit.decls if d.macro in _DEFINES]
