"""FeatureProvider "change_scope": how widely the change reaches, computed from the diff and the
changed entities, without the language model: 0 one function, 1 one module (files of one name),
2 more. The value is the same for every test of a change.
"""
from posixpath import splitext

from ...types import ChangeContext, FeatureTable, TestCase


class ChangeScope:
    name, version = "change_scope", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        value = _scope(ctx)
        return FeatureTable(["change_scope"], [test.id for test in tests], [[value] for _ in tests])


def _scope(ctx: ChangeContext) -> float:
    if len({splitext(file.path.rsplit("/", 1)[-1])[0] for file in ctx.diff.files}) > 1:
        return 2.0
    functions = [e for e in ctx.changed if e.kind in ("function", "isr")]
    return 0.0 if len(ctx.changed) == 1 and functions else 1.0
