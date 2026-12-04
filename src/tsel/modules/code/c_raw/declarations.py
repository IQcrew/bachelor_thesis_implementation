"""Top level of one variant of a file: cut it into declarations and say what each one defines.
Prototypes, extern declarations and forward declarations define nothing."""
from dataclasses import dataclass, field

from .lexer import Token
from .patterns import ISR_WORDS

PAIRS = {"(": ")", "[": "]", "{": "}"}
_ATTRIBUTES = {"__attribute__", "__declspec", "__asm__", "__asm", "_Alignas", "__pragma"}
_QUALIFIERS = {"const", "volatile", "restrict"}
_STARTS_DECLARATION = {"static", "typedef", "extern", "void", "struct", "enum", "union"}


@dataclass
class Decl:
    what: str                       # function | variable | type | invocation
    name: str
    tokens: list[Token]             # everything that belongs to it, for the hash
    head: list[Token] = field(default_factory=list)        # names here are used as types
    code: list[Token] = field(default_factory=list)        # names here are used by statements
    params: list[list[Token]] = field(default_factory=list)
    static: bool = False
    interrupt: bool = False
    constants: list[str] = field(default_factory=list)
    macro: str = ""                 # of a test definition, e.g. ZTEST; name is then the test's


def split(tokens: list[Token]) -> tuple[list[Decl], list[str]]:
    decls: list[Decl] = []
    warnings: list[str] = []
    i, start, depth, linkage = 0, 0, 0, 0
    count = len(tokens)

    def finish(end: int) -> None:
        chunk = _trim(tokens[start:end])
        if not chunk:
            return
        try:
            decls.extend(_declaration(chunk))
        except Exception as error:                          # one bad piece must not lose the file
            warnings.append(f"line {chunk[0].line}: not understood ({type(error).__name__})")

    while i < count:
        text = tokens[i].text if tokens[i].kind == "punct" else None
        if text in ("(", "["):
            depth += 1
        elif text in (")", "]"):
            depth = max(depth - 1, 0)
            if depth == 0 and text == ")" and _ends_invocation(tokens, start, i):
                finish(i + 1)
                start = i + 1
        elif text == ";":
            if depth:
                warnings.append(f"line {tokens[i].line}: parenthesis never closed")
                depth = 0
            finish(i + 1)
            start = i + 1
        elif text == "{" and not depth:
            head = _code(tokens[start:i])
            if len(head) == 2 and head[0].text == "extern" and head[1].kind == "string":
                linkage += 1
                start = i + 1
            else:
                end = _closing(tokens, i)
                if end is None:
                    warnings.append(f"line {tokens[i].line}: brace never closed")
                    end = count - 1
                function = _function(_trim(tokens[start:i]), tokens[start:end + 1], tokens[i:end + 1])
                if function:
                    decls.append(function)
                    start = end + 1
                elif not _continues(head):
                    warnings.append(f"line {tokens[i].line}: block not understood, skipped")
                    start = end + 1
                i = end
        elif text == "}" and not depth:
            if linkage:
                linkage -= 1
            else:
                warnings.append(f"line {tokens[i].line}: brace never opened")
            start = i + 1
        i += 1
    if _code(tokens[start:]):
        warnings.append(f"line {tokens[start].line}: declaration never ends")
        finish(count)
    return decls, warnings


def _continues(head: list[Token]) -> bool:
    """The braces are a type body or an initializer: the declaration goes on after them."""
    return any(t.text in ("=", "struct", "union", "enum", "typedef") for t in head)


def _code(tokens: list[Token]) -> list[Token]:
    return [t for t in tokens if t.kind != "cond"]


def _trim(tokens: list[Token]) -> list[Token]:
    """Conditions around an entity are not part of it."""
    first, last = 0, len(tokens)
    while first < last and tokens[first].kind == "cond":
        first += 1
    while last > first and tokens[last - 1].kind == "cond":
        last -= 1
    return tokens[first:last]


def _closing(tokens: list[Token], opening: int) -> int | None:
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


