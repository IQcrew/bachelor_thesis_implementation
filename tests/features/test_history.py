import unittest

from tsel.modules.features.history import History

from .helpers import A, B, C, case, context, row, run


def history(**kw):
    return History(windows=[3, 10], days=[7, 28], **kw)


class HistoryTest(unittest.TestCase):
    def one(self, runs, n=100, **kw):
        return row(history(**kw).compute(context(n, runs), [case(A)]), A)

    def test_columns_follow_the_variant(self):
        table = history().compute(context(), [case(A), case(B)])
        self.assertEqual(table.columns, ["failure_rate_last_3", "failure_rate_last_10",
                                         "runs_last_7_days", "runs_last_28_days",
                                         "commits_since_failure"])
        self.assertEqual(table.tests, [A, B])

    def test_smoothed_failure_rate_over_the_last_runs(self):
        found = self.one([run(A, 1, "failed"), run(A, 2), run(A, 3), run(A, 4)])
        self.assertEqual(found["failure_rate_last_3"], 1 / 5)        # the failure fell out
        self.assertEqual(found["failure_rate_last_10"], 2 / 6)       # as many as there are

    def test_the_order_of_the_runs_does_not_matter(self):
        found = self.one([run(A, 4), run(A, 1, "failed"), run(A, 3), run(A, 2)])
        self.assertEqual(found["failure_rate_last_3"], 1 / 5)

    def test_activity_by_days(self):
        found = self.one([run(A, 10), run(A, 72), run(A, 93), run(A, 99)])
        self.assertEqual((found["runs_last_7_days"], found["runs_last_28_days"]), (2.0, 3.0))

    def test_commits_since_the_last_failure(self):
        self.assertEqual(self.one([run(A, 99, "failed")])["commits_since_failure"], 1.0)
        found = self.one([run(A, 40, "failed"), run(A, 90, "failed"), run(A, 95)])
        self.assertEqual(found["commits_since_failure"], 10.0)
        self.assertIsNone(self.one([run(A, 95)])["commits_since_failure"])

    def test_change_that_is_not_in_the_commit_list(self):
        ctx = context(100, [run(A, 98, "failed")], commits=[f"c{i}" for i in range(100)])
        self.assertEqual(row(history().compute(ctx, [case(A)]), A)["commits_since_failure"], 2.0)

    def test_failure_on_a_commit_that_is_not_listed(self):
        # c91 is not on the listed line: it counts from the newest listed commit run before it
        commits = [f"c{i}" for i in range(101) if i != 91]
        ctx = context(100, [run(A, 90), run(A, 91, "failed")], commits=commits)
        self.assertEqual(row(history().compute(ctx, [case(A)]), A)["commits_since_failure"], 9.0)

    def test_no_runs(self):
        self.assertEqual(self.one([]), {"failure_rate_last_3": None, "failure_rate_last_10": None,
                                        "runs_last_7_days": 0.0, "runs_last_28_days": 0.0,
                                        "commits_since_failure": None})

    def test_only_older_runs_the_tool_did_not_choose_on_main(self):
        left_out = [run(A, 98, "failed", selected_by_tool=True), run(A, 98, "failed", provisional=True),
                    run(A, 100, "failed"), run(A, 101, "failed"), run(B, 98, "failed")]
        self.assertEqual(self.one(left_out), self.one([]))


class LittleHistoryTest(unittest.TestCase):
    RUNS = ([run(A, i, "failed" if i == 1 else "passed") for i in range(1, 5)]       # rate 2/6
            + [run(B, i) for i in range(1, 3)] * 1                                    # little
            + [run("test/a.c::other", i) for i in range(1, 5)])

    def table(self, little, tests=(A, B, C, "test/a.c::other")):
        provider = History(windows=[10], days=[7], min_runs=4, little=little)
        return provider.compute(context(10, self.RUNS), [case(x) for x in tests])

    def test_bypass_computes_what_there_is(self):
        self.assertEqual(row(self.table("bypass"), B)["failure_rate_last_10"], 1 / 4)
        self.assertNotIn("history_runs", self.table("bypass").columns)

    def test_empty_leaves_the_rates_missing(self):
        table = self.table("empty")
        self.assertIsNone(row(table, B)["failure_rate_last_10"])
        self.assertEqual(row(table, B)["runs_last_7_days"], 0.0)
        self.assertEqual(row(table, A)["failure_rate_last_10"], 2 / 6)

    def test_filled_with_median_or_mean_of_the_tests_with_enough_history(self):
        runs = self.RUNS + [run(C, i, "failed") for i in range(1, 5)]       # rate 5/6
        for little, expected in (("median", 2 / 6), ("mean", (2 / 6 + 1 / 6 + 5 / 6) / 3)):
            with self.subTest(little):
                provider = History(windows=[10], days=[7], min_runs=4, little=little)
                tests = [A, B, C, "test/a.c::other"]
                table = provider.compute(context(10, runs), [case(x) for x in tests])
                self.assertAlmostEqual(row(table, B)["failure_rate_last_10"], expected)
                self.assertEqual([row(table, x)["history_runs"] for x in tests], [4.0, 2.0, 4.0, 4.0])

    def test_nothing_to_fill_from(self):
        table = self.table("median", [B, C])
        self.assertEqual([row(table, x)["failure_rate_last_10"] for x in (B, C)], [None, None])

    def test_unknown_variant(self):
        with self.assertRaises(ValueError):
            History(windows=[10], days=[7], little="guess")


if __name__ == "__main__":
    unittest.main()
