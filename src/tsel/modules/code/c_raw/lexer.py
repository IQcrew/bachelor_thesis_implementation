"""Source text -> tokens. Comments and whitespace are dropped, spliced lines are joined,
a preprocessor line is one "directive" token that holds its own tokens."""
import re
from dataclasses import dataclass

_PUNCT = ["...", "<<=", ">>=", "->", "++", "--", "<<", ">>", "<=", ">=", "==", "!=", "&&", "||",
          "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "##"]

_TOKEN = re.compile(
    r"(?P<newline>\n)"
    r"|(?P<space>[ \t\r\f\v]+)"
    r"|(?P<comment>//[^\n]*|/\*(?s:.*?)\*/)"
    r"|(?P<opencomment>/\*)"
    r"|(?P<string>(?:u8|[uUL])?\"(?:\\.|[^\"\\\n])*\")"
    r"|(?P<char>[uUL]?'(?:\\.|[^'\\\n])*')"
    r"|(?P<openquote>[\"'])"
    r"|(?P<number>\.?\d(?:[eEpP][+-]|[\w.])*)"
    r"|(?P<ident>[^\W\d]\w*)"
    r"|(?P<punct>" + "|".join(map(re.escape, _PUNCT)) + r"|(?s:.))")


@dataclass
class Token:
    kind: str                      # ident | number | string | char | punct | directive | cond
    text: str
    line: int
    space_before: bool = False
    sub: list | None = None        # tokens of a directive, without the "#"
    under: tuple = ()              # names in the conditions of the #if blocks around it


def lex(source: str) -> tuple[list[Token], list[str]]:
    text, splices = _splice(source)
    tokens: list[Token] = []
    warnings: list[str] = []
    directive: Token | None = None
    line, line_start, space = 1, True, False
    pos, end, splice = 0, len(text), 0
    while pos < end:
        while splice < len(splices) and splices[splice] <= pos:
            line += 1
            splice += 1
        match = _TOKEN.match(text, pos)
        kind, value = match.lastgroup, match.group()
        pos = match.end()
        if kind == "newline":
            line += 1
            line_start, space, directive = True, True, None
        elif kind in ("space", "comment"):
            line += value.count("\n")
            space = True
        elif kind == "opencomment":
            warnings.append(f"line {line}: comment is never closed")
            break
        elif kind == "openquote":
            warnings.append(f"line {line}: quote is never closed")
            close = text.find("\n", pos)
            pos = end if close < 0 else close
        elif value == "#" and line_start:
            directive = Token("directive", "#", line, sub=[])
            tokens.append(directive)
            line_start = False
        else:
            token = Token(kind, value, line, space)
            (tokens if directive is None else directive.sub).append(token)
            line_start, space = False, False
    return tokens, warnings


def _splice(source: str) -> tuple[str, list[int]]:
    """Remove backslash-newline; also the positions where it was, to keep line numbers."""
    parts = re.split(r"\\[ \t]*\r?\n", source.removeprefix("﻿"))
    positions, length = [], 0
    for part in parts[:-1]:
        length += len(part)
        positions.append(length)
    return "".join(parts), positions
