"""The steps that more than one pipeline takes: analyse a change, build the inputs of the tests."""
import dataclasses
from dataclasses import dataclass

from ..modules.risk.fixed_score import as_column
from ..ports.features import InputTransform
from ..ports.snapshot import SnapshotRun
from ..types import (Campaign, ChangeContext, ChangeLabels, ChangeTags, CodeIndex, CommitInfo, Diff, Entity, FeatureTable,
                     FileFacts, FoundTest, Round, TestCase, TestId, TestRun)
from .tools import Tools

# The inputs the default model gets as missing: it stands in where the history is not known.
HISTORY_INPUTS = ("failure_rate_last_", "runs_last_", "commits_since_failure")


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


MAX_CHANGED, MAX_USERS = 8, 8


def impact_notes(analysis: "Analysis", depth: int = 0) -> list[str]:
    """One line per changed function or macro (not in a test file): what uses it, `depth` levels up
    in the call graph (0 = no lines at all). Tests and the changed one itself are not named."""
    if depth < 1:
        return []
    tests = {found.file for found in analysis.found}
    by_key = {e.key: e for e in analysis.index.entities}
    kinds = ("function", "isr", "macro")
    notes = []
    for entity in analysis.changed:
        if entity.file in tests or entity.kind not in kinds:
            continue
        seen, level, users = {entity.key}, [entity.key], []
        for _ in range(depth):
            following = []
            for key in level:
                for user_key in analysis.index.referenced_by.get(key, ()):
                    user = by_key.get(user_key)
                    if user_key in seen or user is None or user.file in tests or user.kind not in kinds:
                        continue
                    seen.add(user_key)
                    following.append(user_key)
                    users.append(f"{user.name} ({user.file})")
            level = following
        users = users[:MAX_USERS]
        notes.append(f"{entity.name} ({entity.file}) is used by: " + (", ".join(users) if users else "no other function"))
        if len(notes) == MAX_CHANGED:
            break
    return notes


def parent_of(commit: CommitInfo) -> str:
    return commit.parents[0] if commit.parents else ""


def classify(tools: Tools, diff: Diff) -> ChangeLabels | None:
    """The labels of the change, if the model is on and its inputs are used."""
    if tools.tagger and any(p.name == "change_labels" for p in tools.features):
        return tools.tagger.classify_change(diff)
    return None


def facts_at(tools: Tools, commit: str) -> tuple[dict[str, str], list[FileFacts]]:
    """(path -> content, the facts of every file) at a commit; "" = nothing there."""
    if not commit:
        return {}, []
    files = tools.vcs.files_at(commit).files
    listed = tools.files.list_files([f.path for f in files]) if tools.files else None
    tests = set(listed.tests) if listed else set()
    return ({f.path: f.content for f in files},
            [tools.parser.parse_file(f.path, f.content, f.path in tests if listed else None)
             for f in files])


def keep_file_list(tools: Tools, sources: dict[str, str], run: SnapshotRun) -> None:
    """The list of source and test files, as the step "files" of the run's snapshot."""
    if tools.files:
        run.step("files", tools.files.list_files(sorted(sources)))


def analyse(tools: Tools, base: str, head: str, run: SnapshotRun) -> Analysis:
    """The steps are kept in the snapshot of the run under the names of README "Run snapshots";
    of the facts only those of the changed files."""
    info = run.step("commit", tools.vcs.commit(head))
    diff = run.step("diff", tools.vcs.diff(base, info.sha))
    _, old = facts_at(tools, base)
    sources, new = facts_at(tools, info.sha)
    keep_file_list(tools, sources, run)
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


def gate_campaign(builder, risks: dict, durations: dict, settings) -> Campaign:
    """A change flagged "no functional change": nothing runs except the tests whose risk is at least
    settings.gate_risk, in case the flag is wrong (a second line of defence, whatever the budget)."""
    return builder.build(risks, durations, 0.0, type(settings)(settings.gate_risk, settings.gate_risk))


def default_risks(tools: Tools, table: FeatureTable, run: SnapshotRun | None = None) -> dict[TestId, float]:
    """The default model's risk of every test of the table. It gets the columns it learned from;
    the history columns, and those the workspace does not compute, are missing."""
    step = run.step if run else lambda name, value: value
    model = tools.default_model
    if model.meta.input_transform != "none":
        table = step("model_inputs", tools.transform_by_name(model.meta.input_transform).transform(table))
    at = [None if name.startswith(HISTORY_INPUTS) or name not in table.columns else table.columns.index(name)
          for name in model.meta.features]
    rows = step("model_rows", FeatureTable(list(model.meta.features), list(table.tests),
                                           [[None if i is None else row[i] for i in at] for row in table.values]))
    return tools.risk_by_name(model.meta.module).predict(model.blob, rows)


def gated_risks(risks: dict, settings) -> dict:
    """The risks of a round as the window of the average mode sees them when the change was flagged
    "no functional change": only what ran anyway counts."""
    return {test: (risk if risk >= settings.gate_risk else 0.0) for test, risk in risks.items()}


MIN_HISTORY = 10        # average mode: earlier changes needed before the threshold is tuned


def average_campaign(builder, past: list[tuple[dict, dict]], risks: dict, durations: dict, settings,
                     info: dict | None = None) -> Campaign:
    """Average mode: no budget per change. The tests whose efficiency score is at least a threshold
    run, and the threshold is tuned on the last `settings.window` earlier changes (their risks and
    durations; a change with nothing to run counts with risks 0) so that on average the changes use
    `settings.target_share` of their suite time. With fewer than MIN_HISTORY earlier changes the
    campaign has a budget of that share of this change's suite time. cap_share > 0: one change takes
    at most that many times the target; the lowest scores go first (tests at theta_hi stay)."""
    whole = sum(durations.get(test, 0.0) for test in risks)
    recent = past[-settings.window:]
    if info is not None:
        info.update(changes_used=len(recent), suite_seconds=whole, tuned=len(recent) >= MIN_HISTORY)
    if len(recent) < MIN_HISTORY:
        return builder.build(risks, durations, settings.target_share * whole, settings)
    threshold = builder.average_threshold(recent, settings.target_share, settings)
    if info is not None:
        info["threshold"] = threshold
    campaign = builder.with_settings(min_score=threshold).build(risks, durations, 0.0, settings)
    if settings.cap_share > 0:
        limit, used, kept = settings.cap_share * settings.target_share * whole, 0.0, []
        for item in campaign.items:             # in decreasing efficiency
            if item.risk >= settings.theta_hi or used + item.duration_s <= limit:
                kept.append(item)
                used += item.duration_s
        campaign = Campaign(kept, 0.0)
    return campaign
