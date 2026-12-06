"""Pipeline D: after a merge, or when results of main arrive. The only writer of shared data.

A run is marked as chosen by the tool if the round of the commit has a campaign that decided what
ran (not recall mode), the test is in it, and not all tests ran. For a commit that is not on main
the results are stored as provisional, and nothing else of the shared data changes.
"""
import dataclasses
from dataclasses import dataclass, field

from ..ports.snapshot import SnapshotRun
from ..types import CatalogChange, CommitRecord, Round, TestRun
from .analysis import Analysis, analyse, facts_at, parent_of
from .inputs import build_inputs
from .tools import Tools
from .train import train_step


@dataclass
class Update:
    """What one update did."""
    commit: str
    on_main: bool
    catalog: CatalogChange = field(default_factory=CatalogChange)
    runs_recorded: int = 0
    model_version: str | None = None


def update(tools: Tools, commit: str, results: CommitRecord | None = None, training: bool = True,
           source: str = "recorded") -> Update:
    """results: its runs and full_run count; their commit and date are those of `commit`."""
    with tools.snapshots.start("update", {"commit": commit}) as run:
        info = tools.vcs.commit(commit)
        analysis = analyse(tools, parent_of(info), info.sha, run)
        done = Update(info.sha, tools.vcs.is_on_main(info.sha))
        last = tools.store.state().last_analyzed_commit
        # Results of an older commit must not take the catalog and the pointer back in time.
        newest = done.on_main and not (
            last and last != info.sha and info.sha in {c.sha for c in tools.vcs.commits("", last)})
        if newest:
            before = [test for facts in facts_at(tools, last or "")[1] for test in facts.tests]
            done.catalog = run.step("catalog_change",
                                    tools.updater(analysis.sources).update(analysis.found, before))
        if results and results.runs:
            done.runs_recorded = _record(tools, analysis, results, done.on_main, source, run)
        if newest:
            state = dataclasses.replace(tools.store.state(), last_analyzed_commit=info.sha)
            tools.store.set_state(run.step("state", state))
        if training and done.runs_recorded and done.on_main:
            done.model_version = train_step(tools, run)
    return done


def _record(tools: Tools, analysis: Analysis, results: CommitRecord, on_main: bool, source: str,
            run: SnapshotRun) -> int:
    head = analysis.head
    rnd = tools.store.get_round(head.sha)
    if rnd is None or rnd.features is None:         # else: keep the inputs of the decision
        inputs = build_inputs(tools, analysis, run)
        rnd = Round(head.sha, head.date, changed=analysis.changed, change_tags=inputs.change_tags,
                    features=inputs.table, modules=tools.module_versions())
        tools.store.put_round(rnd)
    run.step("round", rnd)
    decided = rnd.campaign is not None and not rnd.recall and not results.full_run
    chosen = {item.test for item in rnd.campaign.items} if decided else set()
    runs = [TestRun(r.test, head.sha, head.date, r.outcome, r.duration_s, source,
                    r.test in chosen, results.full_run, not on_main) for r in results.runs]
    tools.store.add_runs(run.step("results", runs))
    return len(runs)
