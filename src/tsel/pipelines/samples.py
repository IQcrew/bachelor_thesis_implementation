"""The part of the evaluation that is the same for every setting, computed once: each change with
the inputs that do not depend on the history of runs, and with what happened."""
import bisect
import dataclasses
from dataclasses import dataclass

from ..modules.risk.fixed_score import as_column
from ..ports.features import FeatureProvider
from ..ports.snapshot import SnapshotRun
from ..types import ChangeContext, FeatureTable, TestCase, TestId, TestRun
from .common import analyse, classify, impact_notes
from .experiment import Experiment

HISTORY = "history"             # the input group that is computed again for every setting


@dataclass
class Sample:
    commit: str
    context: ChangeContext                      # without runs
    tests: list[TestCase]
    groups: dict[str, FeatureTable]             # all input groups but the history
    scores: dict[TestId, float]                 # fixed score (static analysis and relevance)
    no_change: bool                             # the ChangeGate: nothing to run
    outcomes: list[TestRun]
    reached: list[TestId]                       # by the static analysis baseline (needs the graph)


class _Silent(SnapshotRun):
    def step(self, name, value):
        return value

    def __exit__(self, kind, error, trace):
        pass


def _uses_runs(provider: FeatureProvider) -> bool:
    """Its values depend on the history of runs, so they are not kept with the sample."""
    return provider.name == HISTORY or getattr(provider, "uses_runs", False)


def older(runs: list[TestRun], date) -> list[TestRun]:
    """runs ordered by date: those strictly before it."""
    return runs[:bisect.bisect_left(runs, date, key=lambda r: r.date)]


def collect(exp: Experiment, base: str, head: str, outcomes: list[TestRun], main_before: list[str],
            date=None) -> Sample:
    """main_before: the commits of main up to base. date: if the change counts as made then
    (a simulated change takes the date of the commit it was made from)."""
    tools = exp.tools
    analysis = analyse(tools, base, head, _Silent())
    info = analysis.head if date is None else dataclasses.replace(analysis.head, date=date)
    catalog = {test.id: test for test in tools.store.tests()}
    tagset = tools.store.tagset()
    tests = []
    for found in analysis.found:
        test = catalog.get(found.id)
        if test is None:
            test = TestCase(found.id, found.name, found.file)
            if tools.tagger and tagset.tags:
                tagged = tools.tagger.tag_test(test, analysis.sources.get(found.file, ""), tagset)
                test.tags, test.slight = tagged.tags, tagged.slight
        tests.append(test)
    change_tags = tools.tagger.tag_change(analysis.diff, tagset, impact_notes(analysis)) if tools.tagger else None
    context = ChangeContext(base, info, analysis.diff, analysis.changed, analysis.index, change_tags,
                            [], main_before, analysis.old_index,
                            {tag.name: tag.group for tag in tagset.tags if tag.group},
                            classify(tools, analysis.diff),
                            {tag.name: tag.category for tag in tagset.tags if tag.category})
    groups, scores = {}, {}
    if tests:
        groups = {p.name: p.compute(context, tests) for p in tools.features if not _uses_runs(p)}
        ids = [x.id for x in tests]
        scores = tools.cold_start.risk(tools.input_builder.join(
            list(groups.values()) or [FeatureTable([], ids, [[] for _ in ids])]))
    nothing = tools.change_gate.no_functional_change(analysis.changed, change_tags)
    # Which tests it takes depends on no budget or duration; the real ones are set later.
    static = exp.baseline("static_reach", 0).choose(context, tests, {x.id: 1.0 for x in tests}, 0)
    # The graphs are large, and all inputs that need them are computed.
    context = dataclasses.replace(context, index=None, old_index=None, changed=[])
    return Sample(head, context, tests, groups, scores, nothing, outcomes,
                  [item.test for item in static.items])


def inputs(exp: Experiment, sample: Sample, history: FeatureProvider, runs: list[TestRun]) -> FeatureTable:
    """The rows the model gets, as the pipelines build them. runs: older than the change."""
    if not sample.tests:
        return FeatureTable()
    groups = []
    for provider in exp.tools.features:
        if _uses_runs(provider):
            used = history if provider.name == HISTORY else provider
            groups.append(used.compute(dataclasses.replace(sample.context, runs=runs), sample.tests))
        else:
            groups.append(sample.groups[provider.name])
    table = exp.tools.input_builder.join(groups)
    return exp.tools.input_builder.join([table, as_column(sample.scores, table.tests)])
