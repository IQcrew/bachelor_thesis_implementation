"""FeatureProvider "change_shape": what the change itself looks like, from the diff and the parser.
No language model. The values are the same for every test of a change.

Counts of changed entities by kind, whether a public or a static one is among them, lines of code
added and removed (comment and blank lines do not count), files and directories touched, and whether
the changed lines edit a condition, a constant, an operator, or a call or return.
"""
import re
from collections import Counter
from posixpath import dirname

from ...types import ChangeContext, FeatureTable, TestCase
from ..code.patch import changed_lines

KINDS = ("function", "macro", "variable", "type", "isr", "register")
EDITS = ("condition", "constant", "operator", "call_or_return")
TOKEN = re.compile(r"""//.*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\d[\w.]*|[A-Za-z_]\w*"""
                   r"""|<<=|>>=|->|\+\+|--|<<|>>|&&|\|\||[-+*/%&|^!<>=]=|\S""")
OPERATORS = frozenset("+ - * / % & | ^ ! ~ < > ++ -- << >> && || == != <= >= += -= *= /= %= &= |= ^= <<= >>=".split())
CONDITION = re.compile(r"\b(if|while|for|switch|case)\b|\?")
CONSTANT = re.compile(r"""\d|["']|[A-Z][A-Z0-9_]+$""")
CALL = re.compile(r"\b(?!(?:if|while|for|switch|sizeof)\b)[A-Za-z_]\w*\s*\(|\breturn\b")


class ChangeShape:
    name, version = "change_shape", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        entities = Counter("macro" if e.kind == "macro_invocation" else e.kind for e in ctx.changed)
        removed, added = [], []
        for file in ctx.diff.files:
            old, new = changed_lines(file.patch)
            removed += old
            added += new
        named = [e for e in ctx.changed if e.kind in ("function", "variable")]
        row = {f"chg_{kind}": entities[kind] for kind in KINDS}
        row |= {
            "chg_public": any(not e.static for e in named), "chg_static": any(e.static for e in named),
            "chg_lines_added": len(added), "chg_lines_removed": len(removed),
            "chg_files": len(ctx.diff.files),
            "chg_directories": len({dirname(f.path) for f in ctx.diff.files}),
        }
        row |= {f"chg_edits_{name}": value for name, value in _edits(removed, added).items()}
        values = [float(x) for x in row.values()]
        return FeatureTable(list(row), [test.id for test in tests], [list(values) for _ in tests])


def _edits(removed: list[str], added: list[str]) -> dict[str, bool]:
    """Judged on the lines that differ; constants and operators on the tokens that differ."""
    old, new = Counter(map(str.strip, removed)), Counter(map(str.strip, added))
    lines = list((old - new) + (new - old))
    before = Counter(token for line in removed for token in TOKEN.findall(line) if token[:2] not in ("//", "/*"))
    after = Counter(token for line in added for token in TOKEN.findall(line) if token[:2] not in ("//", "/*"))
    tokens = list((before - after) + (after - before))
    return {
        "condition": any(CONDITION.search(line) for line in lines),
        "constant": any(CONSTANT.match(token) for token in tokens),
        "operator": any(token in OPERATORS for token in tokens),
        "call_or_return": any(CALL.search(line) for line in lines),
    }
