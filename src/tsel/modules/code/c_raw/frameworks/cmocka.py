"""CMocka: cmocka_unit_test(f) and its variants with setup, teardown and state."""
from .base import Adapter, Case, Unit, calls, function_name


class Cmocka(Adapter):
    name = "cmocka"

    def cases(self, unit: Unit) -> list[Case]:
        found = []
        for macro, args in calls(unit.tokens, lambda n: n.startswith("cmocka_unit_test")):
            name = function_name(args[0])
            if name:
                extra = args[1:3] if "setup" in macro or "teardown" in macro else []
                also = tuple(n for n in map(function_name, extra) if n and n != "NULL")
                found.append(Case(name, name, also))
        return found
