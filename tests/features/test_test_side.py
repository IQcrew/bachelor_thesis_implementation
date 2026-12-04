import unittest

from tsel.modules.features.test_side import TestSide

from .helpers import case, context, row, run

U, S, X = "test/unit/test_a.c::one", "test/system/test_b.c::two", "tests/misc.c::three"


class TestSideTest(unittest.TestCase):
    def compute(self, runs=()):
        table = TestSide().compute(context(100, runs), [case(U), case(S), case(X)])
        return [row(table, test) for test in (U, S, X)]

    def test_level_from_the_folder(self):
        self.assertEqual([r["test_level"] for r in self.compute()], [0, 3, None])

    def test_duration_and_failures_from_older_runs(self):
        found = self.compute([run(U, 1, "failed", 2.0), run(U, 2, duration=4.0), run(U, 3, "failed", 9.0),
                              run(U, 200, "failed", 100.0)])[0]
        self.assertEqual((found["test_duration_s"], found["test_runs"], found["test_failures"],
                          found["test_failed_last"]), (4.0, 3, 2, 1))

    def test_runs_the_tool_chose_do_not_count(self):
        found = self.compute([run(U, 1), run(U, 2, "failed", selected_by_tool=True)])[0]
        self.assertEqual((found["test_failures"], found["test_failed_last"]), (0, 0))

    def test_a_new_test_is_missing_not_zero(self):
        found = self.compute()[0]
        self.assertEqual((found["test_duration_s"], found["test_failed_last"], found["test_runs"]),
                         (None, None, 0))

    def test_it_asks_for_the_runs(self):
        self.assertTrue(TestSide.uses_runs)


if __name__ == "__main__":
    unittest.main()
