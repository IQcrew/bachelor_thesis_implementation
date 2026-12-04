"""The changed lines of a unified diff, leaving out those that are only comment or blank.

Judged line by line: a line inside a block comment that does not start with "*" is taken for code.
"""
import re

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