def _ends_invocation(tokens: list[Token], start: int, end: int) -> bool:
    """A macro call without ";" followed by a new declaration."""
    following = next((t for t in tokens[end + 1:] if t.kind != "cond"), None)
    if following is None or following.text not in _STARTS_DECLARATION or following.line == tokens[end].line:
        return False
    head = _code(tokens[start:end + 1])
    return (len(head) > 2 and head[0].kind == "ident" and head[1].text == "("
            and _closing(head, 1) == len(head) - 1)


def _plain(tokens: list[Token]) -> tuple[list[Token], bool]:
    """Without conditions and compiler attributes; whether one of them marks an interrupt."""
    code, out, interrupt, i = _code(tokens), [], False, 0
    while i < len(code):
        token = code[i]
        if token.text in _ATTRIBUTES and i + 1 < len(code) and code[i + 1].text == "(":
            end = _closing(code, i + 1) or len(code) - 1
            interrupt = interrupt or any(t.text.strip("_") == "interrupt" for t in code[i:end])
            i = end + 1
            continue
        if token.text in ISR_WORDS and token.text.startswith("__"):
            interrupt = True
        else:
            out.append(token)
        i += 1
    return out, interrupt


def _split_commas(tokens: list[Token]) -> list[list[Token]]:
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


def _top_groups(tokens: list[Token]) -> list[tuple[int, int]]:
    """(open, close) of the parentheses that are not inside any other bracket."""
    groups, i = [], 0
    while i < len(tokens):
        if tokens[i].text in PAIRS:
            end = _closing(tokens, i)
            if end is None:
                break
            if tokens[i].text == "(":
                groups.append((i, end))
            i = end
        i += 1
    return groups


def _pointer_name(tokens: list[Token]) -> int | None:
    """Index of x in (*x), (*x[4]) or (CALL *x), the way function pointers are written."""
    for opening, closing in _top_groups(tokens):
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


def _declarator(tokens: list[Token]) -> tuple[str, int]:
    """(object | function | none, index of the name) of one declarator without initializer."""
    end = len(tokens)
    while end and tokens[end - 1].text == "]":
        depth = 0
        while end:
            end -= 1
            depth += {"]": 1, "[": -1}.get(tokens[end].text, 0)
            if depth == 0:
                break
    if end and tokens[end - 1].text == ":":
        end -= 1
    if end >= 2 and tokens[end - 2].text == ":":                       # bit field
        end -= 2
    if end and tokens[end - 1].kind == "ident":
        return "object", end - 1
    pointer = _pointer_name(tokens[:end])
    if pointer is not None:
        return "object", pointer
    groups = _top_groups(tokens[:end])
    for opening, _ in reversed(groups):
        before = opening - 1
        if before >= 0 and tokens[before].text == ")" and before >= 2 and tokens[before - 2].text == "(":
            before -= 1                                                 # int (name)(int)
        if before >= 0 and tokens[before].kind == "ident":
            return "function", before
    return "none", 0


def _parameters(tokens: list[Token], name: int) -> list[list[Token]]:
    opening = next((i for i in range(name + 1, len(tokens)) if tokens[i].text == "("), None)
    if opening is None:
        return []
    inner = tokens[opening + 1:_closing(tokens, opening) or len(tokens)]
    if [t.text for t in inner] in ([], ["void"]):
        return []
    return _split_commas(inner)


def _function(head: list[Token], tokens: list[Token], body: list[Token]) -> Decl | None:
    plain, interrupt = _plain(head)
    if not plain or plain[0].text == "typedef":
        return None
    if plain[-1].text != ")":
        # words after the head: a macro such as NORETURN, or "interrupt 1"
        groups = [(o, c) for o, c in _top_groups(plain) if o and plain[o - 1].kind == "ident"]
        if not groups or _continues(plain):
            return None
        tail = plain[groups[-1][1] + 1:]
        if not all(t.kind in ("ident", "number") for t in tail):
            return None
        interrupt = interrupt or any(t.text == "interrupt" for t in tail)
        plain = plain[:groups[-1][1] + 1]
    depth = 0
    for token in plain:
        depth += 1 if token.text in PAIRS else -1 if token.text in (")", "]", "}") else 0
        if token.text == "=" and depth == 0:
            return None
    what, name = _declarator(plain)
    if what != "function":
        return None
    return Decl("function", plain[name].text, _trim(tokens), head=plain[:name], code=body,
                params=_parameters(plain, name), interrupt=interrupt,
                static=any(t.text == "static" for t in plain[:name]))


