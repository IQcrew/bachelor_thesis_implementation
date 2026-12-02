"""Print, per commit of a history file, which tests failed.   python show_failures.py rtdrive"""
import json
import subprocess
import sys
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent
name = sys.argv[1]
history = json.loads((EXAMPLES / "history" / f"{name}.history.json").read_text("utf-8"))
log = subprocess.run(["git", "-C", str(EXAMPLES / name), "log", "--format=%H %s"],
                     capture_output=True, text=True, encoding="utf-8", check=True).stdout
subject = dict(line.split(" ", 1) for line in log.splitlines())
previous = set()
for commit in history["commits"]:
    failed = {r["test"] for r in commit["runs"] if r["outcome"] == "failed"}
    if failed != previous:
        print(f"{commit['sha'][:8]} {subject.get(commit['sha'], '')}")
        for test in sorted(failed - previous):
            print(f"      new   {test}")
        for test in sorted(previous - failed):
            print(f"      fixed {test}")
    previous = failed
