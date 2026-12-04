import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tsel import types as t
from tsel.times import format_time
from tsel.modules.history.history_json import HistoryJson
from tsel.ports.history import HistoryError

from .contract.test_history import HistoryContract

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "history"


def write(case, text):
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    path = Path(tmp.name) / "history.json"
    path.write_text(text, encoding="utf-8")
    return path


class HistoryJsonContractTest(HistoryContract, unittest.TestCase):
    def make(self, records):
        commits = [{
            "sha": r.commit, "parent": "p", "date": format_time(r.date), "full_run": r.full_run,
            "runs": [{"test": x.test, "outcome": x.outcome, "duration_s": x.duration_s} for x in r.runs],
        } for r in records]
        # commit, date and full_run of a run come from its commit entry
        return HistoryJson(write(self, json.dumps({"commits": commits})))


class HistoryJsonTest(unittest.TestCase):
    def test_optional_fields(self):
        path = write(self, json.dumps({"commits": [{
            "sha": "abc", "date": "2025-03-14T11:22:00+01:00",
            "runs": [{"test": "a.c::x", "outcome": "failed"}]}]}))
        (record,) = HistoryJson(path).commits()
        when = datetime(2025, 3, 14, 10, 22, tzinfo=timezone.utc)
        self.assertEqual(record, t.CommitRecord(
            "abc", when, False, [t.TestRun("a.c::x", "abc", when, "failed", None, "imported")]))

    def test_bad_files_are_refused(self):
        entry = {"sha": "abc", "date": "2025-03-14T10:22:00Z", "runs": []}
        cases = {
            "not json": "{",
            "no commits": "{}",
            "no date": json.dumps({"commits": [{"sha": "abc", "runs": []}]}),
            "bad outcome": json.dumps({"commits": [dict(entry, runs=[{"test": "x", "outcome": "ok"}])]}),
            "time without zone": json.dumps({"commits": [dict(entry, date="2025-03-14T10:22:00")]}),
            "commit twice": json.dumps({"commits": [entry, entry]}),
        }
        for name, text in cases.items():
            with self.subTest(name), self.assertRaises(HistoryError):
                HistoryJson(write(self, text))


class HistoryMissingFileTest(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(HistoryError):
            HistoryJson("no/such/history.json")


class ExampleHistoryTest(unittest.TestCase):
    def check(self, name, commits, runs, failures):
        path = EXAMPLES / f"{name}.history.json"
        if not path.exists():
            self.skipTest(f"{path} not present")
        history = HistoryJson(path)
        records = list(history.commits())
        found = [r for record in records for r in record.runs]
        self.assertEqual((len(records), len(found), sum(r.outcome == "failed" for r in found)),
                         (commits, runs, failures))
        self.assertTrue(all(r.source == "imported" and not r.selected_by_tool and not r.provisional
                            for r in found))
        self.assertTrue(all(r.full_run == record.full_run for record in records for r in record.runs))
        self.assertTrue(all("::" in r.test and r.duration_s is not None for r in found))

    def test_rtdrive(self):
        self.check("rtdrive", 801, 100930, 1214)

    def test_cjson(self):
        self.check("cjson", 1279, 141112, 1314)
