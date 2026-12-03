"""Metrics, the baselines and the report tables."""
import json
import tempfile
import unittest
from pathlib import Path

from tsel import types as t
from tsel.modules.evaluation.baselines import (FailureRate, Random, RecentFailure, RunAll,
                                               ShortestFirst, StaticReach)
from tsel.modules.evaluation.metrics import Metrics
from tsel.modules.evaluation.tables import Tables

from ..contract.helpers import day, make_run, make_test

A, B, C = (f"test/a.c::{n}" for n in "abc")


def campaign(*tests):
    return t.Campaign([t.CampaignItem(x, 0.5, 1.0, 0.5) for x in tests], 10.0)


def outcome(name, failed=False, duration=1.0):
    run = make_run(name, 1, "failed" if failed else "passed")
    run.duration_s = duration
    return run


class MetricsTest(unittest.TestCase):
    def test_counts(self):
        outcomes = [outcome("a", True, 2.0), outcome("b"), outcome("c", True, 5.0)]
        found = Metrics().evaluate(campaign(A, B, "test/a.c::unknown"), outcomes)
        self.assertEqual((found.caught, found.missed, found.recall, found.precision, found.f1),
                         (1, 1, 0.5, 0.5, 0.5))
        self.assertEqual((found.time_s, found.tests_run, found.apfdc), (3.0, 2, None))

    def test_nothing_failed_or_nothing_chosen(self):
        found = Metrics().evaluate(campaign(A), [outcome("a")])
        self.assertEqual((found.recall, found.precision, found.f1), (None, 0.0, None))
        found = Metrics().evaluate(campaign(), [outcome("a", True)])
        self.assertEqual((found.missed, found.recall, found.precision, found.time_s), (1, 0.0, None, 0.0))

    def test_apfdc_of_an_order_of_all_tests(self):
        outcomes = [outcome("a", True, 1.0), outcome("b", False, 3.0)]
        self.assertAlmostEqual(Metrics().evaluate(campaign(A, B), outcomes).apfdc, (4 - 0.5) / 4)
        self.assertAlmostEqual(Metrics().evaluate(campaign(B, A), outcomes).apfdc, 0.5 / 4)


TESTS = [make_test(n) for n in "abc"]
DURATIONS = {A: 3.0, B: 1.0, C: 2.0}
RUNS = [make_run("a", 1, "failed"), make_run("a", 2, "failed"), make_run("b", 3, "failed"),
        make_run("b", 4), make_run("b", 5), make_run("c", 5)]
CONTEXT = t.ChangeContext("x", t.CommitInfo("y", ["x"], day(9)), t.Diff("x", "y"), runs=RUNS)


class BaselinesTest(unittest.TestCase):
    def chosen(self, baseline, budget):
        return [i.test for i in baseline.choose(CONTEXT, TESTS, DURATIONS, budget).items]

    def test_orders(self):
        self.assertEqual(self.chosen(FailureRate(), 6), [A, B, C])
        self.assertEqual(self.chosen(RecentFailure(), 6), [B, A, C])
        self.assertEqual(self.chosen(ShortestFirst(), 6), [B, C, A])
        self.assertEqual(self.chosen(RunAll(), 0), [A, B, C])

    def test_the_budget_is_kept_and_a_test_too_long_is_skipped(self):
        self.assertEqual(self.chosen(FailureRate(), 2), [B])
        self.assertEqual(self.chosen(ShortestFirst(), 3), [B, C])

    def test_static_reach_takes_every_reached_test_whatever_the_budget(self):
        class Graph:
            def compute(self, ctx, tests):
                return t.FeatureTable(["static_path"], [x.id for x in tests], [[1.0], [0.0], [1.0]])

        self.assertEqual(self.chosen(StaticReach(Graph()), 0), [A, C])

    def test_random_is_repeatable_per_change_and_seed(self):
        self.assertEqual(self.chosen(Random(1), 6), self.chosen(Random(1), 6))
        self.assertEqual(sorted(self.chosen(Random(2), 6)), [A, B, C])
        self.assertGreater(len({tuple(self.chosen(Random(s), 6)) for s in range(20)}), 1)


class FractionTablesTest(unittest.TestCase):
    def test_counts_per_test_and_change(self):
        def metrics(caught, missed, run):
            return t.Metrics(caught, missed, time_s=1.0, tests_run=run)

        changes = [t.ChangeResult("c1", metrics(1, 1, 3), metrics(1, 0, 3), metrics(0, 1, 3), 10.0, None, 10),
                   t.ChangeResult("c2", metrics(0, 0, 2), metrics(0, 0, 2), metrics(0, 0, 2), 10.0, None, 10)]
        with tempfile.TemporaryDirectory() as folder:
            Tables().write([t.MethodResult("fractions by count", "10 %: model", changes)], Path(folder))
            row, = json.loads((Path(folder) / "results.json").read_text(encoding="utf-8"))["fractions by count"]
            text = (Path(folder) / "results.md").read_text(encoding="utf-8")
        self.assertEqual((row["tp"], row["fp"], row["fn"], row["tn"], row["tests_share"]), (1, 4, 1, 14, 0.25))
        self.assertEqual((row["precision"], row["recall"], row["accuracy"]), (0.2, 0.5, 0.75))
        self.assertIn("| 10 %: model | 2 | 25 % | 10 % | 1 | 4 | 1 | 14 | 20.0 % | 50.0 % | 75.0 % | 1 of 1 |", text)


class TablesTest(unittest.TestCase):
    def test_summary_over_changes(self):
        def metrics(caught, missed, **kw):
            return t.Metrics(caught, missed, **kw)

        changes = [t.ChangeResult("c1", metrics(1, 1, time_s=2.0, tests_run=2, precision=0.5),
                                  metrics(1, 0), metrics(0, 1), 10.0, 0.5),
                   t.ChangeResult("c2", metrics(0, 0, time_s=1.0, tests_run=1), metrics(0, 0),
                                  metrics(0, 0), 10.0, None)]
        with tempfile.TemporaryDirectory() as folder:
            Tables().write([t.MethodResult("methods", "model", changes),
                            t.MethodResult("methods", "random", changes + changes, repeats=2)], Path(folder))
            data = json.loads((Path(folder) / "results.json").read_text(encoding="utf-8"))
            text = (Path(folder) / "results.md").read_text(encoding="utf-8")
        model, random = data["methods"]
        self.assertEqual({k: model[k] for k in ("method", "changes", "caught", "failures", "new_caught",
                                                "new_failures", "repeat_caught", "repeat_failures",
                                                "failing_changes_caught", "failing_changes", "tests",
                                                "time_share", "max_time_s", "apfdc", "precision")},
                         {"method": "model", "changes": 2, "caught": 1, "failures": 2, "new_caught": 1,
                          "new_failures": 1, "repeat_caught": 0, "repeat_failures": 1,
                          "failing_changes_caught": 1, "failing_changes": 1, "tests": 1.5,
                          "time_share": 0.15, "max_time_s": 2.0, "apfdc": 0.5, "precision": 1 / 3})
        self.assertEqual((random["changes"], random["caught"]), (2, 1))
        self.assertIn("## methods", text)
        self.assertIn("| model |", text)


if __name__ == "__main__":
    unittest.main()
