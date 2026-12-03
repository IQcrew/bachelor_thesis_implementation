"""Generate rtdrive as a finished library whose pull requests change source code.

The first commit holds the whole library and its tests (the last state of make_rtdrive.py).
Then follow 120 pull requests of one small change each, in src/ only:
  tidy      a rewrite that behaves as before
  change    one changed line that no test notices
  bug       one changed line that makes a test fail
  fix       the line of an open bug put back (at once, or one or two changes later)
Exactly NEW_TEST_AT of them also add a test, which was held back from the first commit.
Every commit is built and tested here, so each is of the kind it was made as.
Commit messages do not tell the kind apart, except "fix". Same seed, same commits.

    python make_rtdrive_steady.py [--out ../rtdrive] [--seed 1] [--force]
"""
import argparse
import datetime as dt
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
import collect_history
import make_rtdrive
from simulate.accept import Result
from simulate.faults import apply, find_faults
from simulate.repo import Repo

HERE = Path(__file__).resolve().parent
PROJECT = collect_history.PROJECTS["rtdrive"]
CHANGES = 120
NEW_TEST_AT = (40, 90)
HELD_BACK = (("test/unit/test_control.c", -1), ("test/driver/test_gpio.c", -1))
BUG_SHARE = 0.19            # of the changes while no bug is open
FIX_NOW = 0.6               # an open bug is fixed by the next change
CHANGE_SHARE = 0.25         # of the other changes
MAX_FAIL_FRACTION = 0.5

# behaviour stays: more parentheses around a value or a condition
_TIDY = [re.compile(p) for p in (
    r"^(\s*return )(?!\()([^;]+)(;\s*)$",
    r"^(\s*(?:[A-Za-z_]\w*)(?:(?:->|\.)\w+|\[[^\]]*\])* = )(?![({])([^;{}]*[-+*/&|<>?][^;{}]*)(;\s*)$",
    r"^(\s*(?:\} else )?if \()(?!\()(.*(?:[<>=!]=|&&|\|\|| [<>] ).*)(\) \{\s*)$",
)]


def tidy_lines(text: str) -> list[tuple[int, str]]:
    found = []
    for number, line in enumerate(text.split("\n"), 1):
        for pattern in _TIDY:
            match = pattern.match(line)
            if match and "//" not in line and "/*" not in line:
                found.append((number, f"{match[1]}({match[2]}){match[3]}"))
    return found


def function_at(text: str, line: int) -> str:
    """The name of the function a line is in, for the commit message."""
    for above in reversed(text.split("\n")[:line]):
        match = re.match(r"^[A-Za-z_][\w \*]*?\b([A-Za-z_]\w*)\(", above)
        if match:
            return match[1]
    return "the module"


def take_test(text: str, which: int) -> tuple[str, str]:
    """(the file without one of its tests, the name of that test)."""
    names = re.findall(r"T_RUN\((\w+)\);", text)
    name = names[which]
    without = re.sub(rf"\nstatic void {name}\(void\)\n\{{\n.*?\n\}}\n", "", text, count=1, flags=re.S)
    without = re.sub(rf"\n[ \t]*T_RUN\({name}\);", "", without, count=1)
    if name in without:
        sys.exit(f"cannot take {name} out")
    return without, name


