import unittest

from tsel import types as t
from tsel.modules.features.change_labels import ChangeLabelColumns

from .helpers import A, B, case, context, row


class ChangeLabelsTest(unittest.TestCase):
    def compute(self, labels, changed=(), paths=("src/a.c",)):
        ctx = context(change_labels=labels, changed=list(changed))
        ctx.diff = t.Diff("x", "y", [t.FileDiff(path, "modified") for path in paths])
        return row(ChangeLabelColumns().compute(ctx, [case(A), case(B)]), B)

    def test_one_column_per_kind(self):
        found = self.compute(t.ChangeLabels(["logic_fix", "interface_change"], "yes"))
        self.assertEqual((found["kind_logic_fix"], found["kind_interface_change"], found["kind_other"]),
                         (1, 1, 0))
        self.assertEqual(found["label_behaviour"], 1)

    def test_unsure_and_not_asked_are_missing(self):
        self.assertIsNone(self.compute(t.ChangeLabels(["other"], "unsure"))["label_behaviour"])
        self.assertIsNone(self.compute(None)["kind_other"])

    def test_scope(self):
        one = [t.Entity("f", "f", "function", "src/a.c")]
        self.assertEqual(self.compute(None, one)["label_scope"], 0)
        self.assertEqual(self.compute(None, one * 2, ("src/a.c", "include/a.h"))["label_scope"], 1)
        self.assertEqual(self.compute(None, one, ("src/a.c", "src/b.c"))["label_scope"], 2)


if __name__ == "__main__":
    unittest.main()
