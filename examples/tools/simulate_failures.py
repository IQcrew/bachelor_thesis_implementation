"""Generate simulated failing changes for an example project.

    python simulate_failures.py rtdrive
    python simulate_failures.py cjson --count 300

Writes history/<project>.simulated.json (format of the history file, plus "simulated"
per commit) and the commits it names, under refs/sim/ of the example repository.
The real history file is only read. Training data only, never for evaluation.
"""
import argparse
import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import collect_history
from simulate.generate import generate
from simulate.levels import level_of
from simulate.repo import Repo

EXAMPLES = Path(__file__).resolve().parent.parent
# the library only: cJSON's other .c files are examples and fuzzers
FAULT_FILES = {"cjson": r"^cJSON(_Utils)?\.[ch]$"}


def summary(name: str, report, n_real: int) -> str:
    entries = report.entries
    kinds = Counter(e["simulated"]["kind"] for e in entries)
    tests, results, changes = {}, Counter(), Counter()
    for entry in entries:
        file = entry["simulated"]["file"]
        levels = [level_of(name, t, file) for t in entry["simulated"]["new_failures"]]
        results.update(levels)
        changes.update(set(levels))
        for test, level in zip(entry["simulated"]["new_failures"], levels):
            tests.setdefault(level, set()).add(test)
    sizes = sorted(len(e["simulated"]["new_failures"]) for e in entries)
    lines = [
        f"{name}: {len(entries)} simulated failing changes ({dict(kinds)}) from "
        f"{len({e['simulated']['source_commit'] for e in entries})} source commits",
        f"  tried {dict(report.tried)}, rejected {dict(report.rejected)}",
        f"  real commits with runs: {n_real}",
        f"  newly failing tests per change: median {sizes[len(sizes) // 2] if sizes else 0}, "
        f"mean {sum(sizes) / max(len(sizes), 1):.1f}, max {max(sizes, default=0)}",
        f"  failing results: {sum(sizes)}, different tests: {len(set().union(*tests.values()))}",
    ]
    for level in sorted(results):
        lines.append(f"  {level}: {changes[level]} changes, {results[level]} failing results, "
                     f"{len(tests[level])} tests")
    lines.append(f"  operators: {dict(Counter(e['simulated']['operator'] for e in entries if e['simulated']['operator']))}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project", choices=sorted(collect_history.PROJECTS))
    parser.add_argument("--count", type=int, default=300, help="how many changes to make, at most")
    parser.add_argument("--per-commit", type=int, default=5, help="faults per real commit, at most")
    parser.add_argument("--max-fail-fraction", type=float, default=0.5,
                        help="reject a change that breaks more than this share of the tests")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(2, (os.cpu_count() or 4) // 2))
    parser.add_argument("--cc", default=os.environ.get("CC") or shutil.which("gcc"))
    args = parser.parse_args()

    history = EXAMPLES / "history"
    real = json.loads((history / f"{args.project}.history.json").read_text("utf-8"))["commits"]
    project = dict(collect_history.PROJECTS[args.project])
    if args.project in FAULT_FILES:
        project["fault_files"] = FAULT_FILES[args.project]
    work = EXAMPLES / "_build" / f"sim-{args.project}"

    repo = EXAMPLES / args.project
    main_line = {c.sha for c in Repo(repo).first_parent_commits()}
    commits = main_line & {c["sha"] for c in real}

    report = generate(args.project, project, repo, work, count=args.count, jobs=args.jobs,
                      seed=args.seed, per_commit=args.per_commit,
                      max_fail_fraction=args.max_fail_fraction, commits=commits, cc=args.cc,
                      log=lambda text: print(text, flush=True))
    shutil.rmtree(work, ignore_errors=True)
    out = history / f"{args.project}.simulated.json"
    out.write_text(json.dumps({"commits": report.entries}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(summary(args.project, report, len(commits)))
    print(f"written: {out}")


if __name__ == "__main__":
    main()