def _record(tokens: list[Token]) -> tuple[int, int, int] | None:
    """(keyword, opening, closing) of the first struct/union/enum body."""
    for i, token in enumerate(tokens):
        if token.text in ("=", "("):
            return None
        if token.text in ("struct", "union", "enum"):
            j = i + 1
            if j < len(tokens) and tokens[j].kind == "ident":
                j += 1
            if j < len(tokens) and tokens[j].text == "{":
                return i, j, _closing(tokens, j) or len(tokens) - 1
    return None


def _constants(body: list[Token]) -> list[str]:
    parts = _split_commas(body[1:-1])
    return [part[0].text for part in parts if part and part[0].kind == "ident"]


def _declaration(chunk: list[Token]) -> list[Decl]:
    plain, _ = _plain(chunk)
    if plain and plain[-1].text == ";":
        plain = plain[:-1]
    if not plain:
        return []
    words = [t.text for t in plain]
    typedef, static, extern = ("typedef" in words), ("static" in words), ("extern" in words)
    decls: list[Decl] = []
    record = _record(plain)
    rest = plain
    if record:
        keyword, opening, closing = record
        body = plain[opening:closing + 1]
        tag = plain[keyword + 1].text if opening == keyword + 2 else None
        constants = _constants(body) if words[keyword] == "enum" else []
        rest = plain[:opening] + plain[closing + 1:]
        names = [tag] if tag else []
        if typedef:
            for part in _split_commas(plain[closing + 1:]):
                what, index = _declarator(part)
                if what != "none" and part[index].text not in names:
                    names.append(part[index].text)
        declares_more = len(plain) > closing + 1
        if not names and not declares_more:
            first = constants[0] if constants else str(len(body))
            names = [f"{words[keyword]}{{{first}}}"]
        decls = [Decl("type", name, chunk, head=body, constants=constants) for name in names]
        if typedef or not declares_more:
            return decls
        if not tag:                                         # variable of a nameless type
            decls = []

    parts = _split_commas(rest)
    specifiers: list[Token] = []
    for number, part in enumerate(parts):
        equals = _initializer(part)
        declarator, initializer = (part, []) if equals is None else (part[:equals], part[equals:])
        if not declarator:
            continue
        what, name = _declarator(declarator)
        if number == 0:
            if (what == "function" or what == "none") and _is_invocation(declarator):
                if typedef or extern:
                    return decls
                return decls + [Decl("invocation", declarator[0].text, chunk,
                                     code=plain, params=_parameters(declarator, 0), static=static)]
            end = name
            while end and declarator[end - 1].text in ("*", "(", "const", "volatile"):
                end -= 1
            specifiers = declarator[:end]
            if what == "object" and (name == 0 or specifiers == []):
                return decls                                # a lone word declares nothing
            head = declarator[:name] + declarator[name + 1:]
        else:
            head = specifiers + declarator[:name] + declarator[name + 1:]
        if what == "none" or (what == "object" and declarator[name].text in ("struct", "union", "enum")):
            continue
        if len(declarator) == 2 and declarator[0].text in ("struct", "union", "enum"):
            continue                                        # forward declaration
        tokens = chunk if len(parts) == 1 or record else specifiers + part[0 if number else len(specifiers):]
        if record:
            body_start, body_end = record[1], record[2]
            if not (static or declarator[name].text):
                continue
            head = head + ([] if record and decls else plain[body_start:body_end + 1])
        if typedef:
            decls.append(Decl("type", declarator[name].text, tokens, head=head))
        elif what == "object" and not (extern and equals is None):
            decls.append(Decl("variable", declarator[name].text, tokens, head=head,
                              code=initializer, static=static))
    return decls


def _initializer(part: list[Token]) -> int | None:
    depth = 0
    for i, token in enumerate(part):
        if token.text in PAIRS:
            depth += 1
        elif token.text in (")", "]", "}"):
            depth -= 1
        elif token.text == "=" and depth == 0:
            return i
    return None


def _is_invocation(tokens: list[Token]) -> bool:
    return (len(tokens) > 2 and tokens[0].kind == "ident" and tokens[1].text == "("
            and _closing(tokens, 1) == len(tokens) - 1 and _pointer_name(tokens) is None)
