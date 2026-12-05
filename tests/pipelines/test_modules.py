"""The small modules the pipelines needed: from_rounds, entities_and_flag, sync, the two caches."""
import unittest

from tsel import types as t
from tsel.modules.campaign.entities_and_flag import EntitiesAndFlag
from tsel.modules.catalog.sync import Sync
from tsel.modules.code.cached_parser import CachedParser
from tsel.modules.llm.cached_tagger import CachedTagger
from tsel.modules.risk.from_rounds import FromRounds

from .. import fakes
from ..contract.helpers import day, make_run, make_test


def rnd(n, columns, values):
    return t.Round(f"c{n}", day(n), features=t.FeatureTable(columns, list(values), list(values.values())))


class FromRoundsTest(unittest.TestCase):
    def test_one_row_per_test_that_ran_on_main(self):
        a, b = "test/a.c::a", "test/a.c::b"
        rounds = [rnd(2, ["x", "y"], {a: [3.0, 4.0]}), rnd(1, ["x", "old"], {a: [1.0, 9.0], b: [2.0, 9.0]}),
                  t.Round("c3", day(3))]
        runs = [make_run("a", 1), make_run("a", 1, "failed"), make_run("a", 2),
                make_run("b", 2, "failed"), make_run("b", 1, provisional=True), make_run("a", 3)]
        found = FromRounds().build(rounds, runs)
        # the columns of the newest round; one it has and an older round lacks is missing there
        self.assertEqual(found.rows, t.FeatureTable(["x", "y"], [a, a], [[1.0, None], [3.0, 4.0]]))
        self.assertEqual((found.labels, found.weights), ([True, False], [1.0, 1.0]))

    def test_nothing_to_learn_from(self):
        self.assertEqual(FromRounds().build([], []), t.TrainingSet())


class ChangeGateTest(unittest.TestCase):
    def test_no_entity_and_no_flag_against_it(self):
        gate, entity = EntitiesAndFlag(), t.Entity("f", "f", "function", "a.c")
        self.assertTrue(gate.no_functional_change([], None))
        self.assertTrue(gate.no_functional_change([], t.ChangeTags([], True)))
        self.assertFalse(gate.no_functional_change([], t.ChangeTags([], False)))
        self.assertFalse(gate.no_functional_change([entity], t.ChangeTags([], True)))


class Tagger(fakes.FakeTagger):
    def __init__(self):
        self.tests, self.changes = [], 0

    def tag_test(self, test, source, tagset):
        self.tests.append(test.name)
        return t.TestTags([x.name for x in tagset.tags if x.name in source], [t.Tag("new")])

    def tag_change(self, diff, tagset, impact=None):
        self.changes += 1
        return super().tag_change(diff, tagset)


def found(name, digest="1"):
    return t.FoundTest(f"test/a.c::{name}", name, "test/a.c", [name], digest)


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.store, self.tagger = fakes.FakeStore(), Tagger()
        self.store.put_tagset(t.TagSet([t.Tag("uart")]))
        self.sync = Sync(self.store, self.tagger, {"test/a.c": "uart"})

    def test_new_tests_are_added_and_tagged(self):
        change = self.sync.update([found("a")], [])
        entry = self.store.get_test("test/a.c::a")
        self.assertEqual((entry.tags, entry.suggested_tags, entry.active), (["uart"], [t.Tag("new")], True))
        self.assertEqual((change.changed, change.inactive), ([entry], []))

    def test_only_changed_tests_are_tagged_again_and_a_person_wins(self):
        self.store.put_tests([make_test("same", tags=["x"]), make_test("edited", tags=["x"]),
                              make_test("mine", tags=["x"], tagged_by="person"), make_test("gone"),
                              make_test("back", tags=["x"], active=False)])
        before = [found("same"), found("edited"), found("mine"), found("gone")]
        change = self.sync.update([found("same"), found("edited", "2"), found("mine", "2"), found("back")],
                                  before)
        self.assertEqual(self.tagger.tests, ["edited"])
        tags = {x.name: (x.tags, x.active) for x in self.store.tests()}
        self.assertEqual(tags, {"same": (["x"], True), "edited": (["uart"], True), "mine": (["x"], True),
                                "gone": ([], False), "back": (["x"], True)})
        self.assertEqual(change.inactive, ["test/a.c::gone"])
        self.assertEqual(sorted(x.name for x in change.changed), ["back", "edited"])

    def test_without_a_tagger_tests_have_no_tags(self):
        Sync(self.store, None, {}).update([found("a")], [])
        self.assertEqual(self.store.get_test("test/a.c::a").tags, [])


class CachedParserTest(unittest.TestCase):
    def test_a_file_is_parsed_once_per_content_path_and_settings(self):
        calls, cache = [], fakes.FakeStore()

        class Parser(fakes.FakeParser):
            def parse_file(self, path, content, is_test=None):
                calls.append(path)
                return super().parse_file(path, content, is_test)

        cached = CachedParser(Parser(), cache, {"macros": ["T"]})
        first = cached.parse_file("test/a.c", "x")
        self.assertEqual(cached.parse_file("test/a.c", "x"), first)
        self.assertEqual(first, fakes.FakeParser().parse_file("test/a.c", "x"))
        cached.parse_file("test/b.c", "x")
        cached.parse_file("test/a.c", "y")
        CachedParser(Parser(), cache, {"macros": ["U"]}).parse_file("test/a.c", "x")
        self.assertEqual(calls, ["test/a.c", "test/b.c", "test/a.c", "test/a.c"])
        self.assertEqual((cached.name, cached.version), ("fake", "1"))


class CachedTaggerTest(unittest.TestCase):
    def test_the_same_question_is_asked_once(self):
        inner, store = Tagger(), fakes.FakeStore()
        cached = CachedTagger(inner, store, {"model": "q"})
        tags, diff = t.TagSet([t.Tag("uart")]), t.Diff("a", "b", [t.FileDiff("a.c", "modified", patch="+x")])
        self.assertEqual(cached.tag_change(diff, tags), cached.tag_change(diff, tags))
        cached.tag_change(diff, t.TagSet([t.Tag("can")]))
        self.assertEqual(inner.changes, 2)
        one = cached.tag_test(make_test("a"), "uart", tags)
        self.assertEqual(cached.tag_test(make_test("a"), "uart", tags), one)
        self.assertEqual(inner.tests, ["a"])


if __name__ == "__main__":
    unittest.main()
