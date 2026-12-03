"""The git side of the generator: read real commits, write simulated ones.

A simulated change is a real git commit beside the main branch, kept by a ref under
refs/sim/, so the tool can diff and read it like any other. The working tree, the
index and the branches are not touched.
"""
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

_AUTHOR = {"NAME": "tsel simulator", "EMAIL": "simulator@localhost"}
_HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", re.MULTILINE)


@dataclass(frozen=True)
class Commit:
    sha: str
    parent: str | None     # first parent
    date: datetime
    subject: str


class Repo:
    def __init__(self, path: Path | str):
        self.path = Path(path)

    def _git(self, *args: str, stdin: bytes | None = None, env: dict | None = None) -> bytes:
        return subprocess.run(["git", "-C", str(self.path), *args], check=True, input=stdin,
                              capture_output=True, env={**os.environ, **(env or {})}).stdout

    def _text(self, *args: str, **kw) -> str:
        return self._git(*args, **kw).decode("utf-8", "replace").strip()

    def first_parent_commits(self) -> list[Commit]:
        """The main line up to HEAD, oldest first."""
        log = self._text("log", "--first-parent", "--reverse", "--format=%H|%P|%cI|%s", "HEAD")
        commits = []
        for line in log.splitlines():
            sha, parents, date, subject = line.split("|", 3)
            commits.append(Commit(sha, parents.split()[0] if parents else None,
                                  datetime.fromisoformat(date).astimezone(timezone.utc), subject))
        return commits

    def changed_files(self, old: str, new: str) -> list[str]:
        return self._text("diff", "--name-only", "--no-renames", old, new).splitlines()

    def changed_lines(self, old: str, new: str, path: str) -> set[int]:
        """Lines of the new version that the change added or modified."""
        diff = self._git("diff", "-U0", "--no-ext-diff", old, new, "--", path).decode("utf-8", "replace")
        return {line for start, count in _HUNK.findall(diff)
                for line in range(int(start), int(start) + int(count or 1))}

    def read(self, commit: str, path: str) -> bytes | None:
        try:
            return self._git("cat-file", "blob", f"{commit}:{path}")
        except subprocess.CalledProcessError:
            return None

    def write_commit(self, tree_of: str, files: dict[str, bytes | None], parent: str,
                     date: datetime, message: str) -> str:
        """The tree of `tree_of` with `files` replaced (None = deleted). Same input, same id."""
        with tempfile.TemporaryDirectory() as temp:
            env = {"GIT_INDEX_FILE": str(Path(temp) / "index")}
            self._git("read-tree", tree_of, env=env)
            for path, content in files.items():
                if content is None:
                    self._git("update-index", "--force-remove", "--", path, env=env)
                    continue
                blob = self._text("hash-object", "-w", "--stdin", "--no-filters", stdin=content)
                self._git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
            tree = self._text("write-tree", env=env)
        who = {f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
               for key, value in {**_AUTHOR, "DATE": date.isoformat()}.items()}
        return self._text("-c", "commit.gpgsign=false", "commit-tree", tree, "-p", parent,
                          "-m", message, env=who)

    def keep(self, sha: str) -> None:
        self._git("update-ref", f"refs/sim/{sha}", sha)

    def drop_kept(self) -> None:
        for ref in self._text("for-each-ref", "--format=%(refname)", "refs/sim/").splitlines():
            self._git("update-ref", "-d", ref)
