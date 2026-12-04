"""examples/tools/collect_zephyr.py: twister's report -> history rows."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "examples" / "tools"))
from collect_zephyr import CaseIds, results  # noqa: E402


class CollectTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        for app, code in (("tests/a", "ZTEST(s, test_one) { }\nZTEST(s, test_two) { }\n"),
                          ("tests/b", "ZTEST(s, test_one) { }\n")):
            (root / app / "src").mkdir(parents=True)
            (root / app / "src" / "main.c").write_text(code)
        self.ids = CaseIds(root, ["tests"])

    def suite(self, name, path, status="passed", reason="", **cases):
        return {"name": name, "path": path, "status": status, "reason": reason,
                "testcases": [{"identifier": f"{name}.s.{case}", "status": state, "execution_time": "0.5"}
                              for case, state in cases.items()]}

    def test_ids_join_configurations_and_the_nearest_file_wins(self):
        report = {"testsuites": [
            self.suite("x.default", "tests/a", one="passed", two="skipped"),
            self.suite("x.other", "tests/a", status="failed", one="failed", two="passed"),
            self.suite("y", "tests/b", one="passed", gone="passed")]}
        runs, complete, unmatched = results(report, self.ids)
        self.assertEqual([(r["test"], r["outcome"], r["duration_s"]) for r in runs], [
            ("tests/a/src/main.c::s.test_one", "failed", 1.0),
            ("tests/a/src/main.c::s.test_two", "passed", 0.5),
            ("tests/b/src/main.c::s.test_one", "passed", 0.5)])
        self.assertTrue(complete)
        self.assertEqual(unmatched, ["y.s.gone"])

    def test_parameter_sets_are_one_case(self):
        report = {"testsuites": [self.suite("y", "tests/b", **{"one[a/0]": "passed", "one[a/1]": "failed"})]}
        self.assertEqual([(r["outcome"], r["duration_s"]) for r in results(report, self.ids)[0]], [("failed", 1.0)])

    def test_a_configuration_that_does_not_build(self):
        report = {"testsuites": [self.suite("x", "tests/a", "error", "Build failure", one="blocked")]}
        self.assertEqual(results(report, self.ids), ([], False, []))


if __name__ == "__main__":
    unittest.main()
