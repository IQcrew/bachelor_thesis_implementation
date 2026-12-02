"""File patterns of workspace.toml: relative paths with /, case-sensitive.

"**/" is any number of folders (also none), "**" anything, "*" and "?" stay inside a name.
"""
import re

_TOKENS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


def matcher(patterns: list[str]):
    """A function path -> True if any pattern matches."""
    regexes = []
    for pattern in patterns:
        parts = re.split(r"(\*\*/|\*\*|\*|\?)", pattern)
        regexes.append(re.compile("".join(_TOKENS.get(p, re.escape(p)) for p in parts)))
    return lambda path: any(r.fullmatch(path) for r in regexes)
