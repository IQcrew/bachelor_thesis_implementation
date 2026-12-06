"""The pipelines with fake modules: what is recorded, and when."""
import unittest

from tsel import types as t
from tsel.modules.catalog.sync import Sync
from tsel.modules.features.input_transform import NoTransform
from tsel.ports.store import StoreError
from tsel.pipelines.add_tests import add_tests
from tsel.pipelines.import_history import import_history
from tsel.pipelines.replay import replay
from tsel.pipelines.select import select
from tsel.pipelines.tools import DefaultModel, Tools
from tsel.pipelines.train import train
from tsel.pipelines.update_after_merge import update

from .. import fakes
from ..contract.helpers import day

A, B = "test/a.c::all", "test/b.c::all"
FILES = [{"a.c": "1", "test/a.c": "a"},
         {"a.c": "2", "test/a.c": "a"},
         {"a.c": "2", "test/a.c": "a", "test/b.c": "b"},
         {"a.c": "3", "test/a.c": "a", "test/b.c": "b"}]


class Snapshots(fakes.Fake):
    def __init__(self):
        self.runs = []

    def start(self, command, info=None):
        steps = []
        self.runs.append((command, steps))

        class Run:
            def step(self, name, value):
                steps.append(name)
                return value

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        return Run()


class Vcs(fakes.FakeVcs):
    side = ()

    def is_on_main(self, commit):
        return commit not in self.side


def make_vcs(files=FILES):
    return Vcs([(f"c{i}", day(i), content) for i, content in enumerate(files)])


def make_tools(vcs=None):
    store = fakes.FakeStore()
    return Tools(
        vcs=vcs or make_vcs(), parser=fakes.FakeParser(), indexer=fakes.FakeIndexer(),
        locator=fakes.FakeLocator(), tagger=None, features=[fakes.FakeFeatures()],
        input_builder=fakes.FakeInputBuilder(), input_transform=NoTransform(),
        transform_by_name=lambda name: NoTransform(), durations=fakes.FakeDurations(),
        history_gate=fakes.FakeHistoryGate(), risk=fakes.FakeRisk(),
        risk_by_name=lambda name: fakes.FakeRisk(), cold_start=fakes.FakeColdStart(),
        risk_merger=fakes.FakeMerger(), change_gate=fakes.FakeChangeGate(),
        campaign=fakes.FakeCampaign(), training_set=fakes.FakeTrainingSet(), store=store,
        snapshots=Snapshots(), updater=lambda sources: Sync(store, None, sources),
        settings=t.CampaignSettings(0.01, 0.8), history_variant="default", main_branch="c3")


def results(*runs, full_run=False):
    return t.CommitRecord("", day(0), full_run, [t.TestRun(test, "", day(0), outcome, 2.0)
                                                 for test, outcome in runs])


class Recording(fakes.FakeRisk):
    def __init__(self):
        self.rows = []

    def predict(self, model, rows):
        self.rows.append(rows)
        return super().predict(model, rows)


class DefaultModelTest(unittest.TestCase):
    def setUp(self):
        self.tools, self.risk = make_tools(), Recording()
        self.tools.risk_by_name = lambda name: self.risk
        meta = t.ModelMeta("fake", "1", features=["failure_rate_last_20", "changed", "absent", "fixed_score"])
        self.tools.default_model = DefaultModel(b"0.7", meta)

    def test_scores_all_tests_while_there_is_no_own_model(self):
        rnd = select(self.tools, "c1", "c2", budget_s=10)
        self.assertEqual((rnd.risks, rnd.model_version), ({A: 0.7, B: 0.7}, "default"))
        rows, = self.risk.rows
        self.assertEqual(rows.columns, self.tools.default_model.meta.features)
        self.assertEqual(rows.values, [[None, 1.0, None, 0.5]] * 2)

    def test_off_gives_the_fixed_score(self):
        self.tools.default_model = None
        rnd = select(self.tools, "c1", "c2", budget_s=10)
        self.assertEqual((rnd.risks, rnd.model_version), ({A: 0.5, B: 0.5}, None))

    def test_stays_until_the_history_has_min_failures(self):
        self.tools.history_gate = fakes.FakeHistoryGate(min_failures=2)
        update(self.tools, "c1", results((A, "failed")))
        self.assertIsNotNone(self.tools.store.state().current_model)
        self.assertEqual(select(self.tools, "c1", "c2", budget_s=10).model_version, "default")
        update(self.tools, "c2", results((A, "failed")))
        rnd = select(self.tools, "c2", "c3", budget_s=10)
        self.assertEqual(rnd.model_version, self.tools.store.state().current_model)

    def test_an_own_model_replaces_it(self):
        update(self.tools, "c1", results((A, "failed")))
        rnd = select(self.tools, "c1", "c2", budget_s=10)
        self.assertEqual(rnd.model_version, self.tools.store.state().current_model)
        self.assertEqual(rnd.risks, {A: 1.0, B: 0.5})


