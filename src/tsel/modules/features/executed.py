"""FeatureProvider "executed" (opt-in): does the test run the function the change touched?

The input comes from function-level coverage measured outside the tool and kept in
`coverage.json` in the folder of workspace.toml:  {commit sha: {test id: 0 or 1}}  (1 = the test
enters a function the commit changed). Switch it on by adding "executed" to [modules] features.

Column:
executes_changed_function   1 or 0; missing for a commit or a test that has no coverage entry, so
                            changes without coverage (real commits, a new workspace) still work.
"""
import json
from pathlib import Path

from ...types import ChangeContext, FeatureTable, TestCase

FILE = "coverage.json"


class Executed:
    name, version = "executed", "1"

    def __init__(self, coverage: dict[str, dict[str, float]] | None = None):
        self.coverage = coverage or {}

    @classmethod
    def from_settings(cls, config):
        path = Path(config.resolve(FILE))
        return cls(json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {})

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        known = self.coverage.get(ctx.head.sha, {})
        values = [[float(known[test.id]) if test.id in known else None] for test in tests]
        return FeatureTable(["executes_changed_function"], [test.id for test in tests], values)
