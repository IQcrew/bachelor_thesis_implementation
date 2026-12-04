"""Put generated bug and fix commits between the real commits of cJSON's main line.

After a real commit R come, a second apart:  bug = R with one fault in the library
                                             fix = the files of R again
The real commits after an insertion are written again on top of it: same files, message, author
and dates, new ids. Their results are copied, not measured again. The history file, the simulated
history file and <project>.idmap.json (old id -> new id) follow; inserted entries have a
"generated" field, real ones none. Most bugs break one or two tests, never more than half.

Work on a copy of the repository and of the history files:

    python insert_bugs.py --repo ../cjson --history-dir ../history [--count 300] [--seed 1]
"""
import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
import collect_history
from simulate.faults import apply, find_faults
from simulate.repo import Repo

HERE = Path(__file__).resolve().parent
LIBRARY = ("cJSON.c", "cJSON_Utils.c")
TRIES = 40
FEW = 2                     # a bug breaking at most so many tests is always taken
MORE_SHARE = 0.25           # chance to take one that breaks more
MAX_FAIL_FRACTION = 0.5


def when(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


class Bugs:
    def __init__(self, project: str, repo: Repo, work: Path, cc: str):
        self.project = collect_history.PROJECTS[project]
        self.repo, self.work, self.cc = repo, work, cc

    def measure(self, sha: str, folder: str) -> tuple[dict[str, str], int]:
        """(test id -> outcome, number of build problems) of a commit."""
        work = self.work / folder
        work.mkdir(parents=True, exist_ok=True)
        try:
            _, programs, errors = collect_history.build(self.cc, self.project, self.repo.path, sha, work)
            outcomes = {}
            for test_file, exe in programs:
                for name, (outcome, _) in collect_history.run_program(work / sha, test_file, exe).items():
                    outcomes[f"{test_file}::{name}"] = outcome
            return outcomes, len(errors)
        finally:
            shutil.rmtree(work / sha, ignore_errors=True)

    def find(self, entry: dict, previous: str, seed: str) -> dict | None:
        """A fault on top of the real commit of `entry` that breaks tests passing there."""
        sha = entry["sha"]
        passing = {r["test"] for r in entry["runs"] if r["outcome"] == "passed"}
        rng = random.Random(seed)
        faults = []
        for path in LIBRARY:
            content = self.repo.read(sha, path)
            if content is None:
                continue
            text = content.decode("utf-8", "surrogateescape")
            recent = self.repo.changed_lines(previous, sha, path) if previous else set()
            faults += [(path, text, f, f.line in recent) for f in find_faults(text)]
        # half of the time near the lines that changed last
        rng.shuffle(faults)
        if rng.random() < 0.5:
            faults.sort(key=lambda f: not f[3])
        tried = 0
        for path, text, fault, _ in faults:
            if tried == TRIES:
                return None
            tried += 1
            changed = apply(text, fault).encode("utf-8", "surrogateescape")
            candidate = self.repo.write_commit(sha, {path: changed}, sha, when(entry["date"]),
                                               f"candidate: {path}:{fault.line}")
            outcomes, problems = self.measure(candidate, seed.replace(":", "_"))
            if problems or not outcomes.keys() >= passing:
                continue
            failed = sorted(t for t in passing if outcomes[t] == "failed")
            if not failed or len(failed) > MAX_FAIL_FRACTION * len(outcomes):
                continue
            if len(failed) > FEW and rng.random() > MORE_SHARE:
                continue
            return {"tree": candidate, "path": path, "line": fault.line, "operator": fault.operator,
                    "outcomes": outcomes, "newly": len(failed)}
        return None


def rewrite(repo: Repo, sha: str, parents: list[str]) -> str:
    """The same commit on other parents."""
    raw = repo._git("cat-file", "commit", sha)
    head, _, message = raw.partition(b"\n\n")
    lines = head.split(b"\n")
    out, placed, skip = [], False, False
    for line in lines:
        if line.startswith(b" ") and skip:
            continue
        skip = line.startswith((b"gpgsig", b"mergetag"))
        if skip or line.startswith(b"parent "):
            continue
        out.append(line)
        if line.startswith(b"tree ") and not placed:
            out += [b"parent " + p.encode() for p in parents]
            placed = True
    new = b"\n".join(out) + b"\n\n" + message
    return repo._text("hash-object", "-t", "commit", "-w", "--stdin", stdin=new)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--history-dir", type=Path, required=True)
    parser.add_argument("--project", default="cjson")
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--work", type=Path, default=HERE.parent / "_build" / "bugs")
    parser.add_argument("--cc", default=os.environ.get("CC") or shutil.which("gcc"))
    args = parser.parse_args()

    repo = Repo(args.repo)
    path = args.history_dir / f"{args.project}.history.json"
    history = json.loads(path.read_text("utf-8"))["commits"]
    if any("generated" in e for e in history):
        sys.exit(f"{path} has generated commits already")
    entries = {e["sha"]: e for e in history}
    main_line = repo.first_parent_commits()
    # a real commit can take bugs if all its tests were built and nearly all pass
    slots = [i for i, c in enumerate(main_line)
             if c.sha in entries and entries[c.sha]["full_run"]
             and sum(r["outcome"] == "failed" for r in entries[c.sha]["runs"]) == 0]
    print(f"{len(main_line)} commits on main, {len(slots)} can take bugs", flush=True)

    # spread over the whole history, so that training and later blocks both get them
    rng = random.Random(args.seed)
    wanted = []
    while len(wanted) < int(args.count * 1.15):
        wanted += rng.sample(slots, len(slots))
    wanted = wanted[:int(args.count * 1.15)]
    number_at = Counter()
    jobs = []
    for slot in wanted:
        number_at[slot] += 1
        jobs.append((slot, number_at[slot]))

    bugs = Bugs(args.project, repo, args.work, args.cc)
    found, done, ok = {}, 0, 0

    def one(job):
        slot, n = job
        commit = main_line[slot]
        previous = main_line[slot - 1].sha if slot else ""
        return job, bugs.find(entries[commit.sha], previous, f"{args.seed}:{commit.sha[:12]}:{n}")

    with ThreadPoolExecutor(args.jobs) as pool:
        for first in range(0, len(jobs), args.jobs * 2):
            if ok >= args.count:
                break
            for job, bug in pool.map(one, jobs[first:first + args.jobs * 2]):
                done += 1
                if bug and ok < args.count:
                    found.setdefault(job[0], []).append(bug)
                    ok += 1
            print(f"{ok}/{args.count} bugs found, {done} places tried", flush=True)

    new_of, generated = {}, []
    previous = None
    for slot, commit in enumerate(main_line):
        parents = repo._text("rev-list", "--parents", "-n", "1", commit.sha).split()[1:]
        sha = commit.sha
        if previous and parents and previous != parents[0]:
            sha = rewrite(repo, commit.sha, [previous, *parents[1:]])
            new_of[commit.sha] = sha
        previous = sha
        after = main_line[slot + 1].date if slot + 1 < len(main_line) else None
        moment = commit.date
        for bug in found.get(slot, []):
            bug_at, fix_at = moment + timedelta(seconds=1), moment + timedelta(seconds=2)
            if after and fix_at >= after:
                break
            moment = fix_at
            real = entries[commit.sha]
            seconds = {r["test"]: r.get("duration_s") for r in real["runs"]}
            made = repo.write_commit(bug["tree"], {}, previous, bug_at,
                                     f"{Path(bug['path']).stem}: change")
            generated.append({
                "sha": made, "parent": previous, "date": stamp(bug_at), "full_run": True,
                "generated": {"kind": "bug", "after": sha, "file": bug["path"], "line": bug["line"],
                              "operator": bug["operator"]},
                "runs": [{"test": t, "outcome": o, "duration_s": seconds.get(t) or 0.0}
                         for t, o in sorted(bug["outcomes"].items())]})
            fix = repo.write_commit(sha, {}, made, fix_at, f"{Path(bug['path']).stem}: fix")
            generated.append({
                "sha": fix, "parent": made, "date": stamp(fix_at), "full_run": True,
                "generated": {"kind": "fix", "after": sha}, "runs": real["runs"]})
            previous = fix

    repo._git("update-ref", "refs/heads/master", previous)
    repo._git("reset", "-q", "--hard", previous)

    # the history, commits listed parents first: inserted entries follow their real commit
    behind = {}
    for entry in generated:
        behind.setdefault(entry["generated"]["after"], []).append(entry)
    out = []
    for entry in history:
        real = dict(entry, sha=new_of.get(entry["sha"], entry["sha"]),
                    parent=new_of.get(entry["parent"], entry["parent"]))
        # a parent that was followed by inserted commits is now behind them
        first = repo._text("rev-list", "--parents", "-n", "1", real["sha"]).split()[1:]
        real["parent"] = first[0] if first else ""
        out.append(real)
        out += behind.get(real["sha"], [])

    def write(file: Path, commits: list) -> None:
        file.write_text(json.dumps({"commits": commits}, indent=1) + "\n", encoding="utf-8", newline="\n")

    write(path, out)
    simulated = args.history_dir / f"{args.project}.simulated.json"
    if simulated.exists():
        pool = json.loads(simulated.read_text("utf-8"))["commits"]
        for entry in pool:
            source = entry["simulated"]["source_commit"]
            entry["simulated"]["source_commit"] = new_of.get(source, source)
        write(simulated, pool)
    (args.history_dir / f"{args.project}.idmap.json").write_text(
        json.dumps(new_of, indent=1) + "\n", encoding="utf-8", newline="\n")
    shutil.rmtree(args.work, ignore_errors=True)

    added = [e for e in generated if e["generated"]["kind"] == "bug"]
    sizes = [sum(r["outcome"] == "failed" for r in e["runs"]) for e in added]
    spread = {"1-2": sum(s <= 2 for s in sizes), "3-5": sum(2 < s <= 5 for s in sizes),
              "6-15": sum(5 < s <= 15 for s in sizes), "16+": sum(s > 15 for s in sizes)}
    red = sum(any(r["outcome"] == "failed" for r in e["runs"]) for e in out)
    print(f"{len(added)} bug and {len(added)} fix commits inserted, {len(new_of)} real commits have new ids; "
          f"{len(out)} commits with runs, {red} with a failing test; "
          f"failing tests per generated bug: {spread}")


if __name__ == "__main__":
    main()
