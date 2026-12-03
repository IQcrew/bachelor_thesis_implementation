import unittest

from tsel import types as t
from tsel.modules.risk.fixed_score import FixedScore, as_column
from tsel.modules.risk.min_runs import MinRuns
from tsel.modules.risk.union import Union

from .helpers import A, B, C, run


def rows(*values, columns=("static_path", "distance_min", "relevance")):
    return t.FeatureTable(list(columns), [str(i) for i in range(len(values))], [list(v) for v in values])


class FixedScoreTest(unittest.TestCase):
    def score(self, table):
        return list(FixedScore().risk(table).values())

    def test_mean_of_static_and_relevance(self):
        table = rows((1.0, 1.0, 1.0), (1.0, 2.0, 0.0), (1.0, 4.0, 0.5), (0.0, None, 0.0))
        self.assertEqual(self.score(table), [1.0, 0.25, 0.375, 0.0])

    def test_changed_test_code_is_the_closest(self):
        self.assertEqual(self.score(rows((1.0, 0.0, None))), [1.0])

    def test_one_part_missing(self):
        self.assertEqual(self.score(rows((None, None, 0.4), (1.0, 2.0, None))), [0.4, 0.5])

    def test_groups_switched_off(self):
        self.assertEqual(self.score(rows((0.7,), columns=["relevance"])), [0.7])
        self.assertEqual(self.score(rows((5.0,), columns=["other"])), [0.0])

    def test_as_an_input_column(self):
        table = as_column({B: 0.2, A: 0.1}, [A, B])
        self.assertEqual((table.columns, table.tests, table.values), (["fixed_score"], [A, B], [[0.1], [0.2]]))


class MinRunsTest(unittest.TestCase):
    RUNS = [run(A, 1), run(A, 2, "failed"), run(B, 1), run(C, 1, selected_by_tool=True),
            run(C, 2, provisional=True), run(C, 3, "failed", selected_by_tool=True)]

    def test_split_by_the_runs_the_history_inputs_use(self):
        self.assertEqual(MinRuns(min_runs=2).split([A, B, C], self.RUNS), ([A], [B, C]))
        self.assertEqual(MinRuns(min_runs=1).split([A, B, C], self.RUNS), ([A, B], [C]))
        self.assertEqual(MinRuns(min_runs=0).split([A, C], []), ([A, C], []))

    def test_too_few_failures_send_all_tests_past_the_model(self):
        self.assertEqual(MinRuns(min_runs=1, min_failures=2).split([A, B], self.RUNS), ([], [A, B]))
        self.assertEqual(MinRuns(min_runs=1, min_failures=1).split([A, B], self.RUNS), ([A, B], []))

    def test_without_bypass_little_history_goes_through_the_model(self):
        gate = MinRuns(min_runs=20, bypass=False)
        self.assertEqual(gate.split([A, C], self.RUNS), ([A, C], []))
        gate = MinRuns(min_runs=20, min_failures=5, bypass=False)
        self.assertEqual(gate.split([A, C], self.RUNS), ([], [A, C]))


class UnionTest(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(Union().merge({A: 0.1}, {B: 0.2}), {A: 0.1, B: 0.2})

    def test_a_test_has_one_risk(self):
        with self.assertRaises(ValueError):
            Union().merge({A: 0.1}, {A: 0.2})


if __name__ == "__main__":
    unittest.main()
