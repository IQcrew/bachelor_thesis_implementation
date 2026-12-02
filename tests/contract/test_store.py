"""CatalogStore, RunStore, RoundStore, ModelStore, CacheStore, StateStore.

Each has its own contract; an adapter runs the ones it implements. make() returns an empty store.
"""
import unittest

from tsel import types as t
from tsel.ports.store import StoreError

from .. import fakes
from .helpers import day, make_run, make_test, plain


class CatalogStoreContract:
    def test_empty_catalog(self):
        store = self.make()
        self.assertEqual((store.tests(), store.tagset(), store.get_test("x")), ([], t.TagSet(), None))

    def test_catalog_is_upserted_and_sorted(self):
        store = self.make()
        person = make_test("b", tags=["uart"], tagged_by="person", description="čau: [x]")
        store.put_tests([person, make_test("c")])
        store.put_tests([make_test("a"), make_test("c", active=False)])
        found = store.tests()
        self.assertEqual([x.name for x in found], ["a", "b", "c"])
        self.assertEqual(found[1], person)          # writing other entries never deletes it
        self.assertEqual([x.name for x in store.tests(active_only=True)], ["a", "b"])
        self.assertEqual(store.get_test(person.id), person)

    def test_mark_inactive(self):
        store = self.make()
        a, b = make_test("a", tags=["can"], tagged_by="person"), make_test("b")
        store.put_tests([a, b])
        store.mark_inactive([a.id])
        self.assertEqual(store.get_test(a.id), make_test("a", tags=["can"], tagged_by="person", active=False))
        self.assertTrue(store.get_test(b.id).active)
        with self.assertRaises(StoreError):
            store.mark_inactive([b.id, "no such test"])
        self.assertTrue(store.get_test(b.id).active)          # nothing is changed then

    def test_tagset(self):
        store = self.make()
        tagset = t.TagSet([t.Tag("timer", "timers: PWM, delays"), t.Tag("can", "CAN bus")])
        store.put_tagset(tagset)
        self.assertEqual(store.tagset(), tagset)


class RunStoreContract:
    def test_runs_are_appended_and_ordered_by_date(self):
        store = self.make()
        self.assertEqual(store.runs(), [])
        store.add_runs([make_run("x", 2, "failed", full_run=True)])
        store.add_runs([make_run("x", 1), make_run("y", 2)])
        found = [plain(self, r) for r in store.runs()]
        self.assertEqual([(r.commit, r.test[-1], r.full_run) for r in found],
                         [("c1", "x", False), ("c2", "x", True), ("c2", "y", False)])

    def test_time_limits_are_strict(self):
        store = self.make()
        store.add_runs([make_run("x", n) for n in (1, 2, 3)])

        def commits(**kw):
            return [r.commit for r in store.runs(**kw)]

        self.assertEqual(commits(before=day(2)), ["c1"])
        self.assertEqual(commits(before=day(1)), [])
        self.assertEqual(commits(after=day(2)), ["c3"])
        self.assertEqual(commits(after=day(1), before=day(3)), ["c2"])

    def test_naive_time_is_refused(self):
        store = self.make()
        for name in ("before", "after"):
            with self.assertRaises(ValueError):
                store.runs(**{name: day(1).replace(tzinfo=None)})

    def test_run_filters(self):
        store = self.make()
        store.add_runs([make_run("x", 1), make_run("x", 2, selected_by_tool=True),
                        make_run("x", 3, provisional=True), make_run("y", 4)])

        def commits(**kw):
            return [r.commit for r in store.runs(**kw)]

        self.assertEqual(commits(), ["c1", "c2", "c4"])                  # merged only by default
        self.assertEqual(commits(provisional=True), ["c3"])
        self.assertEqual(commits(provisional=None), ["c1", "c2", "c3", "c4"])
        self.assertEqual(commits(selected_by_tool=False), ["c1", "c4"])
        self.assertEqual(commits(selected_by_tool=True), ["c2"])
        self.assertEqual(commits(test="test/a.c::x"), ["c1", "c2"])
        self.assertEqual(commits(commit="c4"), ["c4"])
        self.assertEqual(commits(commit="c3"), [])
        self.assertEqual(commits(test="test/a.c::x", before=day(4), selected_by_tool=False), ["c1"])


class RoundStoreContract:
    def test_rounds(self):
        store = self.make()
        self.assertEqual((store.rounds(), store.get_round("abc")), ([], None))
        late = t.Round("bbb", day(2))
        early = t.Round("aaa", day(1), risks={"x": 0.1}, features=t.FeatureTable(["c"], ["x"], [[None]]))
        store.put_round(late)
        store.put_round(early)
        self.assertEqual(store.get_round("aaa"), early)
        self.assertEqual(store.rounds(), [early, late])
        again = t.Round("aaa", day(1), budget_s=5.0)
        store.put_round(again)
        self.assertEqual(store.rounds(), [again, late])


class ModelStoreContract:
    META = t.ModelMeta("xgboost", "1", "abc", ["x", "y"], "default")

    def test_no_model(self):
        store = self.make()
        self.assertEqual((store.versions(), store.latest()), ([], None))
        self.assertEqual((store.get_model("0001"), store.meta("0001")), (None, None))

    def test_models_are_new_versions(self):
        store = self.make()
        first = store.put_model(b"one\r\n\x00", self.META)
        other = t.ModelMeta("logreg", "2", None, [], "short")
        second = store.put_model(b"two", other)
        self.assertNotEqual(first, second)
        self.assertEqual((store.get_model(first), store.get_model(second)), (b"one\r\n\x00", b"two"))
        self.assertEqual((store.meta(first), store.meta(second)), (self.META, other))
        self.assertEqual((store.versions(), store.latest()), ([first, second], second))


class CacheStoreContract:
    def test_cache_is_immutable(self):
        store = self.make()
        key = "ab/../c:?*"                 # any text is a key
        self.assertIsNone(store.get(key))
        store.put(key, b"first")
        store.put(key, b"second")
        self.assertEqual(store.get(key), b"first")
        self.assertIsNone(store.get("other"))


class StateStoreContract:
    def test_state(self):
        store = self.make()
        self.assertEqual(store.state(), t.State())
        state = t.State("abc", "0002")
        store.set_state(state)
        self.assertEqual(store.state(), state)


class AllStoreContracts(CatalogStoreContract, RunStoreContract, RoundStoreContract,
                        ModelStoreContract, CacheStoreContract, StateStoreContract):
    pass


class FakeStoreTest(AllStoreContracts, unittest.TestCase):
    def make(self):
        return fakes.FakeStore()
