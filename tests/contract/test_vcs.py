import unittest

from tsel.hashing import content_hash
from tsel.ports.vcs import VcsError

from .. import fakes
from .helpers import day, plain

# Three commits on main: two files, one changed, then one deleted and one added.
STEPS = [
    {"a.c": "int a;\nint b;\n", "gone.c": "int g;\n"},
    {"a.c": "int a;\nint c;\n", "gone.c": "int g;\n"},
    {"a.c": "int a;\nint c;\n", "dir/new.c": 'char *s = "žluť";\n'},
]


class VcsContract:
    """make() returns (vcs, [sha of each of STEPS])."""

    def test_commit_ranges(self):
        vcs, shas = self.make()
        commits = [plain(self, c) for c in vcs.commits("", shas[2])]
        self.assertEqual([c.sha for c in commits], shas)
        self.assertEqual([c.parents for c in commits], [[], [shas[0]], [shas[1]]])
        self.assertEqual([c.sha for c in vcs.commits(shas[0], shas[2])], shas[1:])
        self.assertEqual(vcs.commits(shas[2], shas[2]), [])
        self.assertEqual(vcs.main_commits(shas[1]), commits[:2])

    def test_commit(self):
        vcs, shas = self.make()
        self.assertEqual(plain(self, vcs.commit(shas[1])), vcs.commits("", shas[2])[1])

    def test_is_on_main(self):
        vcs, shas = self.make()
        self.assertTrue(all(vcs.is_on_main(sha) for sha in shas))

    def test_diff(self):
        vcs, shas = self.make()
        diff = plain(self, vcs.diff(shas[0], shas[1]))
        self.assertEqual([(f.path, f.status) for f in diff.files], [("a.c", "modified")])
        diff = vcs.diff(shas[1], shas[2])
        self.assertEqual({(f.path, f.status) for f in diff.files},
                         {("dir/new.c", "added"), ("gone.c", "deleted")})
        self.assertEqual(vcs.diff(shas[1], shas[1]).files, [])

    def test_diff_from_nothing(self):
        vcs, shas = self.make()
        diff = vcs.diff("", shas[0])
        self.assertEqual({(f.path, f.status) for f in diff.files},
                         {("a.c", "added"), ("gone.c", "added")})

    def test_files_at(self):
        vcs, shas = self.make()
        for sha, files in zip(shas, STEPS):
            tree = plain(self, vcs.files_at(sha))
            self.assertEqual({f.path: f.content for f in tree.files}, files)
            for f in tree.files:
                self.assertEqual(f.content_hash, content_hash(f.content.encode("utf-8")))

    def test_unknown_revision(self):
        vcs, shas = self.make()
        calls = {
            "commits": lambda: vcs.commits("nope", shas[0]),
            "main_commits": lambda: vcs.main_commits("nope"),
            "commit": lambda: vcs.commit("nope"),
            "is_on_main": lambda: vcs.is_on_main("nope"),
            "diff": lambda: vcs.diff("nope", shas[0]),
            "files_at": lambda: vcs.files_at("nope"),
        }
        for name, call in calls.items():
            with self.subTest(name), self.assertRaises(VcsError):
                call()


class FakeVcsTest(VcsContract, unittest.TestCase):
    def make(self):
        shas = ["s0", "s1", "s2"]
        return fakes.FakeVcs([(s, day(i), f) for i, (s, f) in enumerate(zip(shas, STEPS))]), shas
