"""The steps that more than one pipeline takes: analyse a change, build the inputs of the tests."""
import dataclasses
from dataclasses import dataclass

from ..modules.risk.fixed_score import as_column
from ..ports.features import InputTransform
from ..ports.snapshot import SnapshotRun
from ..types import (ChangeContext, ChangeTags, CodeIndex, CommitInfo, Diff, Entity, FeatureTable,
                     FileFacts, FoundTest, Round, TestCase, TestId, TestRun)
from .tools import Tools


@dataclass
class Analysis:
    base: str
    head: CommitInfo
    diff: Diff
    sources: dict[str, str]             # the files at head
    index: CodeIndex
    old_index: CodeIndex                # the graph before the change
    changed: list[Entity]
    found: list[FoundTest]              # the test cases at head


@dataclass
class Inputs:
    tests: list[TestCase]
    table: FeatureTable
    scores: dict[TestId, float]         # the fixed score of each test
    change_tags: ChangeTags | None
    runs: list[TestRun]                 # older than the change


def parent_of(commit: CommitInfo) -> str:
    return commit.parents[0] if commit.parents else ""


def facts_at(tools: Tools, commit: str) -> tuple[dict[str, str], list[FileFacts]]:
    """(path -> content, the facts of every file) at a commit; "" = nothing there."""
    if not commit:
        return {}, []
    files = tools.vcs.files_at(commit).files
    return ({f.path: f.content for f in files},
            [tools.parser.parse_file(f.path, f.content) for f in files])


def analyse(tools: Tools, base: str, head: str, run: SnapshotRun) -> Analysis:
    """The steps are kept in the snapshot of the run under the names of README "Run snapshots";
    of the facts only those of the changed files."""
    info = run.step("commit", tools.vcs.commit(head))
    diff = run.step("diff", tools.vcs.diff(base, info.sha))
    _, old = facts_at(tools, base)
    sources, new = facts_at(tools, info.sha)
    paths = {p for f in diff.files for p in (f.path, f.old_path) if p}
    run.step("facts_old", [facts for facts in old if facts.path in paths])
    run.step("facts_new", [facts for facts in new if facts.path in paths])
    index = run.step("index", tools.indexer.build_index(new))
    old_index = run.step("index_old", tools.indexer.build_index(old))
    changed = run.step("changed_entities", tools.locator.changed_entities(old, new, diff))
    found = [test for file in new for test in file.tests]
    return Analysis(base, info, diff, sources, index, old_index, changed, found)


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
    change_tags = tools.tagger.tag_change(analysis.diff, tagset) if tools.tagger else None
    run.step("change_tags", change_tags)
    run.step("tests", tests)
    older = tools.store.runs(before=head.date)
    if not tests:
        return Inputs(tests, FeatureTable(), {}, change_tags, older)
    commits = [c.sha for c in tools.vcs.main_commits(analysis.base)] if analysis.base else []
    context = ChangeContext(analysis.base, head, analysis.diff, analysis.changed, analysis.index,
                            change_tags, older, commits, analysis.old_index)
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


def rows_of(table: FeatureTable, tests: list[TestId]) -> FeatureTable:
    """The rows of the given tests, in that order."""
    rows = dict(zip(table.tests, table.values))
    return FeatureTable(list(table.columns), list(tests), [rows[test] for test in tests])
