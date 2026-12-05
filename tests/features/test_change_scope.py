import unittest

from tsel import types as t
from tsel.modules.features.change_scope import ChangeScope

from .helpers import A, B, case, context, row


class ChangeScopeTest(unittest.TestCase):
    def compute(self, changed=(), paths=("src/a.c",)):
        ctx = context(changed=list(changed))
        ctx.diff = t.Diff("x", "y", [t.FileDiff(path, "modified") for path in paths])
        return row(ChangeScope().compute(ctx, [case(A), case(B)]), B)["change_scope"]

    def test_scope(self):
        one = [t.Entity("f", "f", "function", "src/a.c")]
        self.assertEqual(self.compute(one), 0)
        self.assertEqual(self.compute(one * 2, ("src/a.c", "include/a.h")), 1)
        self.assertEqual(self.compute(one, ("src/a.c", "src/b.c")), 2)


if __name__ == "__main__":
    unittest.main()
