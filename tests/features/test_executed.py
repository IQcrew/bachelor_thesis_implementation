import unittest

from tsel.modules.features.executed import Executed

from .helpers import A, B, C, case, context, row


class ExecutedTest(unittest.TestCase):
    def test_values_and_blanks(self):
        feature = Executed({"c100": {A: 1, B: 0}})
        table = feature.compute(context(100), [case(A), case(B), case(C)])
        self.assertEqual(table.columns, ["executes_changed_function"])
        self.assertEqual(row(table, A)["executes_changed_function"], 1.0)
        self.assertEqual(row(table, B)["executes_changed_function"], 0.0)
        self.assertIsNone(row(table, C)["executes_changed_function"])      # test without an entry

    def test_commit_without_coverage_is_blank(self):
        table = Executed({"c1": {A: 1}}).compute(context(100), [case(A)])
        self.assertIsNone(row(table, A)["executes_changed_function"])
        table = Executed().compute(context(100), [case(A)])
        self.assertIsNone(row(table, A)["executes_changed_function"])


if __name__ == "__main__":
    unittest.main()
