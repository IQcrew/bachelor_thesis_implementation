import os
import subprocess
import tempfile
import unittest
from datetime import timezone
from pathlib import Path

from tsel import types as t
from tsel.hashing import content_hash
from tsel.times import format_time
from tsel.modules.vcs.git_cli import GitCli
from tsel.ports.vcs import VcsError

from .contract.helpers import day
from .contract.test_vcs import STEPS, VcsContract


class TempRepo:
    """A git repository that ignores the settings of the machine."""

    def __init__(self, case):
        tmp = tempfile.TemporaryDirectory()
        case.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "repo"
        self.path.mkdir()
        self.count = 0
        self.git("init", "--quiet", "--initial-branch=main")

    def git(self, *args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com",
                   GIT_COMMITTER_DATE=format_time(day(self.count)))
        return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=self.path, env=env,
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, files, message="change"):
        """Make the work tree hold exactly these files and commit it."""
        for old in self.git("ls-files", "-z").split("\0"):
            if old and old not in files:
                (self.path / old).unlink()
        for name, content in files.items():
            target = self.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        self.git("add", "--all")
        self.git("commit", "--quiet", "--allow-empty", "-m", message)
        self.count += 1
        return self.git("rev-parse", "HEAD")


class GitContractTest(VcsContract, unittest.TestCase):
    def make(self):
        repo = TempRepo(self)
        shas = [repo.commit(files) for files in STEPS]
        return GitCli(repo.path), shas


class GitCliTest(unittest.TestCase):
    def setUp(self):
        self.repo = TempRepo(self)
        self.vcs = GitCli(self.repo.path)

    def test_commit_info(self):
        sha = self.repo.commit({"a.c": "1\n"}, "first line\n\nbody č")
        (commit,) = self.vcs.main_commits("main")
        self.assertEqual(commit.sha, sha)
        self.assertEqual(commit.date, day(0))
        self.assertEqual(commit.date.tzinfo, timezone.utc)
        self.assertEqual(commit.message, "first line\n\nbody č")

    def test_main_commits_follow_first_parents(self):
        first = self.repo.commit({"a.c": "1\n"})
        self.repo.git("switch", "--quiet", "-c", "side")
        side = self.repo.commit({"a.c": "1\n", "side.c": "s\n"})
        self.repo.git("switch", "--quiet", "main")
        second = self.repo.commit({"a.c": "2\n"})
        self.repo.git("merge", "--quiet", "--no-ff", "-m", "merge", "side")
        merge = self.repo.git("rev-parse", "HEAD")
        commits = self.vcs.main_commits("main")
        self.assertEqual([c.sha for c in commits], [first, second, merge])
        everything = [c.sha for c in self.vcs.commits(first, merge)]       # a range has the side too
        self.assertEqual((sorted(everything), everything[-1]), (sorted([side, second, merge]), merge))
        self.assertEqual(commits[-1].parents, [second, side])
        self.assertEqual([f.path for f in self.vcs.diff(second, merge).files], ["side.c"])

    def test_hunks_and_patch(self):
        lines = [f"line {i}\n" for i in range(1, 21)]
        base = self.repo.commit({"a.c": "".join(lines)})
        lines[1] = "changed\n"          # replace line 2
        del lines[9]                    # delete line 10
        lines.append("added\n")
        head = self.repo.commit({"a.c": "".join(lines)})
        (file,) = self.vcs.diff(base, head).files
        self.assertEqual(file.hunks, [t.Hunk(2, 1, 2, 1), t.Hunk(10, 1, 9, 0), t.Hunk(20, 0, 20, 1)])
        self.assertTrue(file.patch.startswith("diff --git "))
        self.assertIn("\n line 1\n-line 2\n+changed\n", file.patch)

    def test_rename_space_and_non_ascii_paths(self):
        body = "".join(f"int v{i};\n" for i in range(20))
        base = self.repo.commit({"old name.c": body, "z.c": "z\n"})
        head = self.repo.commit({"dir/nový.c": body + "int w;\n", "z.c": "y\n"})
        files = {f.path: f for f in self.vcs.diff(base, head).files}
        renamed = files["dir/nový.c"]
        self.assertEqual((renamed.status, renamed.old_path), ("renamed", "old name.c"))
        self.assertEqual(renamed.hunks, [t.Hunk(20, 0, 21, 1)])
        self.assertEqual(files["z.c"].hunks, [t.Hunk(1, 1, 1, 1)])
        self.assertIn("+int w;", renamed.patch)
        self.assertNotIn("+int w;", files["z.c"].patch)

    def test_binary_files(self):
        base = self.repo.commit({"a.c": "1\n", "logo.bin": b"\x00\x01"})
        head = self.repo.commit({"a.c": "1\n", "logo.bin": b"\x00\x02"})
        (file,) = self.vcs.diff(base, head).files
        self.assertEqual((file.status, file.hunks), ("modified", []))
        self.assertEqual([f.path for f in self.vcs.files_at(head).files], ["a.c"])

    def test_bytes_that_are_not_utf8(self):
        sha = self.repo.commit({"a.c": b"// \xe8\r\nint a;\r\n"})
        (file,) = self.vcs.files_at(sha).files
        self.assertEqual(file.content, "// �\r\nint a;\r\n")
        self.assertEqual(file.content_hash, content_hash(b"// \xe8\r\nint a;\r\n"))

    def test_files_at_keeps_to_the_source_patterns(self):
        names = ["a.c", "a.h", "src/b.c", "src/deep/c.c", "test/t.c", "readme.md", "upper.C"]
        sha = self.repo.commit({name: name for name in names})

        def paths(*patterns):
            return sorted(f.path for f in GitCli(self.repo.path, list(patterns)).files_at(sha).files)

        self.assertEqual(paths("*.c"), ["a.c"])
        self.assertEqual(paths("src/**/*.c"), ["src/b.c", "src/deep/c.c"])
        self.assertEqual(paths("**/*.h", "test/*.c"), ["a.h", "test/t.c"])
        self.assertEqual(paths("src/**"), ["src/b.c", "src/deep/c.c"])

    def test_on_main_means_reachable_from_the_main_branch(self):
        first = self.repo.commit({"a.c": "1\n"})
        self.repo.git("switch", "--quiet", "-c", "side")
        side = self.repo.commit({"a.c": "2\n"})
        self.assertTrue(self.vcs.is_on_main(first))
        self.assertFalse(self.vcs.is_on_main(side))
        self.assertTrue(GitCli(self.repo.path, main_branch="side").is_on_main(side))
        with self.assertRaises(VcsError):
            GitCli(self.repo.path, main_branch="nope").is_on_main(first)
        self.repo.git("switch", "--quiet", "main")
        self.repo.git("merge", "--quiet", "--no-ff", "-m", "merge", "side")
        self.assertTrue(self.vcs.is_on_main(side))

    def test_missing_git_program(self):
        with self.assertRaises(VcsError):
            GitCli(self.repo.path, git="no-such-git")

    def test_repository_in_a_subfolder_is_refused(self):
        self.repo.commit({"sub/a.c": "1\n"})
        with self.assertRaises(VcsError):
            GitCli(self.repo.path / "sub")

    def test_errors(self):
        self.repo.commit({"a.c": "1\n"})
        with self.assertRaises(VcsError):
            self.vcs.commits("nope", "main")
        with self.assertRaises(VcsError):
            self.vcs.diff("nope", "main")
        with self.assertRaises(VcsError):
            self.vcs.files_at("--all")
        with self.assertRaises(VcsError):
            GitCli(self.repo.path / "missing")
