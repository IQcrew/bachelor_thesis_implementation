"""Pipeline B: go over the old commits of main, oldest first: predict (as A, in recall mode), then
update (as D) with the recorded results. The first `warmup` commits are only updated.

The whole replay is one snapshot run with one summary; the runs inside it write no snapshots.

Measuring the predictions (README "Evaluation") is not part of this yet; each predicted commit
keeps its campaign in its round.
"""
import dataclasses
from collections.abc import Callable
from dataclasses import dataclass

from ..ports.history import HistorySource
from ..ports.snapshot import SnapshotRun
from .common import parent_of
from .select import select
from .tools import Tools
from .update_after_merge import update


@dataclass
class Replay:
    commits: int = 0
    predicted: int = 0
    runs: int = 0


class _Silent(SnapshotRun):
    """In place of the snapshots of the pipelines inside a replay."""

    def start(self, command, info=None):
        return self

    def step(self, name, value):
        return value

    def __exit__(self, kind, error, trace):
        pass


def replay(tools: Tools, history: HistorySource, budget_s: float | None = None, warmup: int = 0,
           train_every: int = 1, progress: Callable[[str], None] = lambda text: None) -> Replay:
    """From the first to the last commit of main that the history knows. train_every: train after
    every n-th commit that has results."""
    if tools.store.runs(provisional=None):
        raise ValueError("replay needs a workspace without runs: it records the history itself")
    records = {record.commit: record for record in history.commits()}
    commits = tools.vcs.main_commits(tools.main_branch)
    known = [i for i, c in enumerate(commits) if c.sha in records]
    if not known:
        raise ValueError(f"the history has no commit of {tools.main_branch}")
    commits = commits[known[0]:known[-1] + 1]
    info = {"budget_s": budget_s, "warmup": warmup, "train_every": train_every}
    with tools.snapshots.start("replay", info) as run:
        quiet = dataclasses.replace(tools, snapshots=_Silent())
        done = _walk(quiet, commits, records, budget_s, warmup, train_every, progress)
        run.step("summary", done)
    return done


def _walk(tools, commits, records, budget_s, warmup, train_every, progress) -> Replay:
    done, with_results = Replay(), 0
    for number, commit in enumerate(commits):
        record = records.get(commit.sha)
        has_runs = bool(record and record.runs)
        if has_runs and number >= warmup:
            select(tools, parent_of(commit), commit.sha, budget_s, recall=True)
            done.predicted += 1
        with_results += has_runs
        step = update(tools, commit.sha, record, source="imported",
                      training=has_runs and with_results % train_every == 0)
        done.commits += 1
        done.runs += step.runs_recorded
        progress(f"{number + 1}/{len(commits)} {commit.sha[:10]} runs {step.runs_recorded}"
                 f" model {step.model_version or '-'}")
    return done
