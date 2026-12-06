"""`tsel evaluate` end to end on a small history of the mini C project, with a simulated change."""
import json
import unittest

from tsel import types as t
from tsel.pipelines.evaluate_folds import new_failures, split_blocks, split_commits
from tsel.pipelines.evaluate_settings import COMPARISONS
from tsel.pipelines.fractions import by_count, by_time
from tsel.pipelines.simulated import pick_simulated

from ..pipelines.test_cli import FILES, MINI, CommandLineTest


class SplitTest(unittest.TestCase):
    def test_the_last_share_is_held_out(self):
        self.assertEqual(split_commits(list("abcdefghij"), 0.2), (list("abcdefgh"), list("ij")))
        with self.assertRaises(ValueError):
            split_commits(["a"], 0.2)
        with self.assertRaises(ValueError):
            split_commits(list("abc"), 1.0)

    def test_blocks_follow_each_other_and_train_on_all_before(self):
        folds = split_blocks(list("abcdefghij"), 0.7, 3)
        self.assertEqual([("".join(a), "".join(b)) for a, b in folds],
                         [("abc", "de"), ("abcde", "fg"), ("abcdefg", "hij")])
        self.assertEqual(split_blocks(list("abcd"), 0.5, 1), [(["a", "b"], ["c", "d"])])
        with self.assertRaises(ValueError):
            split_blocks(list("abcd"), 0.5, 3)

    def test_a_fraction_of_an_order(self):
        order = ["a", "b", "c", "d"]
        self.assertEqual(by_count(order, 50, 4), ["a", "b"])
        self.assertEqual(by_count(order, 1, 4), ["a"])          # at least one test
        self.assertEqual(by_count(["a"], 100, 4), ["a"])        # an order may name fewer tests
        self.assertEqual(by_time(order, {"a": 3, "b": 9, "c": 1, "d": 1}, 25), ["a"])
        self.assertEqual(by_time(order, {"a": 9, "b": 1, "c": 1, "d": 1}, 25), ["b", "c", "d"])

    def test_new_failures_did_not_fail_the_time_before(self):
        commits = [{"a": False, "b": True}, {"a": True, "b": True}, {"b": False}, {"a": True, "b": True}]
        self.assertEqual(new_failures(commits), [{"b"}, {"a"}, set(), {"b"}])

    def test_simulated_changes_of_training_commits_only(self):
        pool = [t.SimulatedChange(str(i), "p", "abc"[i % 3], []) for i in range(30)]
        picked = pick_simulated(pool, {"a", "b"}, n_real=30, share=0.25)
        self.assertEqual(len(picked), 10)
        self.assertLessEqual({c.source_commit for c in picked}, {"a", "b"})
        self.assertEqual(pick_simulated(pool, {"a"}, 30, 0.0), [])
        self.assertEqual(len(pick_simulated(pool, {"a"}, 30, 0.9)), 10)
        with self.assertRaises(ValueError):
            pick_simulated(pool, {"a"}, 30, 1.0)


