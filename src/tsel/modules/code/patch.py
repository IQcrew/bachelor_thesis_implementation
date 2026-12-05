"""The changed lines of a unified diff, leaving out those that are only comment or blank.

Judged line by line: a line inside a block comment that does not start with "*" is taken for code.

A group of removed and added lines that lex to the same tokens is cosmetic: it differs only in
whitespace, comments or redundant parentheses around a whole expression.
"""
import re

from .c_raw.lexer import lex

INLINE = re.compile(r"/\*.*?\*/")


def is_comment(line: str) -> bool:
    """True for a blank line and for a line that holds only a comment."""
    text = INLINE.sub("", line).strip()
    if not text or text.startswith("//"):
        return True
    if text.startswith("/*"):                    # opens a comment that goes on
        return "*/" not in text
    if text.endswith("*/") and "/*" not in text:  # closes one
        return text.split("*/")[0].strip() in ("", "*") or text.startswith("* ")
    # " * text" inside a block comment; "* p = 0;" is code
    return text == "*" or (text.startswith("* ") and not re.search(r"[;={}]", text))


def _split(patch: str):
    """(line, True if it is a changed line of a hunk); file headers are never changed lines."""
    inside = False
    for line in patch.split("\n"):
        if line.startswith("diff --git"):
            inside = False
        elif line.startswith("@@"):
            inside = True
        yield line, inside and line[:1] in ("+", "-")


def changed_lines(patch: str) -> tuple[list[str], list[str]]:
    """(removed, added) lines of code, without their sign."""
    removed, added = [], []
    for line, changed in _split(patch):
        if changed and not is_comment(line[1:]):
            (removed if line[0] == "-" else added).append(line[1:])
    return removed, added


def without_comment_lines(patch: str) -> str:
    """The patch without the changed lines that are only comment or blank."""
    return "\n".join(line for line, changed in _split(patch) if not (changed and is_comment(line[1:])))


# A "(" that opens a parenthesis around a whole expression: after one of these, and closed
# before one of the closers. "(a + b) * c", casts and calls are not wrapped this way.
_WRAP_BEFORE = {"=", "return", "(", ",", "?", ":", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="}
_WRAP_AFTER = {";", ")", ","}


def _tokens(lines: list[str]) -> list[tuple[str, str]]:
    """The tokens of the lines, comments and whitespace gone, redundant parentheses removed."""
    tokens = []
    for token in lex("\n".join(lines))[0]:
        tokens.append((token.kind, token.text))
        tokens.extend((sub.kind, sub.text) for sub in token.sub or [])      # the rest of a #define
    changed = True
    while changed:
        changed = False
        stack = []
        for i, (_, text) in enumerate(tokens):
            if text == "(":
                stack.append(i)
            elif text == ")" and stack:
                start = stack.pop()
                before = tokens[start - 1][1] if start else ";"
                after = tokens[i + 1][1] if i + 1 < len(tokens) else ";"
                if before in _WRAP_BEFORE and after in _WRAP_AFTER and (before != "(" or after == ")"):
                    del tokens[i], tokens[start]
                    changed = True
                    break
    return tokens


def without_cosmetic_groups(patch: str) -> str:
    """The patch without the groups of changed lines whose removed and added lines have the same
    tokens (see above). Lines of other kinds of files are not meant for this."""
    out, removed, added = [], [], []

    def flush():
        if (removed or added) and _tokens([l[1:] for l in removed]) == _tokens([l[1:] for l in added]):
            pass
        else:
            out.extend(removed + added)
        removed.clear()
        added.clear()

    for line, changed in _split(patch):
        if changed:
            (removed if line[0] == "-" else added).append(line)
        else:
            flush()
            out.append(line)
    flush()
    return _without_empty_hunks(out)


def _without_empty_hunks(lines: list[str]) -> str:
    """The lines of a patch without the hunks that no longer hold a changed line."""
    kept, hunk = [], []

    def close():
        if any(line[:1] in ("+", "-") for line in hunk[1:]):
            kept.extend(hunk)
        hunk.clear()

    for line in lines:
        if line.startswith(("@@", "diff --git")):
            close()
        if line.startswith("@@") or hunk:
            hunk.append(line)
        else:
            kept.append(line)
    close()
    return "\n".join(kept)
