"""Unity beyond RUN_TEST: parametrised functions marked TEST_CASE(values), the fixture form
TEST(group, name) { }, and TEST_CASE("title", "[tags]") { } as ESP-IDF writes it."""
from .base import Adapter, Case, Unit

_FIXTURE = ("TEST", "IGNORE_TEST")


class Unity(Adapter):
    name = "unity"

    def definition(self, macro, args):
        if macro in _FIXTURE and len(args) == 2:
            return f"{args[0]}.{args[1]}"
        if macro == "TEST_CASE" and args and args[0].startswith('"'):
            return args[0].strip('"')
        return None

    def cases(self, unit: Unit) -> list[Case]:
        return [Case(d.name, d.name) for d in unit.decls
                if d.what == "function" and (d.macro in (*_FIXTURE, "TEST_CASE")
                                             or any(t.text == "TEST_CASE" for t in d.head))]
