"""Run Zephyr's host tests on a range of commits and write the history file.

    python collect_zephyr.py --repo ~/zephyr-ws/zephyr --commits 100

Run it in Linux, in the Python environment of the Zephyr workspace, with the repository clean.
Writes history/zephyr.history.json after every commit and skips commits that are already in it.
One test = one ZTEST case, "<file>::<suite>.<test>". A case that ran in several configurations
or with several parameter sets
failed if any of them did; its duration is the sum. A configuration that does not build
gives no results and makes full_run false.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from tsel.modules.code.c_raw import CRawParser  # noqa: E402

_PARSER = CRawParser(test_frameworks=["ztest"])


class CaseIds:
    """twister's "suite.test" (without "test_") -> test id, from the test sources of one commit."""

    def __init__(self, root: Path, folders):
        self.by_name: dict[str, list[str]] = {}
        for folder in folders:
            for path in sorted((root / folder).rglob("*.c")):
                text = path.read_text("utf-8", "replace")
                if "ZTEST" not in text:
                    continue
                for test in _PARSER.parse_file(path.relative_to(root).as_posix(), text, True).tests:
                    suite, _, case = test.name.partition(".")
                    self.by_name.setdefault(f"{suite}.{case.removeprefix('test_')}", []).append(test.id)

    def find(self, name: str, app: str) -> str | None:
        """The id in the folder of the test application; else the only one anywhere."""
        found = self.by_name.get(name, [])
        near = [i for i in found if i.startswith(app.rstrip("/") + "/")]
        found = near or found
        return found[0] if len(found) == 1 else None


def results(report: dict, ids: CaseIds) -> tuple[list[dict], bool, list[str]]:
    """(runs, whether every configuration built, twister names without a test id) of twister.json."""
    outcomes: dict[str, str] = {}
    durations: dict[str, float] = {}
    complete, unmatched = True, set()
    for suite in report["testsuites"]:
        status, reason = suite.get("status"), str(suite.get("reason", ""))
        if status == "error" and ("build" in reason.lower() or "cmake" in reason.lower()):
            complete = False
            continue
        for case in suite.get("testcases", []):
            state = case.get("status")
            if state not in ("passed", "failed", "error"):
                continue                                # skipped, filtered, blocked, not run
            name = case["identifier"].removeprefix(suite["name"] + ".")
            name = re.sub(r"\[[^\]]*\]$", "", name)           # one parameter set of a ZTEST_P case
            test = ids.find(name, suite.get("path", ""))
            if test is None:
                unmatched.add(case["identifier"])
                continue
            if state != "passed" or test not in outcomes:
                outcomes[test] = "passed" if state == "passed" else "failed"
            durations[test] = durations.get(test, 0.0) + float(case.get("execution_time") or 0)
    runs = [{"test": t, "outcome": o, "duration_s": round(durations[t], 3)}
            for t, o in sorted(outcomes.items())]
    return runs, complete, sorted(unmatched)


def git(repo: Path, *args) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def twister(repo: Path, folders, out: Path) -> dict:
    env = dict(os.environ, ZEPHYR_BASE=str(repo), ZEPHYR_TOOLCHAIN_VARIANT="host")
    roots = [arg for folder in folders for arg in ("-T", folder)]
    with open(out.parent / f"{out.name}.log", "w") as log:
        subprocess.run([sys.executable, "scripts/twister", *roots, "-p", "native_sim", "--outdir", str(out),
                        "--clobber-output"], cwd=repo, env=env, stdout=log, stderr=subprocess.STDOUT)
    report = out / "twister.json"
    return json.loads(report.read_text("utf-8")) if report.is_file() else {"testsuites": []}


def update_modules(repo: Path) -> None:
    """Bring the modules that are present to the versions of the checked-out west.yml."""
    listed = subprocess.run(["west", "list", "-f", "{name} {abspath}"], cwd=repo, check=True,
                            capture_output=True, text=True).stdout.splitlines()
    present = [name for name, path in (line.split(" ", 1) for line in listed)
               if name != "manifest" and Path(path, ".git").exists()]
    subprocess.run(["west", "update", "--narrow", "-o=--depth=1", *present], cwd=repo, check=True,
                   capture_output=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commits", type=int, default=100, help="the newest first-parent commits")
    parser.add_argument("--folders", nargs="+", default=["tests/kernel", "tests/lib"])
    parser.add_argument("--rev", default="HEAD")
    parser.add_argument("--out", type=Path, default=HERE.parent / "history" / "zephyr.history.json")
    parser.add_argument("--work", type=Path, default=Path.home() / "zephyr-ws" / "out-collect")
    args = parser.parse_args()
    repo = args.repo.expanduser().resolve()
    if git(repo, "status", "--porcelain", "--untracked-files=no"):
        sys.exit(f"{repo} has local changes")

    history = json.loads(args.out.read_text("utf-8"))["commits"] if args.out.is_file() else []
    done = {c["sha"] for c in history}
    log = git(repo, "log", "--first-parent", f"-{args.commits}", "--format=%H|%P|%cI", args.rev)
    commits = [line.split("|") for line in reversed(log.splitlines())]
    start = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    start = git(repo, "rev-parse", "HEAD") if start == "HEAD" else start
    manifest = git(repo, "rev-parse", "HEAD:west.yml")
    try:
        for number, (sha, parents, date) in enumerate(commits, 1):
            if sha in done:
                continue
            git(repo, "checkout", "-q", "--detach", sha)
            if git(repo, "rev-parse", "HEAD:west.yml") != manifest:
                update_modules(repo)
                manifest = git(repo, "rev-parse", "HEAD:west.yml")
            began = datetime.now()
            report = twister(repo, args.folders, args.work)
            runs, complete, unmatched = results(report, CaseIds(repo, args.folders))
            if runs:
                when = datetime.fromisoformat(date).astimezone(timezone.utc)
                history.append({"sha": sha, "parent": parents.split()[0] if parents else "",
                                "date": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "full_run": complete, "runs": runs})
                args.out.parent.mkdir(parents=True, exist_ok=True)
                temporary = args.out.with_suffix(".part")
                temporary.write_text(json.dumps({"commits": history}, indent=1) + "\n", encoding="utf-8")
                temporary.replace(args.out)
            failed = sum(r["outcome"] == "failed" for r in runs)
            print(f"{number}/{len(commits)} {sha[:10]} {len(runs)} tests, {failed} failed, "
                  f"{len(unmatched)} unmatched, complete={complete}, "
                  f"{(datetime.now() - began).seconds} s", flush=True)
    finally:
        git(repo, "checkout", "-q", start)


if __name__ == "__main__":
    main()
