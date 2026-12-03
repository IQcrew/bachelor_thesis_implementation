import unittest

from tsel import types as t
from tsel.modules.campaign.threshold_budget import ThresholdBudget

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


if __name__ == "__main__":
    unittest.main()
