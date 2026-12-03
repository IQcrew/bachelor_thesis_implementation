import unittest

from tsel import types as t
from tsel.modules.features.join import Join
from tsel.modules.features.run_statistic import RunStatistic

from .helpers import A, B, C, run


class JoinTest(unittest.TestCase):
    def test_rows_are_matched_by_test_not_by_position(self):
        first = t.FeatureTable(["x"], [A, B], [[1.0], [None]])
        second = t.FeatureTable(["y", "z"], [B, A], [[2.0, 3.0], [4.0, 5.0]])
        table = Join().join([first, second])
        self.assertEqual((table.columns, table.tests), (["x", "y", "z"], [A, B]))
        self.assertEqual(table.values, [[1.0, 4.0, 5.0], [None, 2.0, 3.0]])

    def test_groups_must_hold_the_same_tests(self):
        with self.assertRaises(ValueError):
            Join().join([t.FeatureTable(["x"], [A], [[1.0]]), t.FeatureTable(["y"], [B], [[1.0]])])

    def test_a_column_name_only_once(self):
        with self.assertRaises(ValueError):
            Join().join([t.FeatureTable(["x"], [A], [[1.0]])] * 2)

    def test_no_groups(self):
        self.assertEqual(Join().join([]), t.FeatureTable())


class DurationTest(unittest.TestCase):
    RUNS = [run(A, 1, duration=1.0), run(A, 2, duration=2.0), run(A, 3, duration=9.0),
            run(B, 1, duration=10.0), run(C, 1, duration=None)]

    def test_median_and_mean(self):
        self.assertEqual(RunStatistic("median").durations([A, B], self.RUNS), {A: 2.0, B: 10.0})
        self.assertEqual(RunStatistic("mean").durations([A], self.RUNS), {A: 4.0})

    def test_runs_the_tool_chose_count_too(self):
        runs = [run(A, 1, duration=3.0, selected_by_tool=True)]
        self.assertEqual(RunStatistic().durations([A], runs), {A: 3.0})

    def test_default_for_tests_without_a_duration(self):
        self.assertEqual(RunStatistic(default_s=7.0).durations([C], self.RUNS), {C: 7.0})
        self.assertEqual(RunStatistic().durations([C], self.RUNS), {C: 6.0})   # median of 2 and 10

    def test_nothing_known_still_gives_a_positive_duration(self):
        self.assertEqual(RunStatistic().durations([C], []), {C: 1.0})
        self.assertGreater(RunStatistic().durations([A], [run(A, 1, duration=0.0)])[A], 0)

    def test_unknown_statistic(self):
        with self.assertRaises(ValueError):
            RunStatistic("max")


if __name__ == "__main__":
    unittest.main()
