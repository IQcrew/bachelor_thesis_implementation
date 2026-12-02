"""Build every commit of an example repository, run its tests, write history JSON.

    python collect_history.py rtdrive
    python collect_history.py cjson

One test = one test function; its id is "<test file>::<function>". A commit whose
test program does not compile gets no rows for that file (listed in the log), a
test that crashes or hangs counts as failed. Standard library only.
"""
import argparse
import concurrent.futures as futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import io
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
TIMEOUT_S = 20

PROJECTS = {
    "rtdrive": {
        "tests": r"^test/[^/]+/test_[^/]+\.c$",
        "sources": r"^(src/[^/]+/[^/]+\.c|mock/[^/]+\.c|test/framework/[^/]+\.c)$",
        "includes": ["include", "mock", "test/framework"],
        "flags": ["-std=c11", "-O1"],
        "extra": [],
    },
    "cjson": {
        # test programs are the files that call RUN_TEST
        "required": "cJSON.c",
        # some versions compile cJSON.c into both the test and tests/common.c
        "ldflags": ["-Wl,--allow-multiple-definition"],
        "tests": r"^tests/[^/]+\.c$",
        "sources": r"^(cJSON\.c|cJSON_Utils\.c|tests/unity/src/unity\.c|tests/unity_setup.c|tests/common.c)$",
        "includes": [".", "tests", "tests/unity/src"],
        "flags": ["-O1", "-w", "-DCJSON_EXPORT_SYMBOLS", "-DENABLE_LOCALES"],
        "extra": ["-include", str(HERE / "unity_tsel.h")],
    },
}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True).stdout


def checkout(repo, sha, dest):
    data = git(repo, "-c", "core.autocrlf=false", "archive", "--format=tar", sha)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")


