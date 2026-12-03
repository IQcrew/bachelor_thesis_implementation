"""Make candidates from the real history, run them, keep the ones that really fail.

Two kinds, both beside a real commit F of the main line:
  undone_fix  parent F,        F with its source change taken back (F's tests stay)
  fault       parent F's own,  F with one fault on a line that F changed
"""
import itertools
import random
import re
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path

from .accept import Verdict, judge
from .faults import apply, find_faults
from .repo import Commit, Repo
from .run import Build

SOURCE_FILES = r"^(?!tests?/|mock/|fuzzing/|test\.c$).*\.[ch]$"


@dataclass
class Candidate:
    kind: str
    source: Commit
    file: str
    sha: str
    parent: str
    line: int | None = None
    operator: str | None = None


@dataclass
class Report:
    entries: list[dict] = field(default_factory=list)        # the history file format, plus "simulated"
    tried: Counter = field(default_factory=Counter)          # by kind
    rejected: Counter = field(default_factory=Counter)       # by reason

    @property
    def rejected_total(self) -> int:
        return sum(self.rejected.values())


def _source_files(repo: Repo, project: dict, commit: Commit) -> list[str]:
    wanted = re.compile(project.get("fault_files", SOURCE_FILES))
    return [f for f in repo.changed_files(commit.parent, commit.sha)
            if wanted.search(f) and not re.match(project["tests"], f)]


def _undone_fixes(repo: Repo, project: dict, commits: list[Commit]):
    for commit in commits:
        files = _source_files(repo, project, commit)
        changed = repo.changed_files(commit.parent, commit.sha)
        is_fix = "fix" in commit.subject.lower() or any(re.match(project["tests"], f) for f in changed)
        if not files or not is_fix:
            continue
        sha = repo.write_commit(commit.sha, {f: repo.read(commit.parent, f) for f in files}, commit.sha,
                                commit.date + timedelta(seconds=1), f"simulated: undo the source of {commit.sha}")
        yield Candidate("undone_fix", commit, files[0], sha, commit.sha)


def _faults(repo: Repo, project: dict, commits: list[Commit], per_commit: int, seed: int,
            accepted: Counter):
    """One fault of every commit, then a second of every commit, and so on.

    `accepted` is filled by the caller while this runs: a commit that has enough is skipped,
    so rejected faults are replaced by further ones of the same commit.
    """
    queues = []
    for commit in commits:
        faults = []
        for path in _source_files(repo, project, commit):
            content = repo.read(commit.sha, path)
            if content is None:
                continue
            text = content.decode("utf-8", "surrogateescape")
            lines = repo.changed_lines(commit.parent, commit.sha, path)
            faults += [(path, text, fault) for fault in find_faults(text, lines)]
        random.Random(f"{seed}:{commit.sha}").shuffle(faults)
        if faults:
            queues.append((commit, faults))
    random.Random(seed).shuffle(queues)

    for index in range(max((len(faults) for _, faults in queues), default=0)):
        for commit, faults in queues:
            if index >= len(faults) or accepted[commit.sha, "fault"] >= per_commit:
                continue
            path, text, fault = faults[index]
            changed = apply(text, fault).encode("utf-8", "surrogateescape")
            sha = repo.write_commit(commit.sha, {path: changed}, commit.parent, commit.date,
                                    f"simulated: {fault.operator} at {path}:{fault.line} in {commit.sha}")
            yield Candidate("fault", commit, path, sha, commit.parent, fault.line, fault.operator)


def generate(name: str, project: dict, repo_path: Path | str, work: Path | str, *, count: int,
             jobs: int = 8, seed: int = 1, per_commit: int = 5, max_fail_fraction: float = 0.5,
             commits: set[str] | None = None, cc: str | None = None, log=lambda text: None) -> Report:
    """commits: only use these as source commits (default: the whole main line)."""
    cc = cc or shutil.which("gcc")
    if not cc:
        raise RuntimeError("no C compiler: put gcc on PATH")
    repo, work = Repo(repo_path), Path(work)
    work.mkdir(parents=True, exist_ok=True)
    repo.drop_kept()
    sources = [c for c in repo.first_parent_commits()
               if c.parent and (commits is None or c.sha in commits)]
    report, real_results, seen = Report(), {}, set()
    per_source = Counter()

    def build(sha):
        return Build(cc, project, repo.path, work, sha)

    def run_real(sha):
        built = build(sha)
        try:
            return built.run()
        finally:
            built.remove()

    def run_candidate(candidate):
        real = real_results[candidate.source.sha]
        built = build(candidate.sha)
        try:
            first = built.run()
            verdict = judge(real, first, first, max_fail_fraction)
            if verdict.reason == "accepted":
                verdict = judge(real, first, built.run(), max_fail_fraction)
            return candidate, first, verdict
        finally:
            built.remove()

    def process(pool, batch):
        batch = [c for c in batch if c.sha not in seen and not seen.add(c.sha)]
        missing = sorted({c.source.sha for c in batch} - real_results.keys())
        real_results.update(zip(missing, pool.map(run_real, missing)))
        for candidate, first, verdict in pool.map(run_candidate, batch):
            if len(report.entries) >= count:
                return
            if verdict.reason == "accepted" and per_source[candidate.source.sha, candidate.kind] >= per_commit:
                continue
            report.tried[candidate.kind] += 1
            if verdict.reason != "accepted":
                report.rejected[verdict.reason] += 1
                continue
            per_source[candidate.source.sha, candidate.kind] += 1
            repo.keep(candidate.sha)
            report.entries.append(_entry(candidate, first, real_results[candidate.source.sha], verdict))
        log(f"{len(report.entries)} accepted of {sum(report.tried.values())} tried")

    size = jobs * 4
    with ThreadPoolExecutor(jobs) as pool:
        undone = list(_undone_fixes(repo, project, sources))
        for start in range(0, len(undone), size):
            process(pool, undone[start:start + size])
        faults = _faults(repo, project, sources, per_commit, seed, per_source)
        while len(report.entries) < count and (batch := list(itertools.islice(faults, size))):
            process(pool, batch)
    return report


def _entry(candidate: Candidate, first, real, verdict: Verdict) -> dict:
    date = candidate.source.date + timedelta(seconds=1 if candidate.kind == "undone_fix" else 0)
    return {
        "sha": candidate.sha,
        "parent": candidate.parent,
        "date": date.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "full_run": first.broken == 0 and first.outcomes.keys() >= real.outcomes.keys(),
        "runs": [{"test": t, "outcome": o} for t, o in sorted(first.outcomes.items())],
        "simulated": {"kind": candidate.kind, "source_commit": candidate.source.sha,
                      "file": candidate.file, "line": candidate.line, "operator": candidate.operator,
                      "new_failures": verdict.new_failures},
    }