class Builder:
    """Builds a commit in one folder that is kept: only changed files are compiled again, and the
    test programs are linked and run side by side. Gives what simulate.run.Build gives."""

    def __init__(self, cc: str, repo: Repo, root: Path):
        self.cc, self.repo, self.root, self.sha = cc, repo, root, None
        self.includes = [arg for inc in PROJECT["includes"] for arg in ("-I", inc)]
        self.stale = set()                      # sources whose object does not match the file

    @staticmethod
    def obj(source: str) -> str:
        return "_obj/" + source.replace("/", "_")[:-2] + ".o"

    def cc_run(self, args: list[str]) -> bool:
        return subprocess.run([self.cc, *args], cwd=self.root, capture_output=True).returncode == 0

    def run(self, sha: str) -> tuple[Result, int]:
        if self.sha is None:
            shutil.rmtree(self.root, ignore_errors=True)
            collect_history.checkout(self.repo.path, sha, self.root)
            (self.root / "_obj").mkdir()
            changed = collect_history.tree_files(self.root)
        else:
            changed = self.repo.changed_files(self.sha, sha)
            for path in changed:
                (self.root / path).write_bytes(self.repo.read(sha, path))
        self.sha = sha
        files = collect_history.tree_files(self.root)
        tests = [f for f in files if re.match(PROJECT["tests"], f)]
        sources = [f for f in files if re.match(PROJECT["sources"], f)]
        self.stale |= {f for f in changed if f in sources or f in tests}
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            def compile_one(source):
                ok = self.cc_run([*PROJECT["flags"], *self.includes, "-c", source, "-o", self.obj(source)])
                return source, ok
            todo = sorted(self.stale)
            broken = [source for source, ok in pool.map(compile_one, todo) if not ok]
            if broken:
                return Result({}), len(broken)
            relink = tests if self.stale & set(sources) else sorted(self.stale)
            self.stale = set()
            objects = [self.obj(s) for s in sources]

            def link(test):
                return self.cc_run([self.obj(test), *objects, "-o", self.obj(test)[:-2] + ".exe", "-lm"])
            if not all(pool.map(link, relink)):
                self.stale = set(relink)
                return Result({}), 1

            def execute(test):
                return test, collect_history.run_program(self.root, test, self.obj(test)[:-2] + ".exe")
            outcomes = {f"{test}::{name}": outcome for test, found in pool.map(execute, tests)
                        for name, (outcome, _) in found.items()}
        return Result(outcomes), 0


