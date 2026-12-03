import unittest

from simulate.accept import Result, judge
from simulate.levels import level_of
from simulate.sample import pick


def result(broken=0, **outcomes):
    return Result({k: v for k, v in outcomes.items()}, broken)


class Judge(unittest.TestCase):
    real = result(a="passed", b="passed", c="failed", d="passed")

    def verdict(self, first, second=None, limit=0.5):
        return judge(self.real, first, second or first, limit)

    def test_newly_failing_test_is_accepted(self):
        v = self.verdict(result(a="failed", b="passed", c="failed", d="passed"))
        self.assertEqual((v.reason, v.new_failures), ("accepted", ["a"]))

    def test_failure_already_in_the_real_commit_does_not_count(self):
        self.assertEqual(self.verdict(self.real).reason, "survived")

    def test_compile_error(self):
        self.assertEqual(self.verdict(result(broken=1, a="failed")).reason, "does not compile")

    def test_flaky(self):
        first = result(a="failed", b="passed", c="failed", d="passed")
        self.assertEqual(self.verdict(first, self.real).reason, "flaky")

    def test_too_broad(self):
        first = result(a="failed", b="failed", c="failed", d="failed")
        self.assertEqual(self.verdict(first, limit=0.5).reason, "breaks too much")


class Levels(unittest.TestCase):
    def test_rtdrive_folder_is_the_level(self):
        self.assertEqual(level_of("rtdrive", "test/system/test_a.c::t", "src/math/x.c"), "system")

    def test_cjson_utils_test_failing_from_core_is_downstream(self):
        test = "tests/old_utils_tests.c::merge_tests"
        self.assertEqual(level_of("cjson", test, "cJSON.c"), "downstream")
        self.assertEqual(level_of("cjson", test, "cJSON_Utils.c"), "unit")
        self.assertEqual(level_of("cjson", "tests/parse_value.c::t", "cJSON.c"), "unit")


class Pick(unittest.TestCase):
    pool = [{"sha": f"s{i}", "simulated": {"source_commit": f"c{i % 10}"}} for i in range(100)]
    commits = [f"c{i}" for i in range(10)]

    def test_share_of_the_result_is_simulated(self):
        self.assertEqual(len(pick(self.pool, self.commits, n_real=70, share=0.3)), 30)
        self.assertEqual(pick(self.pool, self.commits, n_real=70, share=0), [])

    def test_only_changes_made_from_training_commits(self):
        chosen = pick(self.pool, self.commits[:3], n_real=1000, share=0.5)
        self.assertEqual({c["simulated"]["source_commit"] for c in chosen}, {"c0", "c1", "c2"})
        self.assertEqual(len(chosen), 30)

    def test_same_seed_same_choice_and_bad_share(self):
        self.assertEqual(pick(self.pool, self.commits, 20, 0.2, seed=3),
                         pick(self.pool, self.commits, 20, 0.2, seed=3))
        with self.assertRaises(ValueError):
            pick(self.pool, self.commits, 20, 1.0)


if __name__ == "__main__":
    unittest.main()
