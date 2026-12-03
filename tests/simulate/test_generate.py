"""End to end on a tiny project: real git, real compiler."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from simulate.generate import generate
from simulate.repo import Repo
from tsel.modules.history.history_json import HistoryJson

PROJECT = {
    "tests": r"^test/unit/test_[^/]+\.c$",
    "sources": r"^src/[^/]+\.c$",
    "includes": ["src"],
    "flags": ["-std=c11"],
    "extra": [],
}

LIB_V1 = "int add(int a, int b)\n{\n    return a;\n}\n"
LIB_V2 = "int add(int a, int b)\n{\n    return a + b;\n}\n"
TEST = r'''#include <stdio.h>
int add(int a, int b);
#define T_RUN(name) do { printf("TSEL|start|%s\n", #name); \
    printf("TSEL|end|%s|%s|0.0\n", #name, name() ? "passed" : "failed"); } while (0)
static int test_add(void) { return add(2, 3) == 5; }
static int test_zero(void) { return add(0, 0) == 0; }
int main(void) { T_RUN(test_add); T_RUN(test_zero); return 0; }
'''
TEST_V1 = TEST.replace("add(2, 3) == 5", "add(2, 0) == 2")


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t",
                           "-c", "core.autocrlf=false", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


@unittest.skipUnless(shutil.which("gcc") and shutil.which("git"), "needs gcc and git")
class Generate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "tiny"
        (self.repo / "src").mkdir(parents=True)
        (self.repo / "test" / "unit").mkdir(parents=True)
        git(self.repo, "init", "-b", "main")
        self.first = self.commit(LIB_V1, TEST_V1, "start")
        self.second = self.commit(LIB_V2, TEST, "fix add")

    def commit(self, lib, test, message):
        (self.repo / "src" / "lib.c").write_text(lib, newline="\n")
        (self.repo / "test" / "unit" / "test_lib.c").write_text(test, newline="\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-m", message)
        return git(self.repo, "rev-parse", "HEAD")

    def run_it(self):
        return generate("tiny", PROJECT, self.repo, self.root / "work", count=10, jobs=2, seed=1)

    def test_changes_are_commits_beside_main_that_really_fail(self):
        before = git(self.repo, "rev-parse", "HEAD"), git(self.repo, "status", "--porcelain")
        report = self.run_it()
        entries = report.entries
        self.assertEqual(before, (git(self.repo, "rev-parse", "HEAD"),
                                  git(self.repo, "status", "--porcelain")))
        kinds = {e["simulated"]["kind"] for e in entries}
        self.assertEqual(kinds, {"fault", "undone_fix"})
        for e in entries:
            self.assertEqual(e["simulated"]["new_failures"], ["test/unit/test_lib.c::test_add"])
            self.assertEqual(git(self.repo, "rev-parse", e["sha"] + "^"), e["parent"])
            self.assertNotIn(e["sha"], git(self.repo, "rev-list", "main").split())
        undone = next(e for e in entries if e["simulated"]["kind"] == "undone_fix")
        self.assertEqual(undone["parent"], self.second)
        self.assertEqual(git(self.repo, "show", undone["sha"] + ":src/lib.c"), LIB_V1.strip())
        fault = next(e for e in entries if e["simulated"]["kind"] == "fault")
        self.assertEqual(fault["parent"], self.first)     # real change plus the fault
        self.assertEqual(sum(report.tried.values()), len(entries) + report.rejected_total)

    def test_repeatable_and_readable_as_history(self):
        first, second = self.run_it().entries, self.run_it().entries
        self.assertEqual([e["sha"] for e in first], [e["sha"] for e in second])
        path = self.root / "tiny.simulated.json"
        path.write_text(json.dumps({"commits": first}))
        self.assertEqual(len(HistoryJson(path).commits()), len(first))

    def test_changed_lines(self):
        repo = Repo(self.repo)
        self.assertEqual(repo.changed_lines(self.first, self.second, "src/lib.c"), {3})


if __name__ == "__main__":
    unittest.main()
