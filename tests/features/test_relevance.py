import unittest

from tsel import types as t
from tsel.modules.features.relevance import Relevance

from .helpers import A, B, C, case, context


class RelevanceTest(unittest.TestCase):
    TESTS = [case(A, tags=["uart", "timer"]), case(B, tags=["gpio"]), case(C, tags=[])]

    def compute(self, tags):
        found = None if tags is None else t.ChangeTags(tags)
        table = Relevance().compute(context(change_tags=found), self.TESTS)
        self.assertEqual((table.columns, table.tests), (["relevance"], [A, B, C]))
        return [row[0] for row in table.values]

    def test_share_of_the_test_tags_found_in_the_change(self):
        self.assertEqual(self.compute(["uart"]), [0.5, 0.0, None])
        self.assertEqual(self.compute(["timer", "uart", "gpio"]), [1.0, 1.0, None])

    def test_change_without_tags(self):
        self.assertEqual(self.compute([]), [0.0, 0.0, None])

    def test_tagger_off_means_missing(self):
        self.assertEqual(self.compute(None), [None, None, None])


if __name__ == "__main__":
    unittest.main()
