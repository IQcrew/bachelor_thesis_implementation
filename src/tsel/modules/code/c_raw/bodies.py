"""Names used by statements, initializers and macro bodies. Parameters, local variables and
member names are not references."""
from typing import NamedTuple

from .lexer import Token


class Ref(NamedTuple):
    """A name used by an entity (becomes a Mention)."""
    name: str
    usage: str
    args: int | None = None
    member: str | None = None

KEYWORDS = set(
    "auto break case char const continue default do double else enum extern float for goto if "
    "inline int long register restrict return short signed sizeof static struct switch typedef "
    "union unsigned void volatile while _Bool _Static_assert __inline __inline__ __volatile__ "
    "__restrict __extension__ __typeof__ typeof defined __VA_ARGS__ asm __asm __asm__".split())
_ASSIGN = {"=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="}
_BOUNDARY = {"{", "}", ";", ":", "else", "do"}
_NOT_A_TYPE = {"return", "goto", "case", "sizeof", "else", "do", "break", "continue", "default"}
_RECORD = {"struct", "union", "enum"}


_ATTRIBUTES = {"__attribute__", "__declspec", "__pragma", "_Pragma"}


def _without_attributes(tokens: list[Token]) -> list[Token]:
    out, depth = [], 0
    for i, token in enumerate(tokens):
        if depth:
            depth += {"(": 1, ")": -1}.get(token.text, 0)
        elif token.text in _ATTRIBUTES:
            continue
        elif token.text == "(" and i and tokens[i - 1].text in _ATTRIBUTES:
            depth = 1
        else:
            out.append(token)
    return out


def type_refs(tokens: list[Token], skip: set[str] = frozenset()) -> list[Ref]:
    """Names in a declaration head or type body: they can only be types or macros."""
    return [Ref(t.text, "type") for t in _without_attributes(tokens)
            if t.kind == "ident" and t.text not in KEYWORDS and t.text not in skip]


def member_type_refs(body: list[Token]) -> list[Ref]:
    """type_refs of a struct or union body, without the names of its members."""
    code = [t for t in body if t.kind != "cond"]
    members = set()
    for i in range(1, len(code) - 1):
        before, after = code[i - 1], code[i + 1].text
        declared = before.kind == "ident" or before.text in ("*", ",", "}")
        pointer = before.text == "*" and after == ")"
        if code[i].kind == "ident" and declared and (after in (";", "[", ",", ":") or pointer):
            members.add(i)
    return type_refs([t for i, t in enumerate(code) if i not in members])


def scan(tokens: list[Token], local_names: set[str] = frozenset()) -> tuple[list[Ref], int]:
    """(references, number of calls through a pointer)."""
    conditions = [t for t in tokens if t.kind == "cond"]
    tokens = _without_attributes([t for t in tokens if t.kind != "cond"])
    words = [t.text if t.kind in ("punct", "ident") else "0" for t in tokens]
    words += [""] * 3
    closing = _brackets(words)
    local_names = set(local_names) | _locals(tokens, words, closing)
    refs: list[Ref] = []
    indirect = 0

    for i, token in enumerate(tokens):
        word = words[i]
        before = words[i - 1] if i else ""
        if word == "(" and words[i + 1] == "*" and words[closing.get(i, len(tokens))] == ")":
            after = closing.get(i, len(tokens)) + 1
            if words[after] == "(" and (not i or tokens[i - 1].kind != "ident" or before == "return"):
                indirect += 1
        if token.kind != "ident" or word in KEYWORDS or before in (".", "->", "goto"):
            continue
        if before == "##" or words[i + 1] == "##" or before == "#":
            continue
        if words[i + 1] == ":" and before in ("{", "}", ";", ""):
            continue                                                    # label
        if before in _RECORD:
            refs.append(Ref(word, "type"))
            continue

        j, path, indexed = i + 1, [], False
        while True:
            if words[j] == "[" and j in closing:
                indexed = True
                j = closing[j] + 1
            elif words[j] in (".", "->") and j + 1 < len(tokens) and tokens[j + 1].kind == "ident":
                path.append(words[j + 1])
                j += 2
            else:
                break
        through = words[j] == "(" and (path or indexed or word in local_names)
        indirect += 1 if through else 0
        if word in local_names:
            continue

        member = ".".join(path) or None
        increment = words[j] in ("++", "--") or before in ("++", "--")
        if words[j] in _ASSIGN:
            usages = ["write"] if words[j] == "=" else ["read", "write"]
        elif increment:
            usages = ["read", "write"]
        elif before == "&" and not (i >= 2 and (tokens[i - 2].kind in ("ident", "number") or words[i - 2] == "]")):
            usages = ["address"]
        elif words[j] == "(" and j == i + 1:
            refs.append(Ref(word, "call", _arguments(words, i + 1, closing)))
            continue
        else:
            usages = ["read"]
        refs.extend(Ref(word, usage, member=member) for usage in usages)

    for condition in conditions:                    # a macro tested inside a body matters too
        refs.extend(Ref(t.text, "type") for t in condition.sub[1:]
                    if t.kind == "ident" and t.text != "defined")
    return refs, indirect


def _brackets(words: list[str]) -> dict[int, int]:
    closing, stack = {}, []
    for i, word in enumerate(words):
        if word in ("(", "[", "{"):
            stack.append(i)
        elif word in (")", "]", "}") and stack:
            closing[stack.pop()] = i
    return closing


def _arguments(words: list[str], opening: int, closing: dict[int, int]) -> int | None:
    end = closing.get(opening)
    if end is None:
        return None
    if end == opening + 1:
        return 0
    count, i = 1, opening + 1
    while i < end:
        if words[i] in ("(", "[", "{"):
            i = closing.get(i, i)
        elif words[i] == ",":
            count += 1
        i += 1
    return count


def _locals(tokens: list[Token], words: list[str], closing: dict[int, int]) -> set[str]:
    names: set[str] = set()
    count = len(tokens)

    def is_name(i: int) -> bool:
        return i < count and tokens[i].kind == "ident" and words[i] not in KEYWORDS

    for start in range(1, count):
        if not (words[start - 1] in _BOUNDARY or (words[start - 1] == "(" and words[start - 2] == "for")):
            continue
        i = start
        while i < count and tokens[i].kind == "ident" and words[i] not in _NOT_A_TYPE:
            i += 1
        if i == start:
            continue
        stars = i
        while words[stars] in ("*", "const", "volatile", "restrict"):
            stars += 1
        if stars > i:
            if is_name(stars):
                name = stars
            else:
                continue
        elif words[i] == "(" and words[i + 1] == "*" and is_name(i + 2):
            name = i + 2                                    # function pointer
        else:
            name = i - 1
            if name == start or not is_name(name):
                continue
        after = words[name + 1]
        if after not in ("=", ";", "[", ",", ")"):
            continue
        names.add(words[name])
        j = name + 1
        while j < count and words[j] not in (";", "{", "}", ")"):    # more declarators
            if words[j] in ("(", "[") or (words[j] == "=" and words[j + 1] == "{"):
                j = closing.get(j if words[j] != "=" else j + 1, j)
            elif words[j] == ",":
                k = j + 1
                while words[k] == "*":
                    k += 1
                if is_name(k):
                    names.add(words[k])
            j += 1
    return names
