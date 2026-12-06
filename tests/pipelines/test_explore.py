"""The optional exploration slice: the draw, the weights in training, replay, the recall estimate."""
import dataclasses
import unittest

from tsel import types as t
from tsel.modules.risk.from_rounds import FromRounds
from tsel.pipelines.explore import draw, estimate, explore_seconds
from tsel.pipelines.replay import replay
from tsel.pipelines.select import select
from tsel.pipelines.update_after_merge import update

from .. import fakes
from ..contract.helpers import day, make_run
from .test_pipelines import A, B, make_tools, results

TESTS = {f"test/t{i}.c::all": 1.0 for i in range(40)}
NOTHING = t.Campaign([], 0.0)


def settings(share=0.5, seed=1, **more):
    return t.CampaignSettings(0.01, 0.8, explore_share=share, explore_seed=seed, **more)


def tools_with(share, theta_lo=0.01):
    tools = make_tools()
    tools.settings = t.CampaignSettings(theta_lo, 0.8, explore_share=share)
    return tools


class DrawTest(unittest.TestCase):
    def test_time_is_a_share_of_the_budget_or_of_the_average_mode_time(self):
        self.assertEqual(explore_seconds(settings(0.05), 100.0, 999.0), 5.0)
        self.assertAlmostEqual(explore_seconds(settings(0.1, ), None, 200.0), 0.1 * 0.05 * 200.0)

    def test_every_test_is_drawn_with_the_probability_that_fits_the_extra_time(self):
        risks = {x: 0.1 for x in TESTS}
        found = draw(settings(), "c1", risks, TESTS, NOTHING, 10.0)
        self.assertEqual(found.probability, 0.25)               # 10 s of 40 s
        self.assertTrue(0 < len(found.items) < 40)
        self.assertEqual(draw(settings(), "c1", risks, TESTS, NOTHING, 1000.0).probability, 1.0)

    def test_the_same_commit_gives_the_same_draw_and_another_commit_another(self):
        risks = {x: 0.1 for x in TESTS}
        pick = lambda commit, seed=1: [i.test for i in draw(settings(seed=seed), commit, risks, TESTS, NOTHING, 10.0).items]
        self.assertEqual(pick("c1"), pick("c1"))
        self.assertNotEqual(pick("c1"), pick("c2"))
        self.assertNotEqual(pick("c1"), pick("c1", seed=2))

    def test_chosen_tests_are_not_drawn_and_nothing_to_draw_gives_none(self):
        risks = {x: 0.1 for x in TESTS}
        chosen = t.Campaign([t.CampaignItem(x, 0.1, 1.0, 0.1) for x in TESTS], 0.0)
        self.assertIsNone(draw(settings(), "c1", risks, TESTS, chosen, 10.0))
        self.assertIsNone(draw(settings(), "c1", risks, TESTS, NOTHING, 0.0))
        some = t.Campaign([t.CampaignItem(next(iter(TESTS)), 0.1, 1.0, 0.1)], 0.0)
        self.assertNotIn(next(iter(TESTS)), [i.test for i in draw(settings(), "c1", risks, TESTS, some, 1000.0).items])


class SelectTest(unittest.TestCase):
    def test_off_by_default(self):
        self.assertIsNone(select(make_tools(), "c1", "c2", budget_s=10).exploration)

    def test_the_round_keeps_the_probability_and_the_drawn_tests(self):
        tools = tools_with(1.0)
        tools.campaign.build = lambda risks, durations, budget, s: t.Campaign([t.CampaignItem(A, 0.5, 1.0, 0.5)], budget)
        rnd = select(tools, "c1", "c2", budget_s=10)
        self.assertEqual((rnd.exploration.probability, [i.test for i in rnd.exploration.items]), (1.0, [B]))
        self.assertEqual(tools.store.get_round("c2"), rnd)

    def test_recall_mode_and_no_functional_change_draw_nothing(self):
        self.assertIsNone(select(tools_with(1.0), "c1", "c2", budget_s=10, recall=True).exploration)
        self.assertIsNone(select(tools_with(1.0), "c3", "c3", budget_s=10).exploration)

    def test_an_explored_run_is_not_marked_as_chosen(self):
        tools = tools_with(1.0)
        tools.campaign.build = lambda risks, durations, budget, s: t.Campaign([t.CampaignItem(A, 0.5, 1.0, 0.5)], budget)
        select(tools, "c1", "c2", budget_s=10)
        update(tools, "c2", results((A, "passed"), (B, "failed")))
        self.assertEqual({r.test: r.selected_by_tool for r in tools.store.runs()}, {A: True, B: False})


