import math
import unittest

from tsel import types as t
from tsel.modules.campaign.threshold_budget import ThresholdBudget, average_share_threshold
from tsel.pipelines.decide import MIN_HISTORY, average_campaign, gate_campaign, gated_risks

SETTINGS = t.CampaignSettings(theta_lo=0.1, theta_hi=0.8)


def build(tests, budget, settings=SETTINGS):
    """tests: name -> (risk, duration)."""
    return ThresholdBudget().build({n: r for n, (r, _) in tests.items()},
                                   {n: d for n, (_, d) in tests.items()}, budget, settings)


def chosen(tests, budget, settings=SETTINGS):
    return [item.test for item in build(tests, budget, settings).items]


class ThresholdBudgetTest(unittest.TestCase):
    def test_items_run_in_decreasing_efficiency(self):
        campaign = build({"slow": (0.5, 10.0), "fast": (0.2, 1.0), "mid": (0.3, 3.0)}, 100)
        self.assertEqual(campaign, t.Campaign(
            [t.CampaignItem("fast", 0.2, 1.0, 0.2), t.CampaignItem("mid", 0.3, 3.0, 0.3 / 3.0),
             t.CampaignItem("slow", 0.5, 10.0, 0.05)], 100.0))

    def test_below_the_lower_threshold_never(self):
        self.assertEqual(chosen({"a": (0.1, 1.0), "b": (0.099, 1.0)}, 100), ["a"])
        self.assertEqual(chosen({"b": (0.099, 1.0)}, 100), [])

    def test_the_budget_is_filled_by_efficiency(self):
        tests = {"a": (0.5, 5.0), "b": (0.4, 5.0), "c": (0.6, 20.0), "d": (0.11, 2.0)}
        self.assertEqual(chosen(tests, 12), ["a", "b", "d"])     # a test that does not fit is skipped
        self.assertEqual(chosen(tests, 10), ["a", "b"])          # the budget may be used up exactly

    def test_rounding_does_not_lose_a_test_that_fits(self):
        self.assertEqual(chosen({"a": (0.5, 0.1), "b": (0.4, 0.2)}, 0.3), ["a", "b"])

    def test_the_single_most_valuable_test_if_it_is_better(self):
        tests = {"small": (0.11, 1.0), "big": (0.7, 10.0)}
        self.assertEqual(chosen(tests, 10), ["big"])
        tests["small"] = tests["small2"] = (0.4, 1.0)
        self.assertEqual(chosen(tests, 10), ["small", "small2"])

    def test_likely_failures_always_run(self):
        tests = {"sure": (0.8, 500.0), "other": (0.9, 700.0), "a": (0.5, 1.0)}
        self.assertEqual(chosen(tests, 10), ["sure", "other"])
        self.assertEqual(chosen(tests, 0), ["sure", "other"])

    def test_likely_failures_use_up_the_budget_first(self):
        tests = {"sure": (0.9, 8.0), "a": (0.5, 5.0), "b": (0.3, 2.0)}
        self.assertEqual(chosen(tests, 10), ["b", "sure"])
        self.assertEqual(chosen(tests, 13), ["sure", "a"])     # a alone is worth more than b
        self.assertEqual(chosen(tests, 15), ["b", "sure", "a"])

    def test_ties_are_settled_by_name(self):
        self.assertEqual(chosen({"b": (0.5, 1.0), "a": (0.5, 1.0)}, 1), ["a"])

    def test_nothing_to_choose_from(self):
        self.assertEqual(build({}, 5), t.Campaign([], 5.0))

    def test_wrong_input(self):
        for tests, budget in (({"a": (0.5, 0.0)}, 1), ({"a": (1.5, 1.0)}, 1), ({"a": (0.5, 1.0)}, -1),
                              ({"a": (float("nan"), 1.0)}, 1), ({"a": (0.5, 1.0)}, float("nan"))):
            with self.assertRaises(ValueError):
                build(tests, budget)
        with self.assertRaisesRegex(ValueError, "duration"):
            ThresholdBudget().build({"a": 0.5}, {}, 1, SETTINGS)