class Generator:
    def __init__(self, repo: Path, work: Path, seed: int, cc: str):
        self.repo = Repo(repo)
        self.builder = Builder(cc, self.repo, work / "tree")
        self.rng = random.Random(seed)
        self.when = dt.datetime(2025, 9, 1, 9, 0, tzinfo=dt.timezone.utc)

    def write_first(self) -> dict[str, str]:
        """The first commit; returns the full test files that were cut."""
        commits = make_rtdrive.read_commits()
        order = {key: i for i, (key, _) in enumerate(commits)}
        files, full = {}, {}
        for path in sorted(make_rtdrive.TEMPLATE.rglob("*")):
            if path.is_file():
                rel = path.relative_to(make_rtdrive.TEMPLATE).as_posix()
                content = make_rtdrive.render(path.read_text("utf-8"), rel, len(order) - 1, order, set())
                if content is not None:
                    files[rel] = content.replace("@SIN_TABLE@", make_rtdrive.sine_table())
        for rel, which in HELD_BACK:
            full[rel] = files[rel]
            files[rel], _ = take_test(files[rel], which)
        self.repo.path.mkdir(parents=True)
        make_rtdrive.git(self.repo.path, "init", "-q", "-b", "main")
        make_rtdrive.git(self.repo.path, "config", "core.autocrlf", "false")
        for rel, content in files.items():
            target = self.repo.path / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
        env = os.environ | {
            f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
            for key, value in (("NAME", make_rtdrive.AUTHOR[0]), ("EMAIL", make_rtdrive.AUTHOR[1]),
                               ("DATE", self.when.isoformat()))}
        make_rtdrive.git(self.repo.path, "add", "-A")
        make_rtdrive.git(self.repo.path, "-c", "commit.gpgsign=false", "commit", "-q", "-m",
                         "Library and tests", env=env)
        return full

    def head(self) -> str:
        return self.repo._text("rev-parse", "HEAD")

    def read(self, path: str) -> str:
        return self.repo.read("HEAD", path).decode("utf-8")

    def run(self, sha: str):
        return self.builder.run(sha)

    def candidate(self, files: dict[str, str], message: str):
        """(commit beside main, number of tests, failed tests), or None if it does not build."""
        head = self.head()
        sha = self.repo.write_commit(head, {p: t.encode("utf-8") for p, t in files.items()},
                                     head, self.when, message)
        result, broken = self.run(sha)
        if broken or not result.outcomes:
            return None
        return sha, len(result.outcomes), sorted(t for t, o in result.outcomes.items() if o == "failed")

    def accept(self, sha: str) -> None:
        self.repo._git("update-ref", "refs/heads/main", sha)
        self.repo._git("reset", "-q", "--hard", sha)

    def sources(self) -> list[str]:
        return [f for f in self.repo._text("ls-files", "src").splitlines() if f.endswith(".c")]

    def pick_file(self) -> list[str]:
        """The source files in a random order; some files are changed far more often than others."""
        files = self.sources()
        random.Random(7).shuffle(files)                      # which files are the busy ones
        weights = {f: 1 / (i + 1) ** 0.7 for i, f in enumerate(files)}
        return sorted(files, key=lambda f: self.rng.random() ** (1 / weights[f]), reverse=True)

    def edit(self, kind: str, open_bug: tuple | None, extra: dict[str, str]):
        """Try edits of the kind until one behaves as the kind says. Returns (sha, bug)."""
        failing_before = set(open_bug[3]) if open_bug else set()
        for path in self.pick_file() * 3:
            text = self.read(path)
            if kind == "tidy":
                options = [(n, new, None) for n, new in tidy_lines(text)]
            else:
                options = [(f.line, f.text, f) for f in find_faults(text) if f.text != text.split("\n")[f.line - 1]]
            if open_bug and path == open_bug[0]:
                options = [o for o in options if o[0] != open_bug[1]]
            self.rng.shuffle(options)
            for line, new, fault in options[:6]:
                old = text.split("\n")[line - 1]
                changed = apply(text, fault) if fault else "\n".join(
                    new if i == line else l for i, l in enumerate(text.split("\n"), 1))
                subject = f"{Path(path).stem}: update {function_at(text, line)}"
                tried = self.candidate({path: changed, **extra}, subject)
                if tried is None:
                    continue
                sha, total, failed = tried
                new_failures = set(failed) - failing_before
                if kind == "bug":
                    good = new_failures and len(failed) <= MAX_FAIL_FRACTION * total
                else:
                    good = not new_failures
                if good:
                    return sha, (path, line, old, failed) if kind == "bug" else None
        sys.exit(f"no {kind} change found")

    def fix(self, bug: tuple, extra: dict[str, str]) -> str:
        path, line, old, _ = bug
        text = self.read(path)
        lines = text.split("\n")
        lines[line - 1] = old
        tried = self.candidate({path: "\n".join(lines), **extra},
                               f"{Path(path).stem}: fix {function_at(text, line)}")
        if tried is None or tried[2]:
            sys.exit(f"the fix of {path}:{line} does not give a passing commit")
        return tried[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=HERE.parent / "rtdrive")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--force", action="store_true", help="delete an existing --out")
    parser.add_argument("--work", type=Path, default=HERE.parent / "_build" / "steady")
    args = parser.parse_args()
    if args.out.exists():
        if not args.force:
            sys.exit(f"{args.out} exists; use --force to rebuild it")
        make_rtdrive.remove_tree(args.out)
    args.work.mkdir(parents=True, exist_ok=True)

    gen = Generator(args.out, args.work, args.seed, shutil.which("gcc"))
    full_tests = gen.write_first()
    result, broken = gen.run(gen.head())
    if broken or "failed" in result.outcomes.values():
        sys.exit("the first commit does not pass")

    held = [rel for rel, _ in HELD_BACK]
    kinds, open_bug, wait, red = Counter(), None, 0, 0
    for number in range(1, CHANGES + 1):
        gen.when += dt.timedelta(hours=gen.rng.randint(3, 70), minutes=gen.rng.randint(0, 59))
        extra = {}
        if number in NEW_TEST_AT:
            rel = held[NEW_TEST_AT.index(number)]
            extra = {rel: full_tests[rel]}
        if open_bug and (wait == 0 or number == CHANGES):
            kind, sha, open_bug = "fix", gen.fix(open_bug, extra), None
        else:
            if open_bug:
                wait -= 1
                kind = "change" if gen.rng.random() < CHANGE_SHARE else "tidy"
            elif number < CHANGES and not extra and gen.rng.random() < BUG_SHARE:
                kind = "bug"
            else:
                kind = "change" if gen.rng.random() < CHANGE_SHARE else "tidy"
            sha, bug = gen.edit(kind, open_bug, extra)
            if bug:
                open_bug = bug
                wait = 0 if gen.rng.random() < FIX_NOW else gen.rng.randint(1, 2)
        gen.accept(sha)
        kinds[kind] += 1
        red += open_bug is not None
        print(f"{number}/{CHANGES} {kind}{' +test' if extra else ''}", flush=True)
    shutil.rmtree(args.work, ignore_errors=True)
    print(f"{CHANGES} changes written to {args.out}: {dict(kinds)}; "
          f"{red} with an open bug; {len(NEW_TEST_AT)} add a test")


if __name__ == "__main__":
    main()
