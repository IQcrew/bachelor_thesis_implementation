"""Generate the rtdrive example repository from a template.

Template files mark blocks with `//@[ KEY`, `//@[ KEY..END` or `//@[ ..END`
and close them with `//@]`. A block is present from commit KEY (inclusive) until
commit END (exclusive). rtdrive_commits.txt lists the commits in order.
The same seed gives the same dates and therefore the same commit hashes.

    python make_rtdrive.py [--out ../rtdrive] [--seed 1] [--force]
"""
import argparse
import datetime as dt
import math
import os
import random
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "rtdrive_template"
OPEN = re.compile(r"^\s*(?://|#)@\[\s*(\S+)\s*$")
CLOSE = re.compile(r"^\s*(?://|#)@\]\s*$")
AUTHOR = ("Example Developer", "dev@example.invalid")


def read_commits():
    commits = []
    for line in (HERE / "rtdrive_commits.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, message = (part.strip() for part in line.split("|", 1))
            commits.append((key, message))
    return commits


def sine_table():
    values = [round(32767 * math.sin(i * math.pi / 128)) for i in range(65)]
    return "\n".join(
        "    " + " ".join(f"{v}," for v in values[i:i + 8]) for i in range(0, 65, 8))


def render(text, path, step, order, used):
    out, stack = [], []
    for number, line in enumerate(text.splitlines(), 1):
        match = OPEN.match(line)
        if match:
            start, sep, end = match.group(1).partition("..")
            for key in (start, end):
                if key:
                    if key not in order:
                        sys.exit(f"{path}:{number}: unknown key {key}")
                    used.add(key)
            lo = order[start] if start else 0
            hi = order[end] if sep and end else len(order)
            stack.append(lo <= step < hi)
        elif CLOSE.match(line):
            if not stack:
                sys.exit(f"{path}:{number}: unmatched close")
            stack.pop()
        elif all(stack):
            out.append(line)
    if stack:
        sys.exit(f"{path}: unclosed block")
    return "\n".join(out).rstrip() + "\n" if any(l.strip() for l in out) else None


def git(repo, *args, env=None):
    subprocess.run(["git", "-C", str(repo), *args], check=True, env=env,
                   stdout=subprocess.DEVNULL)


def remove_tree(path):
    def make_writable(func, name, _):
        os.chmod(name, stat.S_IWRITE)
        func(name)
    shutil.rmtree(path, onerror=make_writable)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE.parent / "rtdrive")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--force", action="store_true", help="delete an existing --out")
    args = parser.parse_args()

    if args.out.exists():
        if not args.force:
            sys.exit(f"{args.out} exists; use --force to rebuild it")
        remove_tree(args.out)
    args.out.mkdir(parents=True)

    commits = read_commits()
    order = {key: i for i, (key, _) in enumerate(commits)}
    if len(order) != len(commits):
        sys.exit("duplicate commit key")
    templates = {p.relative_to(TEMPLATE): p.read_text(encoding="utf-8")
                 for p in sorted(TEMPLATE.rglob("*")) if p.is_file()}

    git(args.out, "init", "-q", "-b", "main")
    git(args.out, "config", "core.autocrlf", "false")

    rng = random.Random(args.seed)
    when = dt.datetime(2025, 9, 1, 9, 0, tzinfo=dt.timezone.utc)
    used = set()
    for step, (key, message) in enumerate(commits):
        for rel, text in templates.items():
            content = render(text, rel, step, order, used)
            target = args.out / rel
            if content is None:
                target.unlink(missing_ok=True)
                continue
            content = content.replace("@SIN_TABLE@", sine_table())
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))

        when += dt.timedelta(hours=rng.randint(3, 70), minutes=rng.randint(0, 59))
        env = dict(os.environ,
                   GIT_AUTHOR_NAME=AUTHOR[0], GIT_AUTHOR_EMAIL=AUTHOR[1],
                   GIT_COMMITTER_NAME=AUTHOR[0], GIT_COMMITTER_EMAIL=AUTHOR[1],
                   GIT_AUTHOR_DATE=when.isoformat(), GIT_COMMITTER_DATE=when.isoformat())
        git(args.out, "add", "-A")
        git(args.out, "-c", "commit.gpgsign=false", "commit", "-q", "-m", message, env=env)

    unused = [key for key, _ in commits if key not in used]
    if unused:
        print("warning: keys without a template block:", unused)
    print(f"{len(commits)} commits written to {args.out}")


if __name__ == "__main__":
    main()