class LlmModeTest(unittest.TestCase):
    """One workspace is either with or without the language model."""

    def used_with_tagger(self):
        tools = make_tools()
        select(tools, "c0", "c1", budget_s=10)
        rnd = tools.store.get_round("c1")
        rnd.modules["Tagger"] = "fake@1"
        tools.store.put_round(rnd)
        return tools

    def test_rounds_of_the_other_mode_stop_select_and_train(self):
        tools = self.used_with_tagger()
        with self.assertRaisesRegex(StoreError, r"\[llm\] enabled is false"):
            select(tools, "c1", "c2", budget_s=10)
        update(tools, "c1", results((A, "failed")), training=False)
        with self.assertRaisesRegex(StoreError, "new workspace"):
            train(tools)

    def test_the_same_mode_goes_on(self):
        tools = make_tools()
        select(tools, "c0", "c1", budget_s=10)
        select(tools, "c1", "c2", budget_s=10)
        update(tools, "c1", results((A, "failed")))

    def test_a_model_with_tag_columns_is_not_used_without_the_llm(self):
        tools = make_tools()
        tools.llm_on = False
        update(tools, "c1", results((A, "failed")))
        version = tools.store.state().current_model
        tools.store.put_model(b"0.7", t.ModelMeta("fake", "1", features=["changed", "relevance"]))
        tools.store.set_state(t.State(None, tools.store.latest()))
        with self.assertRaisesRegex(StoreError, "reads tag columns"):
            select(tools, "c1", "c2", budget_s=10)
        self.assertIsNotNone(version)


class SelectTest(unittest.TestCase):
    def test_without_history_or_model_every_test_gets_the_fixed_score(self):
        tools = make_tools()
        rnd = select(tools, "c0", "c1", budget_s=10)
        self.assertEqual((rnd.commit, rnd.risks, rnd.model_version, rnd.recall), ("c1", {A: 0.5}, None, False))
        self.assertEqual(rnd.features.columns, ["changed", "fixed_score"])
        self.assertEqual(rnd.features.values, [[1.0, 0.5]])
        self.assertEqual([i.test for i in rnd.campaign.items], [A])
        self.assertEqual((rnd.theta_lo, rnd.theta_hi, rnd.budget_s), (0.01, 0.8, 10))
        self.assertEqual(rnd.modules["CampaignBuilder"], "fake@1")
        self.assertEqual(tools.store.get_round("c1"), rnd)

    def test_a_select_writes_no_runs_catalog_or_state(self):
        tools = make_tools()
        select(tools, "c1", "c2", budget_s=10)
        self.assertEqual((tools.store.runs(), tools.store.tests(), tools.store.state()), ([], [], t.State()))

    def test_a_test_new_in_the_change_is_a_candidate(self):
        self.assertEqual(list(select(make_tools(), "c1", "c2", budget_s=10).risks), [A, B])

    def test_the_model_scores_tests_with_history_only(self):
        tools = make_tools()
        update(tools, "c1", results((A, "failed")))
        rnd = select(tools, "c1", "c2", budget_s=10)
        self.assertEqual(rnd.model_version, tools.store.state().current_model)
        self.assertEqual(rnd.risks, {A: 1.0, B: 0.5})

    def test_no_functional_change_chooses_nothing(self):
        rnd = select(make_tools(make_vcs([FILES[0], FILES[0]])), "c0", "c1", budget_s=10)
        self.assertEqual((rnd.changed, rnd.campaign.items), ([], []))

    def test_steps_go_to_the_snapshot(self):
        tools = make_tools()
        select(tools, "c0", "c1", budget_s=10)
        (command, steps), = tools.snapshots.runs
        self.assertEqual(command, "select")
        self.assertEqual(steps, ["commit", "diff", "facts_old", "facts_new", "index", "index_old",
                                 "changed_entities", "change_tags", "tests", "features_fake", "fixed_score",
                                 "inputs", "history_gate", "predicted", "risks", "durations",
                                 "campaign_inputs", "no_functional_change", "campaign", "round"])

    def test_a_replay_keeps_the_runs_inside_it(self):
        tools = make_tools()
        replay(tools, fakes.FakeHistory([t.CommitRecord("c1", day(1), True,
                                                        [t.TestRun(A, "c1", day(1), "passed")])]), 10)
        commands = [command for command, _ in tools.snapshots.runs]
        self.assertEqual(commands.count("replay"), 1)
        self.assertIn("update", commands)