def tree_files(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


def build(cc, project, repo, sha, work):
    """Check out one commit and compile its test programs."""
    root = work / sha
    if root.exists():
        shutil.rmtree(root)
    checkout(repo, sha, root)
    files = tree_files(root)
    if "required" in project and project["required"] not in files:
        return sha, [], []   # e.g. commits of a merged-in subtree
    sources = [f for f in files if re.match(project["sources"], f)]
    tests = []
    for f in files:
        if re.match(project["tests"], f) and f not in sources:
            if "RUN_TEST(" in (root / f).read_text("utf-8", "replace") or "T_RUN(" in (
                    root / f).read_text("utf-8", "replace"):
                tests.append(f)

    objdir = root / "_obj"
    objdir.mkdir()
    includes = [arg for inc in project["includes"] if (root / inc).is_dir()
                for arg in ("-I", inc)]
    errors = []

    def compile_one(source, extra):
        obj = "_obj/" + source.replace("/", "_")[:-2] + ".o"
        result = subprocess.run(
            [cc, *project["flags"], *includes, *extra, "-c", source, "-o", obj],
            cwd=root, capture_output=True, text=True, errors="replace")
        if result.returncode != 0:
            errors.append(f"{source}: {result.stderr.strip()[:400]}")
            return None
        return obj

    objects = [o for o in (compile_one(s, []) for s in sources) if o]
    binaries = []
    if len(objects) == len(sources):
        for test in tests:
            obj = compile_one(test, project["extra"])
            if obj is None:
                continue
            exe = "_obj/" + test.replace("/", "_")[:-2] + ".exe"
            # test files may #include a .c file of the library; then skip its object
            text = (root / test).read_text("utf-8", "replace")
            for header in re.findall(r'#include\s+"([^"/]+\.h)"', text):
                local = (root / test).parent / header
                if local.is_file():
                    text += local.read_text("utf-8", "replace")
            included = {"_obj/" + name.replace("/", "_")[:-2] + ".o"
                        for name in sources
                        if re.search(r'#include\s+"(\.\./)?' + re.escape(name) + '"', text)}
            link = [o for o in objects if o not in included]
            result = subprocess.run([cc, obj, *link, *project.get("ldflags", []), "-o", exe, "-lm"], cwd=root,
                                    capture_output=True, text=True, errors="replace")
            if result.returncode != 0:
                errors.append(f"{test} (link): {result.stderr.strip()[-400:]}")
                continue
            binaries.append((test, exe))
    return sha, binaries, errors


def parse(output):
    finished, started = {}, []
    for line in output.splitlines():
        at = line.find("TSEL|")
        if at < 0:
            continue
        parts = line[at:].split("|")
        if parts[1] == "start":
            started.append(parts[2])
        elif parts[1] == "end" and len(parts) >= 5:
            finished[parts[2]] = (parts[3], float(parts[4]))
    return started, finished


def run_program(root, test_file, exe):
    """Run one test program. After a crash, skip past the crashed test and go on."""
    cwd = root / "tests" if test_file.startswith("tests/") else root
    results, skip = {}, []
    while True:
        env = dict(os.environ, TSEL_SKIP=",".join(skip))
        try:
            proc = subprocess.run([str(root / exe)], cwd=cwd, env=env,
                                  capture_output=True, timeout=TIMEOUT_S)
            output, crashed = proc.stdout, False
            crashed = proc.returncode < 0 or proc.returncode > 255
        except subprocess.TimeoutExpired as error:
            output, crashed = error.stdout or b"", True
        started, finished = parse(output.decode("utf-8", "replace"))
        results.update(finished)
        unfinished = [name for name in started if name not in finished]
        if not unfinished:
            return results
        results[unfinished[-1]] = ("failed", float(TIMEOUT_S) if crashed else 0.0)
        # only the C harness of cjson reads TSEL_SKIP
        if not test_file.startswith("tests/") or unfinished[-1] in skip:
            return results
        skip = list(results)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project", choices=sorted(PROJECTS))
    parser.add_argument("--cc", default=os.environ.get("CC") or shutil.which("gcc"))
    parser.add_argument("--rev", default="HEAD")
    parser.add_argument("--since", help="first commit to include")
    parser.add_argument("--jobs", type=int, default=max(2, (os.cpu_count() or 4) - 2))
    parser.add_argument("--keep", action="store_true", help="keep the build folders")
    args = parser.parse_args()

    if not args.cc:
        sys.exit("no C compiler: put gcc on PATH or pass --cc")
    repo = EXAMPLES / args.project
    project = PROJECTS[args.project]
    out_dir = EXAMPLES / "history"
    out_dir.mkdir(exist_ok=True)
    work = EXAMPLES / "_build" / args.project
    work.mkdir(parents=True, exist_ok=True)

    log = git(repo, "log", "--topo-order", "--reverse",
              "--format=%H|%P|%cI", args.rev).decode().splitlines()
    commits = [line.split("|") for line in log]
    if args.since:
        full = git(repo, "rev-parse", args.since).decode().strip()
        keep = set(git(repo, "rev-list", f"{full}~1..{args.rev}").decode().split())
        commits = [c for c in commits if c[0] in keep]

    history, problems, done = [], [], 0
    batch = max(args.jobs * 2, 4)
    with futures.ThreadPoolExecutor(args.jobs) as pool:
        for first in range(0, len(commits), batch):
            part = commits[first:first + batch]
            built = list(pool.map(
                lambda c: build(args.cc, project, repo, c[0], work), part))
            # tests run one at a time, so that durations are not disturbed
            for (sha, parents, date), (_, binaries, errors) in zip(part, built):
                runs = []
                for test_file, exe in binaries:
                    for name, (outcome, seconds) in run_program(
                            work / sha, test_file, exe).items():
                        runs.append({"test": f"{test_file}::{name}", "outcome": outcome,
                                     "duration_s": round(seconds, 7)})
                if errors:
                    problems.append({"sha": sha, "errors": errors})
                if runs:
                    when = datetime.fromisoformat(date).astimezone(timezone.utc)
                    history.append({
                        "sha": sha,
                        "parent": parents.split()[0] if parents else "",
                        "date": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "full_run": not errors,
                        "runs": runs,
                    })
                if not args.keep:
                    shutil.rmtree(work / sha, ignore_errors=True)
            done += len(part)
            # written after every batch, so an interrupted run keeps its results
            (out_dir / f"{args.project}.history.json").write_text(
                json.dumps({"commits": history}, indent=1) + "\n", encoding="utf-8", newline="\n")
            (out_dir / f"{args.project}.build_problems.json").write_text(
                json.dumps(problems, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{done}/{len(commits)} commits", flush=True)

    failed = sum(r["outcome"] == "failed" for c in history for r in c["runs"])
    red = sum(any(r["outcome"] == "failed" for r in c["runs"]) for c in history)
    total = sum(len(c["runs"]) for c in history)
    print(f"{len(history)} commits with runs, {total} runs, {failed} failed "
          f"in {red} commits, {len(problems)} commits with build problems")


if __name__ == "__main__":
    main()
