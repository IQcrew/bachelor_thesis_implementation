"""Brackets and commas in a list of tokens: the helpers the declaration and key code share."""
from .lexer import Token

PAIRS = {"(": ")", "[": "]", "{": "}"}
_QUALIFIERS = {"const", "volatile", "restrict"}


def closing(tokens: list[Token], opening: int) -> int | None:
    wanted, depth = PAIRS[tokens[opening].text], 0
    for i in range(opening, len(tokens)):
        if tokens[i].kind != "punct":
            continue
        if tokens[i].text == tokens[opening].text:
            depth += 1
        elif tokens[i].text == wanted:
            depth -= 1
            if depth == 0:
                return i
    return None


def split_commas(tokens: list[Token]) -> list[list[Token]]:
    parts, depth = [[]], 0
    for token in tokens:
        if token.text in PAIRS:
            depth += 1
        elif token.text in (")", "]", "}"):
            depth -= 1
        if token.text == "," and depth == 0:
            parts.append([])
        else:
            parts[-1].append(token)
    return parts


def top_groups(tokens: list[Token]) -> list[tuple[int, int]]:
    """(open, close) of the parentheses that are not inside any other bracket."""
    groups, i = [], 0
    while i < len(tokens):
        if tokens[i].text in PAIRS:
            end = closing(tokens, i)
            if end is None:
                break
            if tokens[i].text == "(":
                groups.append((i, end))
            i = end
        i += 1
    return groups


def pointer_name(tokens: list[Token]) -> int | None:
    """Index of x in (*x), (*x[4]) or (CALL *x), the way function pointers are written."""
    for opening, closing in top_groups(tokens):
        inner = tokens[opening + 1:closing]
        if closing + 1 >= len(tokens) or tokens[closing + 1].text not in ("(", "["):
            continue                                # a parameter list such as (T *x)
        stop = next((i for i, t in enumerate(inner) if t.text != "*" and t.kind != "ident"), len(inner))
        star = next((i for i in range(stop) if inner[i].text == "*"), None)
        if star is None:
            continue
        names = [i for i in range(star, stop)
                 if inner[i].kind == "ident" and inner[i].text not in _QUALIFIERS]
        if names and (stop == len(inner) or inner[stop].text == "["):
            return opening + 1 + names[-1]
    return None
