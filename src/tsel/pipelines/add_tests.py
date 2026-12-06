"""C: bring the test catalog in line with the tests of a commit."""
from ..types import CatalogChange
from .analysis import facts_at, keep_file_list
from .tools import Tools


def add_tests(tools: Tools, commit: str | None = None) -> CatalogChange:
    """commit: default the tip of the main branch."""
    with tools.snapshots.start("add-tests", {"commit": commit}) as run:
        sha = run.step("commit", tools.vcs.commit(commit or tools.main_branch)).sha
        sources, facts = facts_at(tools, sha)
        keep_file_list(tools, sources, run)
        found = run.step("found_tests", [test for file in facts for test in file.tests])
        last = tools.store.state().last_analyzed_commit
        before = [test for file in facts_at(tools, last or "")[1] for test in file.tests]
        return run.step("catalog_change", tools.updater(sources).update(found, before))