class UpdateTest(unittest.TestCase):
    def test_catalog_runs_round_model_and_state(self):
        tools = make_tools()
        done = update(tools, "c1", results((A, "failed"), full_run=True))
        run, = tools.store.runs()
        self.assertEqual((run.test, run.commit, run.date, run.outcome, run.duration_s),
                         (A, "c1", day(1), "failed", 2.0))
        self.assertEqual((run.source, run.selected_by_tool, run.full_run, run.provisional),
                         ("recorded", False, True, False))
        self.assertEqual([x.id for x in tools.store.tests()], [A])
        self.assertEqual(tools.store.get_round("c1").features.values, [[1.0, 0.5]])
        self.assertEqual(tools.store.state(), t.State("c1", done.model_version))
        meta = tools.store.meta(done.model_version)
        self.assertEqual((meta.module, meta.trained_on, meta.features, meta.history_variant),
                         ("fake", "c1", ["changed"], "default"))
        self.assertEqual(done.runs_recorded, 1)

    def test_without_results_only_catalog_and_state(self):
        tools = make_tools()
        update(tools, "c2")
        self.assertEqual((tools.store.runs(), tools.store.rounds()), ([], []))
        self.assertEqual(tools.store.state(), t.State("c2", None))
        self.assertEqual(len(tools.store.tests()), 2)

    def test_later_results_of_an_older_commit_take_nothing_back(self):
        tools = make_tools()
        update(tools, "c2", results((A, "passed")))
        update(tools, "c1", results((A, "failed")))
        self.assertEqual(tools.store.state().last_analyzed_commit, "c2")
        self.assertEqual(len(tools.store.tests(active_only=True)), 2)
        self.assertEqual(len(tools.store.runs()), 2)

    def chosen(self, recall=False, full_run=False):
        tools = make_tools()
        tools.campaign.build = lambda risks, durations, budget, settings: t.Campaign(
            [t.CampaignItem(A, 0.5, 1.0, 0.5)], budget)
        rnd = select(tools, "c1", "c2", budget_s=10, recall=recall)
        update(tools, "c2", results((A, "passed"), (B, "passed"), full_run=full_run))
        self.assertEqual(tools.store.get_round("c2"), rnd)      # the inputs at decision time stay
        return {r.test: r.selected_by_tool for r in tools.store.runs()}

    def test_runs_the_tool_chose_are_marked(self):
        self.assertEqual(self.chosen(), {A: True, B: False})

    def test_recall_mode_and_full_runs_choose_nothing(self):
        self.assertEqual(self.chosen(recall=True), {A: False, B: False})
        self.assertEqual(self.chosen(full_run=True), {A: False, B: False})

    def test_a_commit_that_is_not_on_main(self):
        vcs = make_vcs()
        vcs.side = ("c1",)
        tools = make_tools(vcs)
        done = update(tools, "c1", results((A, "failed")))
        self.assertTrue(tools.store.runs(provisional=True)[0].provisional)
        self.assertEqual((tools.store.state(), tools.store.tests(), done.model_version), (t.State(), [], None))

    def test_training_can_be_left_for_later(self):
        tools = make_tools()
        self.assertIsNone(update(tools, "c1", results((A, "failed")), training=False).model_version)
        version = train(tools)
        self.assertEqual(tools.store.state().current_model, version)

    def test_train_without_rows(self):
        self.assertIsNone(train(make_tools()))


class OtherPipelinesTest(unittest.TestCase):
    def test_add_tests(self):
        tools = make_tools()
        change = add_tests(tools, "c2")
        self.assertEqual([x.id for x in change.changed], [A, B])
        self.assertEqual(tools.store.state(), t.State())

    def history(self):
        return fakes.FakeHistory([
            t.CommitRecord(f"c{i}", day(i), True,
                           [t.TestRun(A, f"c{i}", day(i), "failed" if i == 2 else "passed", full_run=True)])
            for i in (1, 2, 3)])

    def test_import_adds_each_commit_once(self):
        tools = make_tools()
        self.assertEqual(import_history(tools, self.history()), (3, 0))
        self.assertEqual(import_history(tools, self.history()), (0, 3))
        self.assertEqual([(r.commit, r.source, r.provisional) for r in tools.store.runs()],
                         [(f"c{i}", "imported", False) for i in (1, 2, 3)])

    def test_replay_predicts_after_the_warm_up_then_updates(self):
        tools = make_tools()
        done = replay(tools, self.history(), budget_s=10, warmup=1)
        self.assertEqual((done.commits, done.predicted, done.runs), (3, 2, 3))
        self.assertIsNone(tools.store.get_round("c1").campaign)
        self.assertTrue(tools.store.get_round("c2").recall)
        self.assertIsNotNone(tools.store.get_round("c3").model_version)
        self.assertTrue(all(not r.selected_by_tool and r.source == "imported" for r in tools.store.runs()))
        self.assertEqual(tools.store.state().last_analyzed_commit, "c3")
        with self.assertRaisesRegex(ValueError, "runs"):
            replay(tools, self.history(), budget_s=10)


if __name__ == "__main__":
    unittest.main()