class ScoreTest(unittest.TestCase):
    """The non-linear scores: 20 % in 1 min and 40 % in 2 min tie when linear."""
    SETTINGS = t.CampaignSettings(theta_lo=0.01, theta_hi=0.95)

    def chosen(self, tests, budget, **kwargs):
        campaign = ThresholdBudget(**kwargs).build({n: r for n, (r, _) in tests.items()},
                                                   {n: d for n, (_, d) in tests.items()}, budget, self.SETTINGS)
        return [item.test for item in campaign.items]

    def test_linear_is_the_default(self):
        tests = {"a": (0.2, 60.0), "b": (0.4, 120.0), "c": (0.1, 30.0)}
        self.assertEqual(self.chosen(tests, 100), self.chosen(tests, 100, score="linear", exponent=1.0))

    def test_a_higher_risk_wins_a_tie_of_risk_per_second(self):
        tests = {"low": (0.2, 60.0), "high": (0.4, 120.0)}
        self.assertEqual(self.chosen(tests, 130, score="duration_power", exponent=0.5), ["high"])
        self.assertEqual(self.chosen(tests, 130, score="hazard"), ["high"])
        self.assertEqual(self.chosen(tests, 130, score="risk_power", exponent=2.0), ["high"])

    def test_exponent_one_keeps_the_linear_order(self):
        tests = {"x": (0.3, 10.0), "y": (0.05, 1.0), "z": (0.2, 3.0)}
        self.assertEqual(self.chosen(tests, 100, score="duration_power", exponent=1.0), self.chosen(tests, 100))
        self.assertEqual(self.chosen(tests, 100, score="risk_power", exponent=1.0), self.chosen(tests, 100))

    def test_the_item_carries_its_score(self):
        item = ThresholdBudget(score="duration_power", exponent=0.5).build(
            {"a": 0.4}, {"a": 4.0}, 10, self.SETTINGS).items[0]
        self.assertAlmostEqual(item.efficiency, 0.2)

    def test_stretch_lets_only_risky_tests_past_the_budget(self):
        tests = {"a": (0.2, 60.0), "b": (0.5, 100.0)}
        self.assertEqual(self.chosen(tests, 80), ["a"])
        self.assertEqual(self.chosen(tests, 80, stretch=0.5, stretch_risk=0.5), ["b"])    # 100 s of 80 + 40
        self.assertEqual(self.chosen(tests, 80, stretch=0.5, stretch_risk=0.9), ["a"])
        self.assertEqual(self.chosen(tests, 80, stretch=0.1, stretch_risk=0.5), ["a"])    # 100 s is over 88

    def test_overhead_is_in_the_score_only(self):
        tests = {"a": (0.05, 0.01), "b": (0.4, 1.0)}
        risks, durations = {n: r for n, (r, _) in tests.items()}, {n: d for n, (_, d) in tests.items()}
        plain = ThresholdBudget().build(risks, durations, 100, self.SETTINGS)
        padded = ThresholdBudget(overhead_s=1.0).build(risks, durations, 100, self.SETTINGS)
        self.assertEqual([i.test for i in plain.items], ["a", "b"])
        self.assertEqual([i.test for i in padded.items], ["b", "a"])
        item = {i.test: i for i in padded.items}["a"]
        self.assertEqual(item.duration_s, 0.01)                   # the real duration
        self.assertAlmostEqual(item.efficiency, 0.05 / 1.01)
        # the budget counts the real durations: both fit into 1.01 s
        self.assertEqual(len(ThresholdBudget(overhead_s=1.0).build(risks, durations, 1.01, self.SETTINGS).items), 2)

    def test_with_settings_changes_only_what_is_named(self):
        builder = ThresholdBudget("hazard", 0.5, overhead_s=0.5).with_settings(overhead_s=0.0)
        self.assertEqual((builder.score, builder.exponent, builder.overhead_s), ("hazard", 0.5, 0.0))

    def test_wrong_setting(self):
        for kwargs in ({"score": "log"}, {"exponent": -1.0}, {"stretch": -0.1}, {"overhead_s": -1.0}):
            with self.assertRaises(ValueError):
                ThresholdBudget(**kwargs)


