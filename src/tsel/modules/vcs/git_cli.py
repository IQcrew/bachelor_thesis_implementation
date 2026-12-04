"""VersionControl by running the git program. Only plumbing output is parsed."""
import re
import shutil
import subprocess
from pathlib import Path

from ...hashing import content_hash
from ...patterns import matcher
from ...ports.vcs import VcsError
from ...types import CommitInfo, Diff, FileDiff, Hunk, SourceFile, SourceTree
from ...times import parse_time

STATUS = {"A": "added", "D": "deleted", "M": "modified", "T": "modified", "R": "renamed"}
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", re.MULTILINE)


def _text(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


class GitCli:
    name, version = "git_cli", "1"

    def __init__(self, repo: Path | str, patterns: list[str] | None = None,
                 main_branch: str = "main", git: str = "git", lister=None):
        """patterns: the source and test files; None = all. lister: a FileLister that says it
        instead of the patterns. diff() is not filtered."""
        self.lister = lister
        self.repo = Path(repo)
        self.main_branch = main_branch
        self.matches = matcher(patterns) if patterns is not None else lambda path: True
        self.git = shutil.which(git)
        if not self.git:
            raise VcsError(f"git not found: {git}")
        if not self.repo.is_dir():
            raise VcsError(f"no such folder: {self.repo}")
        if self._run("rev-parse", "--show-prefix").strip():
            raise VcsError(f"{self.repo} is inside a repository, give its top folder")

    @classmethod
    def from_settings(cls, config, lister=None):
        project = config.project
        return cls(config.repo_path, project.sources + project.tests, project.main_branch, lister=lister)

    def _call(self, args, stdin: bytes = b"", allowed=(0,)) -> subprocess.CompletedProcess:
        command = [self.git, "-C", str(self.repo), "-c", "i18n.logOutputEncoding=utf-8", *args]
        try:
            result = subprocess.run(command, input=stdin, capture_output=True)
        except OSError as error:
            raise VcsError(f"git cannot be started: {error}") from error
        if result.returncode not in allowed:
            raise VcsError(f"git {' '.join(args)}: {_text(result.stderr).strip()}")
        return result

    def _run(self, *args: str, stdin: bytes = b"") -> bytes:
        return self._call(args, stdin).stdout

    def _resolve(self, rev: str) -> str:
        """Full id of a commit; also keeps a revision from being read as an option."""
        out = self._run("rev-parse", "--verify", "--end-of-options", rev + "^{commit}")
        return _text(out).strip()

    def commits(self, base: str, head: str) -> list[CommitInfo]:
        head = self._resolve(head)
        rng = f"{self._resolve(base)}..{head}" if base else head
        return self._log("--topo-order", "--reverse", rng)

    def main_commits(self, until: str) -> list[CommitInfo]:
        """First parents only: a merged side branch shows up as its merge commit."""
        return self._log("--first-parent", "--reverse", self._resolve(until))

    def commit(self, sha: str) -> CommitInfo:
        return self._log("--no-walk", self._resolve(sha))[0]

    def is_on_main(self, commit: str) -> bool:
        sha, main = self._resolve(commit), self._resolve(self.main_branch)
        return self._call(("merge-base", "--is-ancestor", sha, main), allowed=(0, 1)).returncode == 0

    def _log(self, *args: str) -> list[CommitInfo]:
        out = self._run("log", "-z", "--format=%H%x00%P%x00%cI%x00%B", *args, "--")
        parts = _text(out).split("\0")
        return [CommitInfo(sha, parents.split(), parse_time(date), message.rstrip("\n"))
                for sha, parents, date, message in zip(*[iter(parts)] * 4)]

    def diff(self, base: str, head: str) -> Diff:
        old = self._resolve(base) if base else _text(self._run("hash-object", "-t", "tree", "--stdin")).strip()
        new = self._resolve(head)

        def tree_diff(*options):
            return self._run("diff-tree", "-r", "-M", "--no-ext-diff", "--no-textconv", *options, old, new)

        names = iter(_text(tree_diff("--name-status", "-z")).split("\0"))
        changed_lines = self._sections(tree_diff("-p", "-U0"))
        patches = self._sections(tree_diff("-p", "-U3"))
        files = []
        for status in names:
            if not status:
                continue
            old_path = next(names) if status[0] == "R" else None
            path = next(names)
            count = 2 if status[0] == "T" else 1     # a type change is printed as delete + add
            hunks = [Hunk(int(a), int(b or 1), int(c), int(d or 1))
                     for _ in range(count) for a, b, c, d in HUNK.findall(next(changed_lines))]
            patch = "".join(next(patches) for _ in range(count))
            files.append(FileDiff(path, STATUS[status[0]], old_path, hunks, patch))
        return Diff(base and old, new, files)

    @staticmethod
    def _sections(patch: bytes):
        """The patch of each file, in the order of --name-status."""
        return iter(part for part in re.split(r"(?m)^(?=diff --git )", _text(patch)) if part)

    def files_at(self, commit: str) -> SourceTree:
        """Text files only; binary files, links and submodules are left out."""
        sha = self._resolve(commit)
        entries = []
        for entry in self._run("ls-tree", "-r", "-z", "--full-tree", sha).split(b"\0"):
            if not entry:
                continue
            info, path = entry.split(b"\t", 1)
            mode, _, oid = info.split()
            if mode.startswith(b"100"):
                entries.append((_text(path), oid))
        if self.lister:
            listed = self.lister.list_files([path for path, _ in entries])
            names = {*listed.sources, *listed.tests}
        else:
            names = {path for path, _ in entries if self.matches(path)}
        wanted = [(path, oid) for path, oid in entries if path in names]
        blobs = self._run("cat-file", "--batch", stdin=b"".join(oid + b"\n" for _, oid in wanted))
        files, at = [], 0
        for path, _ in wanted:                       # "<oid> blob <size>\n<content>\n"
            start = blobs.index(b"\n", at) + 1
            size = int(blobs[at:start].split()[2])
            data, at = blobs[start:start + size], start + size + 1
            if b"\0" not in data:
                files.append(SourceFile(path, _text(data), content_hash(data)))
        return SourceTree(sha, files)