class EvaluateTest(CommandLineTest):
    def test_evaluate(self):
        self.init()
        broken = dict(FILES)
        broken["src/uart.c"] = (MINI / "changes" / "uart_real_change.c").read_text(encoding="utf-8")
        shas = [self.first, self.change, self.comment]
        for step in range(5):
            broken["src/util.c"] = FILES["src/util.c"] + f"\nint extra_{step}(void) {{ return {step}; }}\n"
            shas.append(self.repo.commit(broken))
        self.repo.git("switch", "--quiet", "-c", "sim", shas[1])
        sim = self.repo.commit(dict(FILES, **{"src/util.c": "int is_even(int n) { return n; }\n"}))
        self.repo.git("update-ref", f"refs/sim/{sim}", sim)
        self.repo.git("switch", "--quiet", "main")

        failing = {shas[2]: ("test_parity",), shas[6]: ("test_parity",), shas[7]: ("test_parity",)}
        entry = lambda sha, n, failed: {"sha": sha, "date": f"2030-01-{n:02d}T00:00:00Z",
                                        "full_run": True, "runs": self.runs(failed)}
        history, simulated = self.folder / "history.json", self.folder / "sim.json"
        history.write_text(json.dumps({"commits": [
            entry(sha, n + 1, failing.get(sha, ())) for n, sha in enumerate(shas)]}), encoding="utf-8")
        simulated.write_text(json.dumps({"commits": [
            dict(entry(sim, 2, ("test_parity",)), parent=shas[1],
                 simulated={"source_commit": shas[1], "new_failures": []})]}), encoding="utf-8")

        out = self.folder / "report"
        text = self.tsel("evaluate", "--ws", self.ws, "--history", history, "--simulated", simulated,
                         "--test-share", "0.25", "--budgets", "20,100", "--out", out)
        data = json.loads((out / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(set(data), {"methods", "budget", "min_failures", "theta_lo", "little_history",
                                     "inputs", "simulated", "exploration", "together",
                                     "fractions by count", "fractions by time", "preprocessing", "campaign_score",
                                     "average"})
        self.assertEqual(len(data["preprocessing"]), 8)
        self.assertEqual([r["method"] for r in data["campaign_score"]],
                         [label for label, _ in COMPARISONS["campaign_score"]])
        self.assertEqual(len(data["campaign_score"]), 17)
        rows = {r["method"]: r for r in data["methods"]}
        self.assertEqual((rows["run all"]["changes"], rows["run all"]["failures"],
                          rows["run all"]["caught"], rows["run all"]["new_failures"]), (2, 2, 2, 1))
        self.assertIn("model (xgboost)", rows)
        parts = {r["method"]: r for r in data["fractions by count"]}
        whole = parts["100 %: final output"]
        self.assertEqual((whole["recall"], whole["fn"], whole["tn"], whole["tests_share"]), (1.0, 0, 0, 1.0))
        self.assertLess(parts["1 %: final output"]["tests_share"], 0.5)
        together = {r["method"]: r for r in data["together"]}
        # the union runs at least what each of its two parts runs
        self.assertGreaterEqual(together["today + static reach"]["tests"],
                                max(together["today"]["tests"], together["static analysis alone"]["tests"]))
        self.assertGreaterEqual(together["today + static reach"]["caught"],
                                max(together["today"]["caught"], together["static analysis alone"]["caught"]))
        self.assertIn("proposed + static reach, within the budget", together)
        self.assertGreater(rows["static analysis, all reached"]["changes"], 0)
        # one label's text is part of another's ("0% asked" in "10% asked")
        self.assertIn("xgboost, 10% asked, 14% used (1), weight 0.5",
                      [r["method"] for r in data["simulated"]])
        self.assertIn("6 training and 2 held-out commits, 2 failures held out (1 new), 2 failing commits, 1 simulated", text)
        out = self.folder / "rolling"
        text = self.tsel("evaluate", "--ws", self.ws, "--history", history, "--simulated", simulated,
                         "--test-share", "0.75", "--blocks", "3", "--budgets", "100", "--out", out)
        rows = {r["method"]: r for r in json.loads((out / "results.json").read_text(encoding="utf-8"))["methods"]}
        # pooled over the blocks: every held-out commit once
        self.assertEqual((rows["run all"]["changes"], rows["run all"]["caught"]), (6, 3))
        self.assertIn("3 blocks", text)
        # evaluating leaves the workspace's history, rounds and models alone
        self.assertEqual((self.ws / "data" / "test_runs.jsonl").read_text(), "")
        self.assertEqual([p.name for p in (self.ws / "data" / "models").iterdir()], [".gitkeep"])


del CommandLineTest     # its own tests run in tests.pipelines

if __name__ == "__main__":
    unittest.main()
