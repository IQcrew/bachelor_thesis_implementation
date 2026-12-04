"""CUnit: CU_ADD_TEST(suite, f), CU_add_test(suite, "title", f) and CU_TestInfo tables {"title", f}."""
from .base import Adapter, Case, Unit, calls, function_name

_CALLS = {"CU_ADD_TEST": 1, "CU_add_test": 2}      # which argument is the function


class Cunit(Adapter):
    name = "cunit"

    def cases(self, unit: Unit) -> list[Case]:
        found = []
        for decl in unit.decls:
            if decl.what == "variable" and any(t.text == "CU_TestInfo" for t in decl.head):
                code = [t for t in decl.code if t.text != "&" and t.kind != "cond"]
                found += [code[i + 2].text for i in range(len(code) - 2)
                          if code[i].kind == "string" and code[i + 1].text == ","
                          and code[i + 2].kind == "ident"]
        for macro, args in calls(unit.tokens, _CALLS.__contains__):
            if len(args) > _CALLS[macro]:
                found.append(function_name(args[_CALLS[macro]]))
        return [Case(name, name) for name in found if name]
