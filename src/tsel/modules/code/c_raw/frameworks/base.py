"""What a framework adapter is: it knows how one framework writes test cases, nothing else."""
from dataclasses import dataclass

from ..declarations import Decl
from ..tokens import closing, split_commas
from ..lexer import Token


@dataclass
class Case:
    name: str                       # in the test id "<file>::<name>"
    runs: str                       # name of the function it runs
    also: tuple = ()                # further names it uses, e.g. the setup of its suite


@dataclass
class Unit:
    """One variant of one test file."""
    path: str
    tokens: list[Token]             # without conditions
    decls: list[Decl]               # test definitions already carry their test name


class Adapter:
    name = ""
    noise: frozenset = frozenset()  # words to drop before the file is cut into declarations

    def definition(self, macro: str, args: list[str]) -> str | None:
        """The test name if "macro(args) { ... }" defines a test case."""
        return None

    def cases(self, unit: Unit) -> list[Case]:
        """The test cases of the file, in the order of the file."""
        raise NotImplementedError


def defined(unit: Unit, macros) -> list[Case]:
    return [Case(d.name, d.name) for d in unit.decls if d.macro in macros]


def calls(tokens: list[Token], wanted):
    """(macro or function name, its arguments as token lists) of every call that wanted accepts."""
    for i in range(len(tokens) - 1):
        if tokens[i].kind == "ident" and tokens[i + 1].text == "(" and wanted(tokens[i].text):
            end = closing(tokens, i + 1)
            if end is not None:
                yield tokens[i].text, split_commas(tokens[i + 2:end])


def function_name(argument: list[Token]) -> str | None:
    """f of an argument written as f or &f."""
    words = [t for t in argument if t.text != "&"]
    return words[0].text if len(words) == 1 and words[0].kind == "ident" else None
