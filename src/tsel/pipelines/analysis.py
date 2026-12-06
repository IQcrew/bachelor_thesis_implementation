"""Analyse a change: the commit, its diff, the code before and after, the entities that changed."""
from dataclasses import dataclass

from ..ports.snapshot import SnapshotRun
from ..types import CodeIndex, CommitInfo, Diff, Entity, FileFacts, FoundTest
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
