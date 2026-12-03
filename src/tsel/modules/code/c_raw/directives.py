"""Preprocessor lines. Conditions are never evaluated: every branch counts (only a literal
"#if 0" is dead). Macros are recorded, not expanded.

Branches that are complete pieces of C stay side by side. Where a branch is only a fragment
(e.g. two function heads with one shared body), the file is read once per branch: variant k
takes branch k of every such group.

Every token and macro knows the names in the conditions of the blocks around it, the include
guard excepted: what stands in a block depends on them. An #elif or #else branch depends on the
conditions of the earlier branches too.
"""
from dataclasses import dataclass, field

from .lexer import Token

_OPEN = {"(": ")", "[": "]", "{": "}"}


@dataclass
class MacroDef:
    name: str
    params: list[str] | None            # None = object-like
    body: list[Token]
    under: tuple = ()                   # as Token.under


@dataclass
class Preprocessed:
    variants: list[list[Token]]
    macros: list[MacroDef] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class _Branch:
    condition: list[Token]              # the directive's tokens, e.g. if defined ( X )
    items: list = field(default_factory=list)       # Token | _Group


@dataclass
class _Group:
    branches: list[_Branch]
    has_else: bool = False
    split: bool = False                 # branches are fragments: one variant each


def preprocess(tokens: list[Token]) -> Preprocessed:
    result = Preprocessed([])
    guard = _include_guard(tokens)
    root = _Branch([])
    stack: list[_Group] = []
    for token in tokens:
        current = stack[-1].branches[-1] if stack else root
        if token.kind != "directive":
            current.items.append(token)
            continue
        words = token.sub
        name = words[0].text if words else ""
        if name in ("if", "ifdef", "ifndef"):
            group = _Group([_Branch(words)])
            current.items.append(group)
            stack.append(group)
        elif name in ("elif", "elifdef", "elifndef", "else"):
            if not stack:
                result.warnings.append(f"line {token.line}: #{name} without #if")
                continue
            stack[-1].branches.append(_Branch(words))
            stack[-1].has_else = stack[-1].has_else or name == "else"
        elif name == "endif":
            if stack:
                stack.pop()
            else:
                result.warnings.append(f"line {token.line}: #endif without #if")
        elif name == "define" and token is not guard:
            current.items.append(token)         # collected later, when dead branches are gone
    if stack:
        result.warnings.append(f"{len(stack)} #if block(s) never closed")

    count = _prune(root, result, (), guard.sub[1].text if guard else None)
    for k in range(count):
        variant: list[Token] = []
        _emit(root, k, variant)
        result.variants.append(variant)
    return result


def _include_guard(tokens: list[Token]) -> Token | None:
    directives = [t for t in tokens if t.kind == "directive" and t.sub]
    if len(directives) < 2 or tokens[0] is not directives[0]:
        return None
    first, second = directives[0].sub, directives[1].sub
    if (first[0].text == "ifndef" and second[0].text == "define" and len(first) == 2
            and len(second) == 2 and first[1].text == second[1].text):
        return directives[1]
    return None


def _names(condition: list[Token], guard: str | None) -> list[str]:
    return [t.text for t in condition[1:] if t.kind == "ident" and t.text not in ("defined", guard)]


def _prune(branch: _Branch, result: Preprocessed, under: tuple, guard: str | None) -> int:
    """Drop dead branches, collect macros, note the conditions around everything and mark
    fragment groups. Returns the variant count."""
    count = 1
    items = []
    for item in branch.items:
        if isinstance(item, _Group):
            item.branches = [b for b in item.branches if not _is_dead(b)]
            seen = under
            for sub in item.branches:
                seen = tuple(dict.fromkeys((*seen, *_names(sub.condition, guard))))
                count = max(count, _prune(sub, result, seen, guard))
            item.split = any(not _is_complete(b) for b in item.branches)
            if item.split:
                count = max(count, len(item.branches) + (not item.has_else))
            items.append(item)
        elif item.kind == "directive":
            macro = _macro(item.sub)
            if macro:
                macro.under = under
                result.macros.append(macro)
            else:
                result.warnings.append(f"line {item.line}: #define without a name")
        else:
            item.under = under
            items.append(item)
    branch.items = items
    return count


def _is_dead(branch: _Branch) -> bool:
    words = [t.text for t in branch.condition]
    if words in (["if", "0"], ["elif", "0"]):
        return True
    # C++ linkage braces are not C
    return words in (["ifdef", "__cplusplus"], ["if", "defined", "(", "__cplusplus", ")"],
                     ["if", "defined", "__cplusplus"])


def _flat(branch: _Branch):
    for item in branch.items:
        if isinstance(item, _Group):
            for sub in item.branches:
                yield from _flat(sub)
        else:
            yield item


def _is_complete(branch: _Branch) -> bool:
    tokens = list(_flat(branch))
    if not tokens:
        return True
    expected: list[str] = []
    for token in tokens:
        if token.text in _OPEN:
            expected.append(_OPEN[token.text])
        elif token.text in (")", "]", "}"):
            if not expected or expected.pop() != token.text:
                return False
    return not expected and tokens[-1].text in (";", "}")


def _emit(branch: _Branch, k: int, out: list[Token]) -> None:
    for item in branch.items:
        if not isinstance(item, _Group):
            out.append(item)
            continue
        chosen = item.branches
        if item.split:
            # with no #else, "no branch at all" is one more choice
            index = min(k, len(item.branches) - item.has_else)
            chosen = item.branches[index:index + 1]
        for sub in chosen:
            words = " ".join(t.text for t in sub.condition)
            line = sub.condition[0].line if sub.condition else 0
            out.append(Token("cond", "#" + words, line, sub=sub.condition))
            _emit(sub, k, out)


def _macro(words: list[Token]) -> MacroDef | None:
    if len(words) < 2 or words[1].kind != "ident":
        return None
    name, rest = words[1].text, words[2:]
    if not rest or rest[0].text != "(" or rest[0].space_before:
        return MacroDef(name, None, rest)
    params: list[str] = []
    for i, token in enumerate(rest[1:], 1):
        if token.text == ")":
            return MacroDef(name, params, rest[i + 1:])
        if token.kind == "ident":
            params.append(token.text)
        elif token.text == "...":
            params.append("__VA_ARGS__")
    return MacroDef(name, params, [])
