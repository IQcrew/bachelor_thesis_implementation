import json
from datetime import datetime, timedelta, timezone

from tsel import types as t
from tsel.serialize import from_dict, to_dict

T0 = datetime(2025, 3, 1, tzinfo=timezone.utc)


def day(n):
    return T0 + timedelta(days=n)


def plain(case, obj):
    """The value survives JSON, so it can cross an interface."""
    case.assertEqual(from_dict(type(obj), json.loads(json.dumps(to_dict(obj)))), obj)
    return obj


def make_test(name, **kw):
    return t.TestCase(f"test/a.c::{name}", name, "test/a.c", **kw)


def make_run(name, n, outcome="passed", **kw):
    return t.TestRun(f"test/a.c::{name}", f"c{n}", day(n), outcome, 1.0, "imported", **kw)
