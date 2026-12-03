"""Contracts of the interfaces that only have fakes so far.

A new implementation adds a subclass that overrides make().
"""
import tempfile
import unittest
from pathlib import Path

from tsel import registry
from tsel import types as t

from .. import fakes
from ..llm.fake_client import ScriptedClient
from .helpers import day, make_run, make_test, plain

TAGS = t.TagSet([t.Tag("timer", "timers"), t.Tag("uart", "serial")])
ROWS = t.FeatureTable(["changed"], ["a", "b"], [[1.0], [None]])
DIFF = t.Diff("x", "y", [t.FileDiff("a.c", "modified", hunks=[t.Hunk(1, 1, 1, 1)])])
CONTEXT = t.ChangeContext("x", t.CommitInfo("y", ["x"], day(1)), DIFF,
                          runs=[make_run("one", 0)], commits=["x", "y"])
ONE, TWO = make_test("one"), make_test("two")


def in_unit_range(case, risks, tests):
    case.assertEqual(set(risks), set(tests))
    case.assertTrue(all(0 <= r <= 1 for r in risks.values()))


class CodeContract(unittest.TestCase):
    def make(self):
        return fakes.FakeParser(), fakes.FakeIndexer(), fakes.FakeLocator()

    def test_parse_index_locate(self):
        parser, indexer, locator = self.make()
        code = "int f(void) { return 1; }\n"
        facts = plain(self, parser.parse_file("a.c", code))
        self.assertEqual(facts.path, "a.c")
        self.assertEqual(parser.parse_file("a.c", code), facts)             # pure
        test = parser.parse_file("test/t.c", "void test_f(void) { f(); }\n")
        index = plain(self, indexer.build_index([facts, test]))
        known = {e.name for e in index.entities}
        self.assertLessEqual(set(index.test_map), known)
        new = [parser.parse_file("a.c", "int f(void) { return 2; }\n")]
        self.assertEqual(locator.changed_entities([facts], [facts], t.Diff("x", "x")), [])
        changed = locator.changed_entities([facts], new, DIFF)
        self.assertTrue(changed)
        self.assertTrue(all(e.file == "a.c" for e in changed))


class RealCodeContract(CodeContract):
    def make(self):
        return (registry.create("parser", "c_raw"), registry.create("indexer", "graph"),
                registry.create("locator", "by_hash"))


class LlmContract(unittest.TestCase):
    def client(self):
        return fakes.FakeLlm()

    def tagger(self):
        return fakes.FakeTagger()

    def test_client_answers_with_text(self):
        self.assertIsInstance(self.client().complete("say ok"), str)

    def test_tags_come_from_the_tag_set(self):
        tagger, names = self.tagger(), {"timer", "uart"}
        self.assertLessEqual(set(plain(self, tagger.tag_change(DIFF, TAGS)).tags), names)
        self.assertLessEqual(set(plain(self, tagger.tag_test(ONE, "uart_send();", TAGS)).tags), names)

    def test_drafter(self):
        drafted = plain(self, fakes.FakeDrafter().draft_tagset([t.SourceFile("a.c", "", "")]))
        self.assertTrue(all(tag.name for tag in drafted.tags))

    def test_rater(self):
        self.assertTrue(0 <= fakes.FakeRater().rate(DIFF, ONE, "f();") <= 1)


class RealTaggerContract(LlmContract):
    def tagger(self):
        answer = '{"tags": ["uart", "made_up"], "no_functional_change": false}'
        return registry.create("tagger", "llm_tagger", ScriptedClient(*[answer] * 6))


class CatalogUpdaterContract(unittest.TestCase):
    def test_new_changed_and_missing_tests(self):
        store = fakes.FakeStore()
        updater = fakes.FakeCatalogUpdater(store)
        old = [t.FoundTest("f::a", "a", "f", [], "1"), t.FoundTest("f::b", "b", "f", [], "1")]
        plain(self, updater.update(old, []))
        change = plain(self, updater.update([t.FoundTest("f::a", "a", "f", [], "2")], old))
        self.assertEqual([x.id for x in change.changed], ["f::a"])
        self.assertEqual(change.inactive, ["f::b"])
        self.assertEqual([x.id for x in store.tests(active_only=True)], ["f::a"])


