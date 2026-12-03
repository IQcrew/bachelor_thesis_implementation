"""List the small faults that can be put into one C file.

A fault replaces one line: a flipped comparison, another constant, a dropped statement,
swapped arguments. Comments, strings and code outside functions are left alone;
of the preprocessor lines only the values of #define are touched.
"""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Fault:
    line: int          # 1-based
    operator: str
    text: str          # the new line, without its line end


_HIDDEN = re.compile(r'//[^\n]*|/\*(?s:.*?)\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')


def _swap(a: str, b: str):
    return lambda match: b if match.group() == a else a


def _next_value(match: re.Match) -> str:
    digits, suffix = match.group(1), match.group(2)
    hexadecimal = digits.lower().startswith("0x")
    value = int(digits, 16 if hexadecimal else 10)
    value = 0 if value == 1 else value + 1
    return (f"{digits[:2]}{value:0{len(digits) - 2}x}" if hexadecimal else str(value)) + suffix


# operator name, pattern, replacement of the match
_IN_VALUES = [
    ("constant", r"(?<![\w.])(0[xX][0-9a-fA-F]+|[1-9]\d*|0)([uUlL]*)(?![\w.])", _next_value),
    ("bitwise", r"(?<= )[&|](?= )", _swap("&", "|")),
    ("shift", r"<<(?!=)|>>(?!=)", _swap("<<", ">>")),
]
_IN_CODE = _IN_VALUES + [
    ("relational", r"(?<![<>=-])<(?![<=])|<=(?!=)", _swap("<", "<=")),
    ("relational", r"(?<![<>=-])>(?![>=])|(?<![>-])>=", _swap(">", ">=")),
    ("equality", r"==|!=", _swap("==", "!=")),
    ("logical", r"&&|\|\|", _swap("&&", "||")),
    ("arithmetic", r"(?<= )[+-](?= )", _swap("+", "-")),
    ("increment", r"\+\+|--", _swap("++", "--")),
    ("compound", r"\+=|-=", _swap("+=", "-=")),
    ("compound", r"\|=|&=", _swap("|=", "&=")),
    ("boolean", r"\btrue\b|\bfalse\b", _swap("true", "false")),
    ("negation", r"!(?=[A-Za-z_(])", lambda match: ""),
]
_STATEMENT = re.compile(
    r"^\s*(?!(?:if|for|while|switch|return|sizeof)\b)"
    r"(?:[A-Za-z_]\w*\s*\(.*\)"                                                 # a call
    r"|\*?[A-Za-z_]\w*(?:(?:->|\.)\w+|\[[^\]]*\])*\s*(?:\+\+|--)"                # x++
    r"|\*?[A-Za-z_]\w*(?:(?:->|\.)\w+|\[[^\]]*\])*\s*(?:[-+*/%&|^]|<<|>>)?=(?!=).*)"  # x = y
    r"\s*;\s*$")
_ARGUMENTS = re.compile(r"\b(?!(?:if|for|while|switch|sizeof)\b)[A-Za-z_]\w*\(\s*"
                        r"([^(),;]+?)\s*,\s*([^(),;]+?)\s*(?=[,)])")
_DEFINE = re.compile(r"^\s*#\s*define\s+\w+(?:\([^)]*\))?")


def _mask(source: str) -> str:
    """The same text with comments and literals blanked; positions and lines stay."""
    return _HIDDEN.sub(lambda m: re.sub(r"[^\r\n]", "_" if m.group()[0] in "\"'" else " ", m.group()), source)


def find_faults(source: str, lines: set[int] | None = None) -> list[Fault]:
    """All faults of the file, or only those on the given lines."""
    found: list[Fault] = []
    depth, directive = 0, False
    for number, (line, masked) in enumerate(zip(source.split("\n"), _mask(source).split("\n")), 1):
        line, masked = line.rstrip("\r"), masked.rstrip("\r")
        preprocessor = directive or masked.lstrip().startswith("#")
        directive = preprocessor and masked.endswith("\\")
        define = _DEFINE.match(masked) if preprocessor else None
        inside = not preprocessor and depth > 0
        if not preprocessor:
            depth = max(0, depth + masked.count("{") - masked.count("}"))
        if (lines is not None and number not in lines) or not (inside or define):
            continue

        def add(operator, start, end, new):
            found.append(Fault(number, operator, line[:start] + new + line[end:]))

        for operator, pattern, replace in (_IN_CODE if inside else _IN_VALUES):
            for match in re.finditer(pattern, masked):
                if define is None or match.start() >= define.end():
                    add(operator, match.start(), match.end(), replace(match))
        if not inside:
            continue
        if _STATEMENT.match(masked):
            indent = len(line) - len(line.lstrip())
            add("drop_statement", indent, len(line), ";")
        for match in _ARGUMENTS.finditer(masked):
            first, second = line[slice(*match.span(1))], line[slice(*match.span(2))]
            if first != second:
                between = line[match.end(1):match.start(2)]
                add("swap_arguments", match.start(1), match.end(2), second + between + first)
    return found


def apply(source: str, fault: Fault) -> str:
    lines = source.split("\n")
    old = lines[fault.line - 1]
    lines[fault.line - 1] = fault.text + ("\r" if old.endswith("\r") else "")
    return "\n".join(lines)
