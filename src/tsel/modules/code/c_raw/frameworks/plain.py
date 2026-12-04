"""Plain functions: every function of a test file whose name matches the pattern is a test case,
except main, Unity's setUp and tearDown hooks and support functions: those that another function of the file, other than main, uses.
A program that has nothing but main is one test. Only for files known to be tests, and only
where no framework found a test."""
from fnmatch import fnmatchcase

from .base import Adapter, Case, Unit

# main and the functions a framework calls around each test
_NEVER = {"main", "setUp", "tearDown", "suiteSetUp", "suiteTearDown"}


class Plain(Adapter):
    name = "plain"

    def __init__(self, pattern="*", folders=()):
        self.pattern = pattern
        self.folders = tuple(f.rstrip("/") + "/" for f in folders)

    def cases(self, unit: Unit) -> list[Case]:
        if self.folders and not unit.path.startswith(self.folders):
            return []
        functions = [d for d in unit.decls if d.what == "function"]
        names = [d.name for d in functions]
        support = {t.text for d in functions if d.name != "main" for t in d.code
                   if t.kind == "ident" and t.text != d.name}
        found = [n for n in names
                 if n not in _NEVER and n not in support and fnmatchcase(n, self.pattern)]
        if not found and names == ["main"]:
            found = ["main"]
        return [Case(n, n) for n in found]
