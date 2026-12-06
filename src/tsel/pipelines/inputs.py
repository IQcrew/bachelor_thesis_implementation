"""The inputs of the tests of a change: one row per test, from the feature providers."""
import dataclasses
from dataclasses import dataclass

from ..modules.risk.fixed_score import as_column
from ..ports.features import InputTransform
from ..ports.snapshot import SnapshotRun
from ..ports.store import StoreError
from ..types import ChangeContext, ChangeLabels, ChangeTags, Diff, FeatureTable, Round, TestCase, TestId, TestRun
from .analysis import Analysis, impact_notes
from .tools import Tools

# Feature groups that need the language model (tags, labels), and their columns. With [llm] enabled = false
# the groups are left out, and a model that reads one of these columns is not used.
LLM_FEATURES = ("relevance", "change_labels")
TAG_COLUMNS = ("relevance", "tag_change_count", "tag_test_count", "aspect_risk", "label_behaviour")


def uses_tags(column: str) -> bool:
    return column in TAG_COLUMNS or column.startswith(("kind_", "tag_"))


def check_llm_mode(tools: Tools, rounds: list[Round]) -> None:
    """One workspace is either with or without the language model: its rounds, and so its models,
    would mix inputs that do and do not use tags. Switching [llm] enabled needs a new workspace."""
    on = tools.tagger is not None
    for rnd in rounds:
        if rnd.modules and ("Tagger" in rnd.modules) != on:
            raise StoreError(
                f"[llm] enabled is {str(on).lower()}, but this workspace was used with "
                f"{str(not on).lower()} (round {rnd.commit[:12]}). Use a new workspace, or empty "
                "data/rounds and data/models and import the history again")


@dataclass
class Inputs:
    tests: list[TestCase]
    table: FeatureTable
    scores: dict[TestId, float]         # the fixed score of each test
    change_tags: ChangeTags | None
    runs: list[TestRun]                 # older than the change


def classify(tools: Tools, diff: Diff) -> ChangeLabels | None:
    """The labels of the change, if the model is on and its inputs are used."""
    if tools.tagger and any(p.name == "change_labels" for p in tools.features):
        return tools.tagger.classify_change(diff)
    return None


def build_inputs(tools: Tools, analysis: Analysis, run: SnapshotRun) -> Inputs:
    """One row per test found at head. A test that is not in the catalog is tagged in memory only."""
    head = analysis.head
    tagset = tools.store.tagset()
    catalog = {test.id: test for test in tools.store.tests()}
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
    run.step("change_tags", change_tags)
    labels = classify(tools, analysis.diff)
    if labels is not None:
        run.step("change_labels", labels)
    run.step("tests", tests)
    older = tools.store.runs(before=head.date)
    if not tests:
        return Inputs(tests, FeatureTable(), {}, change_tags, older)
    commits = [c.sha for c in tools.vcs.main_commits(analysis.base)] if analysis.base else []
    context = ChangeContext(analysis.base, head, analysis.diff, analysis.changed, analysis.index,
                            change_tags, older, commits, analysis.old_index,
                            {tag.name: tag.group for tag in tagset.tags if tag.group}, labels,
                            {tag.name: tag.category for tag in tagset.tags if tag.category})
    if any(getattr(p, "uses_runs", False) for p in tools.features):     # co-occurrence relevance: tags of the earlier changes
        context = dataclasses.replace(context, past_tags={
            r.commit: r.change_tags for r in tools.store.rounds() if r.change_tags and r.date < head.date})
    groups = [run.step(f"features_{p.name}", p.compute(context, tests)) for p in tools.features]
    table = tools.input_builder.join(groups)
    scores = run.step("fixed_score", tools.cold_start.risk(table))
    table = run.step("inputs", tools.input_builder.join([table, as_column(scores, table.tests)]))
    return Inputs(tests, table, scores, change_tags, older)


def training_rounds(transform: InputTransform, rounds: list[Round]) -> list[Round]:
    """The rounds as the model learns from them: the inputs of each change transformed on their
    own. The stored rounds keep the inputs as they were computed."""
    return [r if r.features is None else dataclasses.replace(r, features=transform.transform(r.features))
            for r in rounds]
