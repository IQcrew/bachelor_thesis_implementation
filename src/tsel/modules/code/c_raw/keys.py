"""Identity of an entity: the name and the parameter types; a static one also has its file.
Parameter names and top-level const do not count, array parameters equal pointers."""
from .declarations import PAIRS, _closing, _pointer_name, _split_commas
from .lexer import Token

_TYPE_WORDS = {"void", "char", "short", "int", "long", "float", "double", "signed", "unsigned",
               "_Bool", "bool", "const", "volatile", "restrict", "struct", "union", "enum"}
_BEFORE_TYPE = {"const", "volatile", "restrict", "register"}


def parameter(tokens: list[Token]) -> tuple[str, str | None]:
    """(type as written in a key, name if there is one)."""
    tokens = [t for t in tokens if t.text != "register"]
    if not tokens:
        return "", None
    pointer = _pointer_name(tokens)
    if pointer is not None:
        return _function_pointer(tokens, pointer), tokens[pointer].text
    opening = next((i for i, t in enumerate(tokens) if t.text == "("), None)
    if opening is not None and tokens[opening + 1:opening + 2] and tokens[opening + 1].text == "*":
        return _function_pointer(tokens, None, opening), None

    bracket = next((i for i, t in enumerate(tokens) if t.text == "["), len(tokens))
    base, arrays = tokens[:bracket], tokens[bracket:]
    name = None
    if len(base) > 1 and base[-1].kind == "ident" and base[-1].text not in _TYPE_WORDS:
        before = [t.text for t in base[:-1]]
        if before[-1] not in ("struct", "union", "enum") and set(before) - _BEFORE_TYPE:
            name = base.pop().text
    words = [t.text for t in base]
    if arrays:
        end = _closing(arrays, 0)
        inner = [t.text for t in arrays[(end or 0) + 1:]]
        if inner:
            return _join(words + ["(", "*", ")"] + inner), name
        words.append("*")
        arrays_were = True
    else:
        arrays_were = False
    return _join(_without_top_const(words, arrays_were)), name


def _without_top_const(words: list[str], from_array: bool) -> list[str]:
    stars = [i for i, w in enumerate(words) if w == "*"]
    if not stars:
        return [w for w in words if w not in ("const", "restrict")]
    last = stars[-1]
    head, tail = words[:last + 1], [w for w in words[last + 1:] if w not in ("const", "restrict")]
    if from_array and len(stars) > 1:
        # char *const v[] : the const sits on the element, which is not top level
        return head + tail
    return head + tail


def _function_pointer(tokens: list[Token], name: int | None, opening: int | None = None) -> str:
    if name is not None:
        opening = max(i for i in range(name) if tokens[i].text == "(")
    closing = _closing(tokens, opening) or len(tokens) - 1
    stars = ["*" for t in tokens[opening:closing] if t.text == "*"]
    after = tokens[closing + 1:]
    if after and after[0].text == "(":
        end = _closing(after, 0) or len(after) - 1
        inner = ",".join(parameter(p)[0] for p in _split_commas(after[1:end]))
        after_text = ["(", inner or "void", ")"] + [t.text for t in after[end + 1:]]
    else:
        after_text = [t.text for t in after]
    return _join([t.text for t in tokens[:opening]] + ["("] + stars + [")"] + after_text)


def _join(words: list[str]) -> str:
    text = ""
    for word in words:
        if text and (text[-1].isalnum() or text[-1] == "_") and (word[0].isalnum() or word[0] == "_"):
            text += " "
        text += word
    return text


def signature(params: list[list[Token]]) -> tuple[str, set[str], int, bool]:
    """("(uint32_t,char*)", parameter names, number of fixed parameters, variadic)."""
    types, names = [], set()
    for tokens in params:
        type_text, name = parameter(tokens)
        types.append(type_text)
        if name:
            names.add(name)
    variadic = "..." in types
    return f"({','.join(types) or 'void'})", names, len(types) - variadic, variadic


def key(name: str, path: str, static: bool, signature_text: str = "") -> str:
    plain = name + signature_text
    return f"{path}::{plain}" if static else plain


__all__ = ["PAIRS", "key", "parameter", "signature"]
