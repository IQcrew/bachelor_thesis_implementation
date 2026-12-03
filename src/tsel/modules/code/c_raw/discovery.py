"""Test cases of one file: the functions that a run macro starts, e.g. RUN_TEST(name). The macro
is the signal; names are not."""
from .lexer import Token


def run_names(tokens: list[Token], macros) -> list[str]:
    """The names given to the run macros as their first argument."""
    code = [t for t in tokens if t.kind != "cond"]
    return [code[i + 2].text for i in range(len(code) - 3)
            if code[i].text in macros and code[i + 1].text == "(" and code[i + 2].kind == "ident"
            and code[i + 3].text in (")", ",")]


def reached(name: str, by_name: dict[str, list[str]], names_in: dict[str, list[str]]) -> list[str]:
    """Keys of the file's own definitions of name and of all that they mention, directly or through
    each other. by_name: name -> keys of this file; names_in: key -> names it mentions."""
    found: dict[str, None] = {}
    waiting = list(by_name.get(name, ()))
    while waiting:
        key = waiting.pop()
        if key not in found:
            found[key] = None
            for used in names_in.get(key, ()):
                waiting += by_name.get(used, ())
    return sorted(found)