def round_with(n, tests, probability=0.25, explored=()):
    tests, explored = [f"test/a.c::{x}" for x in tests], [f"test/a.c::{x}" for x in explored]
    columns = ["x"]
    features = t.FeatureTable(columns, list(tests), [[1.0] for _ in tests])
    return t.Round(f"c{n}", day(n), features=features,
                   exploration=t.Exploration(probability, 1, [t.CampaignItem(x, 0.1, 1.0, 0.0) for x in explored]))


class WeightsTest(unittest.TestCase):
    def test_an_explored_run_weighs_one_over_its_probability_at_most_the_limit(self):
        rounds = [round_with(1, ["a", "b"], 0.25, ["b"])]
        runs = [make_run("a", 1), make_run("b", 1, "failed")]
        self.assertEqual(FromRounds().build(rounds, runs).weights, [1.0, 4.0])
        self.assertEqual(FromRounds(max_weight=2).build(rounds, runs).weights, [1.0, 2.0])

    def test_a_test_that_did_not_run_has_no_row(self):
        found = FromRounds().build([round_with(1, ["a", "b", "c"], 0.25, ["b"])], [make_run("a", 1), make_run("b", 1)])
        self.assertEqual(found.rows.tests, ["test/a.c::a", "test/a.c::b"])          # c: not chosen, not drawn: unlabeled

    def test_a_commit_with_a_full_run_and_rounds_without_exploration_weigh_one(self):
        full = dataclasses.replace(make_run("b", 1), full_run=True)
        self.assertEqual(FromRounds().build([round_with(1, ["b"], 0.25, ["b"])], [full]).weights, [1.0])
        plain = t.Round("c1", day(1), features=t.FeatureTable(["x"], ["test/a.c::b"], [[1.0]]))
        self.assertEqual(FromRounds().build([plain], [make_run("b", 1)]).weights, [1.0])


class EstimateTest(unittest.TestCase):
    def test_recall_from_the_explored_failures(self):
        rounds = [round_with(1, ["a", "b", "c"], 0.25, ["b", "c"]), round_with(2, ["a"], 0.25, [])]
        chosen = dataclasses.replace(make_run("a", 1, "failed"), selected_by_tool=True)
        runs = [chosen, make_run("b", 1, "failed"), make_run("c", 1), make_run("a", 2)]
        found = estimate(rounds, runs)
        self.assertEqual((found.changes, found.explored, found.explored_failed, found.chosen_failed),
                         (2, 2, 1, 1))
        self.assertEqual(found.missed_estimate, 4.0)
        self.assertEqual(found.recall, 0.2)                    # 1 of 1 + 4

    def test_no_failure_no_recall(self):
        self.assertIsNone(estimate([], []).recall)


class ReplayTest(unittest.TestCase):
    def test_only_the_chosen_and_drawn_tests_keep_their_results(self):
        tools = tools_with(0.5, theta_lo=0.9)                   # the campaign chooses nothing
        history = fakes.FakeHistory([
            t.CommitRecord(f"c{i}", day(i), True, [t.TestRun(x, f"c{i}", day(i), "passed", 1.0, full_run=True)
                                                     for x in ((A,) if i == 1 else (A, B))])
            for i in (1, 2, 3)])
        replay(tools, history, budget_s=1)
        drawn = {c: {i.test for i in tools.store.get_round(c).exploration.items} for c in ("c1", "c2", "c3")}
        recorded = {c: {r.test for r in tools.store.runs(commit=c)} for c in ("c1", "c2", "c3")}
        self.assertEqual(recorded, drawn)
        self.assertTrue(any(len(x) < (1 if c == "c1" else 2) for c, x in recorded.items()))
        self.assertTrue(all(not r.selected_by_tool and not r.full_run for r in tools.store.runs()))


if __name__ == "__main__":
    unittest.main()
