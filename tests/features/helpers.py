from tsel import types as t

from ..contract.helpers import day

A, B, C = "test/a.c::one", "test/a.c::two", "test/a.c::three"


def case(test, **kw):
    file, name = test.split("::")
    return t.TestCase(test, name, file, **kw)


def run(test, n, outcome="passed", duration=1.0, **kw):
    return t.TestRun(test, f"c{n}", day(n), outcome, duration, **kw)


def context(n=100, runs=(), commits=None, **kw):
    """A change committed on day n as commit c<n>; commit c<i> was on day i."""
    commits = [f"c{i}" for i in range(n + 1)] if commits is None else commits
    return t.ChangeContext(f"c{n - 1}", t.CommitInfo(f"c{n}", [f"c{n - 1}"], day(n)),
                           t.Diff(f"c{n - 1}", f"c{n}"), runs=list(runs), commits=commits, **kw)


def row(table, test):
    return dict(zip(table.columns, table.values[table.tests.index(test)]))
