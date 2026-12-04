"""FeatureProvider "change_labels": the kind of the change as the language model picked it from a
closed list, one 0/1 column per kind, whether it says the behaviour changes (missing if unsure), and
the scope, which is computed here: 0 one function, 1 one module (files of one name), 2 more.
The values are the same for every test of a change. Without labels only the scope is known.
"""
from posixpath import splitext

from ...types import CHANGE_KINDS, ChangeContext, FeatureTable, TestCase


class ChangeLabelColumns:
    name, version = "change_labels", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        columns = [f"kind_{kind}" for kind in CHANGE_KINDS] + ["label_behaviour", "label_scope"]
        labels = ctx.change_labels
        if labels is None:
            values = [None] * (len(CHANGE_KINDS) + 1)
        else:
            values = [float(kind in labels.kinds) for kind in CHANGE_KINDS]
            values.append({"yes": 1.0, "no": 0.0}.get(labels.behaviour))
        values.append(_scope(ctx))
        return FeatureTable(columns, [test.id for test in tests], [list(values) for _ in tests])


def _scope(ctx: ChangeContext) -> float:
    if len({splitext(file.path.rsplit("/", 1)[-1])[0] for file in ctx.diff.files}) > 1:
        return 2.0
    functions = [e for e in ctx.changed if e.kind in ("function", "isr")]
    return 0.0 if len(ctx.changed) == 1 and functions else 1.0
