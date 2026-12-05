"""FeatureProvider "change_labels": the kind of the change as the language model picked it from a
closed list, one 0/1 column per kind, and whether it says the behaviour changes (missing if
unsure). The values are the same for every test of a change. Off by default: whether a change
alters behaviour is decided by the static analysis, and the scope is the input "change_scope".
"""
from ...types import CHANGE_KINDS, ChangeContext, FeatureTable, TestCase


class ChangeLabelColumns:
    name, version = "change_labels", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        columns = [f"kind_{kind}" for kind in CHANGE_KINDS] + ["label_behaviour"]
        labels = ctx.change_labels
        if labels is None:
            values = [None] * (len(CHANGE_KINDS) + 1)
        else:
            values = [float(kind in labels.kinds) for kind in CHANGE_KINDS]
            values.append({"yes": 1.0, "no": 0.0}.get(labels.behaviour))
        return FeatureTable(columns, [test.id for test in tests], [list(values) for _ in tests])