class FeatureContract(unittest.TestCase):
    def test_one_row_per_test(self):
        plain(self, CONTEXT)
        table = plain(self, fakes.FakeFeatures().compute(CONTEXT, [ONE, TWO]))
        self.assertEqual(table.tests, [ONE.id, TWO.id])
        self.assertTrue(all(len(row) == len(table.columns) for row in table.values))

    def test_join(self):
        other = t.FeatureTable(["z"], ["a", "b"], [[2.0], [3.0]])
        table = fakes.FakeInputBuilder().join([ROWS, other])
        self.assertEqual((table.columns, table.tests), (["changed", "z"], ["a", "b"]))
        self.assertEqual(table.values, [[1.0, 2.0], [None, 3.0]])

    def test_durations_for_every_test(self):
        found = fakes.FakeDurations().durations([ONE.id, TWO.id], [make_run("one", 1)])
        self.assertEqual(set(found), {ONE.id, TWO.id})
        self.assertTrue(all(d > 0 for d in found.values()))


class RiskContract(unittest.TestCase):
    def test_gate_splits_all_tests(self):
        with_history, without = fakes.FakeHistoryGate().split([ONE.id, TWO.id], [make_run("one", 1)])
        self.assertEqual((with_history, without), ([ONE.id], [TWO.id]))

    def test_merger(self):
        self.assertEqual(fakes.FakeMerger().merge({"a": 0.1}, {"b": 0.2}), {"a": 0.1, "b": 0.2})

    def test_train_then_predict(self):
        model = fakes.FakeRisk()
        self.assertTrue(all(isinstance(n, str) for n in model.feature_names))
        blob = model.train(ROWS, [True, False], [1.0, 2.0])
        self.assertIsInstance(blob, bytes)
        for trained in (blob, model.train(ROWS, [True, False], [1.0, 1.0], blob)):
            in_unit_range(self, model.predict(trained, ROWS), ROWS.tests)

    def test_cold_start(self):
        in_unit_range(self, fakes.FakeColdStart().risk(ROWS), ROWS.tests)

    def test_training_set(self):
        rnd = t.Round("c1", day(1), features=t.FeatureTable(["x"], [ONE.id, TWO.id], [[1.0], [2.0]]))
        runs = [make_run("one", 1, "failed")]               # two did not run: no label
        found = plain(self, fakes.FakeTrainingSet().build([rnd], runs))
        self.assertEqual((found.rows.tests, found.labels), ([ONE.id], [True]))
        self.assertEqual(len(found.weights), 1)


class CampaignContract(unittest.TestCase):
    def test_change_gate(self):
        gate, changed = fakes.FakeChangeGate(), [t.Entity("f", "f", "function", "a.c")]
        self.assertTrue(gate.no_functional_change([], None))
        self.assertTrue(gate.no_functional_change([], t.ChangeTags([], True)))
        self.assertFalse(gate.no_functional_change([], t.ChangeTags([], False)))
        self.assertFalse(gate.no_functional_change(changed, t.ChangeTags([], True)))

    def test_thresholds_budget_and_order(self):
        risks = {"likely": 0.9, "good": 0.5, "big": 0.4, "unlikely": 0.001}
        durations = {"likely": 50.0, "good": 1.0, "big": 100.0, "unlikely": 1.0}
        settings = t.CampaignSettings(theta_lo=0.01, theta_hi=0.8)
        campaign = plain(self, fakes.FakeCampaign().build(risks, durations, 10.0, settings))
        chosen = [item.test for item in campaign.items]
        self.assertIn("likely", chosen)          # at or above theta_hi: whatever the time
        self.assertNotIn("big", chosen)          # does not fit
        self.assertNotIn("unlikely", chosen)     # below theta_lo
        efficiency = [item.efficiency for item in campaign.items]
        self.assertEqual(efficiency, sorted(efficiency, reverse=True))
        self.assertEqual(campaign.budget_s, 10.0)


class EvaluationContract(unittest.TestCase):
    def test_metrics(self):
        campaign = t.Campaign([t.CampaignItem(ONE.id, 0.5, 1.0, 0.5)], 5.0)
        outcomes = [make_run("one", 1, "failed"), make_run("two", 1, "failed")]
        found = plain(self, fakes.FakeEvaluator().evaluate(campaign, outcomes))
        self.assertEqual((found.caught, found.missed, found.recall, found.precision), (1, 1, 0.5, 1.0))

    def test_baseline_keeps_to_the_budget(self):
        durations = {ONE.id: 4.0, TWO.id: 8.0}
        campaign = plain(self, fakes.FakeBaseline().choose(CONTEXT, [ONE, TWO], durations, 5.0))
        self.assertEqual([item.test for item in campaign.items], [ONE.id])

    def test_report_writes_into_the_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "reports"
            fakes.FakeReport().write([t.Metrics(1, 0)], folder)
            self.assertTrue(any(folder.iterdir()))
