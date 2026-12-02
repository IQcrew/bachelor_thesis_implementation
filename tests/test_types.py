import json
import unittest
from datetime import datetime, timezone

from tsel import types as t
from tsel.hashing import cache_key, content_hash
from tsel.serialize import from_dict, to_dict

WHEN = datetime(2025, 3, 14, 10, 22, tzinfo=timezone.utc)


class SerialisationTest(unittest.TestCase):
    def round_trip(self, obj):
        data = json.loads(json.dumps(to_dict(obj)))
        self.assertEqual(from_dict(type(obj), data), obj)
        return data

    def test_run(self):
        run = t.TestRun("a.c::x", "abc", WHEN, "failed", 1.5, "imported")
        data = self.round_trip(run)
        self.assertEqual(data["date"], "2025-03-14T10:22:00Z")
        self.assertEqual(data["schema_version"], t.SCHEMA_VERSION)
        self.assertFalse(data["selected_by_tool"])
        self.assertFalse(data["provisional"])
        self.assertFalse(data["full_run"])

    def test_nested_round(self):
        rnd = t.Round(
            commit="abc", date=WHEN, budget_s=900.0,
            changed=[t.Entity("f(void)", "f", "function", "a.c", "0a")],
            change_tags=t.ChangeTags(["timer"], False),
            features=t.FeatureTable(["x"], ["a.c::x"], [[None]]),
            risks={"a.c::x": 0.5},
            campaign=t.Campaign([t.CampaignItem("a.c::x", 0.5, 2.0, 0.25)], 900.0),
            model_version="0001", theta_lo=0.01, theta_hi=0.8,
            modules={"store": "local_files@1"})
        self.round_trip(rnd)

    def test_optional_none(self):
        self.round_trip(t.Round("abc", WHEN))

    def test_missing_schema_version_is_accepted(self):
        run = from_dict(t.TestRun, {"test": "a", "commit": "c", "date": "2025-03-14T10:22:00Z",
                                      "outcome": "passed"})
        self.assertEqual(run.date, WHEN)
        self.assertEqual(run.schema_version, t.SCHEMA_VERSION)

    def test_bad_data_is_refused(self):
        cases = {
            "newer schema": (t.State, {"schema_version": t.SCHEMA_VERSION + 1}),
            "unknown field": (t.State, {"curent_model": "1"}),
            "missing field": (t.TestRun, {"test": "a"}),
            "wrong type": (t.TagSet, {"tags": "timer"}),
        }
        for name, (cls, data) in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                from_dict(cls, data)

    def test_bad_run_is_refused(self):
        with self.assertRaises(ValueError):
            t.TestRun("a", "c", WHEN, "ok")
        with self.assertRaises(ValueError):
            t.TestRun("a", "c", datetime(2025, 1, 1), "passed")

    def test_cache_key(self):
        digest = content_hash(b"int x;")
        key = cache_key(digest, "1", {"a": 1, "b": 2})
        self.assertEqual(key, cache_key(content_hash(b"int x;"), "1", {"b": 2, "a": 1}))
        self.assertNotEqual(key, cache_key(digest, "2", {"a": 1, "b": 2}))
        self.assertNotEqual(key, cache_key(digest, "1", {"a": 2, "b": 2}))
