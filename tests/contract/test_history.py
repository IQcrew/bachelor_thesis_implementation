import unittest

from tsel import types as t

from .. import fakes
from .helpers import day, make_run, plain


class HistoryContract:
    """make(records) returns a source that holds these commits."""

    def test_commits_with_their_runs(self):
        records = [
            t.CommitRecord("c1", day(1), True, [make_run("x", 1, full_run=True),
                                                make_run("y", 1, "failed", full_run=True)]),
            t.CommitRecord("c2", day(2), False, []),          # in the history, nothing ran
        ]
        found = [plain(self, r) for r in self.make(records).commits()]
        self.assertEqual(found, records)

    def test_empty(self):
        self.assertEqual(list(self.make([]).commits()), [])


class FakeHistoryTest(HistoryContract, unittest.TestCase):
    def make(self, records):
        return fakes.FakeHistory(records)