class AverageModeTest(unittest.TestCase):
    SETTINGS = t.CampaignSettings(theta_lo=0.01, theta_hi=0.95)

    def test_min_score_ignores_the_budget(self):
        risks, durations = {"a": 0.5, "b": 0.1, "c": 0.4}, {"a": 1.0, "b": 1.0, "c": 4.0}
        got = ThresholdBudget(min_score=0.1).build(risks, durations, 0.0, self.SETTINGS)
        self.assertEqual([i.test for i in got.items], ["a", "b", "c"])    # scores 0.5, 0.1 and 0.1 (0.4 / 4)
        got = ThresholdBudget(min_score=0.11).build(risks, durations, 0.0, self.SETTINGS)
        self.assertEqual([i.test for i in got.items], ["a"])

    def test_the_threshold_gives_the_target_share_on_average(self):
        builder = ThresholdBudget()
        changes = [({"a": 0.5, "b": 0.2}, {"a": 1.0, "b": 1.0}), ({"a": 0.1, "b": 0.05}, {"a": 1.0, "b": 1.0})]
        # half the suite time on average: a and b of the first change would be 1.0, so take only a
        self.assertEqual(average_share_threshold(builder, changes, 0.25, self.SETTINGS), 0.5)
        self.assertEqual(average_share_threshold(builder, changes, 0.0, self.SETTINGS), math.inf)
        self.assertEqual(average_share_threshold(builder, changes, 1.0, self.SETTINGS), 0.05)


class AverageCampaignTest(unittest.TestCase):
    RISKS = {"a": 0.5, "b": 0.2, "c": 0.05, "d": 0.3}
    DURATIONS = {"a": 1.0, "b": 1.0, "c": 1.0, "d": 1.0}

    def settings(self, **kwargs):
        return t.CampaignSettings(0.01, 0.95, **{"target_share": 0.5, **kwargs})

    def test_with_little_history_the_budget_is_the_target_share_of_the_suite(self):
        got = average_campaign(ThresholdBudget(), [], self.RISKS, self.DURATIONS, self.settings())
        self.assertEqual([i.test for i in got.items], ["a", "d"])        # 2 of 4 s, the best two
        self.assertEqual(got.budget_s, 2.0)

    def test_with_history_the_threshold_gives_the_average(self):
        past = [(self.RISKS, self.DURATIONS)] * MIN_HISTORY
        got = average_campaign(ThresholdBudget(), past, self.RISKS, self.DURATIONS, self.settings())
        self.assertEqual([i.test for i in got.items], ["a", "d"])
        quiet = [({k: 0.0 for k in self.RISKS}, self.DURATIONS)] * MIN_HISTORY      # nothing ever to run
        got = average_campaign(ThresholdBudget(), quiet + past[:MIN_HISTORY], self.RISKS, self.DURATIONS,
                               self.settings(target_share=0.5, window=2 * MIN_HISTORY))
        self.assertEqual(len(got.items), 4)     # half of the changes run nothing: the others may use everything

    def test_the_cap_drops_the_lowest_scores(self):
        past = [(self.RISKS, self.DURATIONS)] * MIN_HISTORY
        got = average_campaign(ThresholdBudget(), past, self.RISKS, self.DURATIONS,
                               self.settings(target_share=0.75, cap_share=1.0))
        self.assertEqual([i.test for i in got.items], ["a", "d", "b"])   # the limit is 3 s of 4 s
        got = average_campaign(ThresholdBudget(), past, self.RISKS, self.DURATIONS,
                               self.settings(target_share=0.75, cap_share=0.5))
        self.assertEqual([i.test for i in got.items], ["a"])             # the limit is 1.5 s


class GateCampaignTest(unittest.TestCase):
    RISKS = {"a": 0.95, "b": 0.5, "c": 0.85}
    DURATIONS = {"a": 5.0, "b": 1.0, "c": 1.0}

    def settings(self, gate_risk):
        return t.CampaignSettings(0.01, 0.9, gate_risk=gate_risk)

    def test_a_flagged_change_still_runs_the_tests_of_high_risk(self):
        got = gate_campaign(ThresholdBudget(), self.RISKS, self.DURATIONS, self.settings(0.8))
        self.assertEqual([i.test for i in got.items], ["c", "a"])          # whatever the time, best score first

    def test_nothing_if_none_is_high_enough_or_the_gate_is_off(self):
        self.assertEqual(gate_campaign(ThresholdBudget(), self.RISKS, self.DURATIONS, self.settings(0.99)).items, [])
        self.assertEqual(gate_campaign(ThresholdBudget(), self.RISKS, self.DURATIONS, self.settings(2.0)).items, [])

    def test_the_window_sees_only_what_ran_anyway(self):
        self.assertEqual(gated_risks(self.RISKS, self.settings(0.9)), {"a": 0.95, "b": 0.0, "c": 0.0})


if __name__ == "__main__":
    unittest.main()
