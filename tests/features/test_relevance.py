import unittest

from tsel import types as t
from tsel.modules.features.relevance import Relevance

from .helpers import A, B, C, case, context


class RelevanceTest(unittest.TestCase):
    TESTS = [case(A, tags=["uart", "timer"]), case(B, tags=["gpio"]), case(C, tags=[])]

    def compute(self, tags, tests=None):
        found = None if tags is None else t.ChangeTags(tags)
        table = Relevance().compute(context(change_tags=found), tests or self.TESTS)
        self.assertEqual((table.columns[0], table.tests), ("relevance", [A, B, C]))
        return [row[0] for row in table.values]

    def assertScores(self, found, expected):
        self.assertEqual([x if x is None else round(x, 3) for x in found], expected)

    def test_cosine_of_the_two_tag_sets(self):
        # every tag is on one test, so all weigh the same: 1/sqrt(1*2), 2/sqrt(3*2), 1/sqrt(3*1)
        self.assertScores(self.compute(["uart"]), [0.707, 0.0, None])
        self.assertScores(self.compute(["timer", "uart", "gpio"]), [0.816, 0.577, None])

    def test_the_same_tags_score_one(self):
        self.assertScores(self.compute(["gpio"]), [0.0, 1.0, None])

    def test_a_tag_on_many_tests_counts_less(self):
        tests = [case(A, tags=["common", "dma"]), case(B, tags=["common", "adc"]),
                 case(C, tags=["common", "pwm"])]
        rare, common = self.compute(["dma"], tests)[0], self.compute(["common"], tests)[0]
        self.assertGreater(rare, 0.8)
        self.assertLess(common, 0.5)

    def test_a_change_with_every_tag_gives_no_test_the_full_score(self):
        found = self.compute(["uart", "timer", "gpio"])
        self.assertTrue(all(x < 1 for x in found[:2]), found)

    def test_a_change_tag_that_no_test_has_is_ignored(self):
        self.assertEqual(self.compute(["gpio", "flash"]), self.compute(["gpio"]))
        self.assertScores(self.compute(["flash"]), [0.0, 0.0, None])

    def test_a_slightly_touched_tag_counts_half(self):
        tests = [case(A, tags=["dma", "adc"], slight=["adc"]), case(B, tags=["dma", "adc"], slight=["dma"]),
                 case(C, tags=["pwm"])]
        main, side, other = self.compute(["dma"], tests)
        self.assertAlmostEqual(main, 2 / 5 ** 0.5)          # 1 / sqrt(1 + 0.25)
        self.assertAlmostEqual(side, 1 / 5 ** 0.5)          # 0.5 / sqrt(0.25 + 1)
        self.assertEqual(other, 0.0)

    def test_the_strength_in_the_change_counts_too(self):
        tests = [case(A, tags=["dma"]), case(B, tags=["adc"]), case(C, tags=["pwm"])]
        found = Relevance().compute(
            context(change_tags=t.ChangeTags(["dma", "adc"], False, ["adc"])), tests)
        self.assertGreater(found.values[0][0], found.values[1][0])

    def test_change_without_tags(self):
        self.assertScores(self.compute([]), [0.0, 0.0, None])

    def test_tagger_off_means_missing(self):
        self.assertEqual(self.compute(None), [None, None, None])


class ColumnsTest(unittest.TestCase):
    TESTS = [case(A, tags=["dma", "adc", "pwm"], slight=["pwm"]), case(B, tags=["gpio"]), case(C, tags=[])]

    def compute(self, change, tests=None, **kw):
        table = Relevance().compute(context(change_tags=change, **kw), tests or self.TESTS)
        return table, [dict(zip(table.columns, values)) for values in table.values]

    def test_the_columns_name_no_tag(self):
        table, _ = self.compute(t.ChangeTags(["dma"]), tag_groups={"dma": "dma"})
        self.assertEqual(table.columns, ["relevance", "tag_change_count", "tag_test_count", "aspect_risk"])

    def test_counts(self):
        _, (a, b, c) = self.compute(t.ChangeTags(["dma", "adc", "gpio", "flash"], False, ["adc"]))
        self.assertEqual((a["tag_change_count"], a["tag_test_count"]), (4, 3))
        self.assertEqual((b["tag_change_count"], b["tag_test_count"]), (4, 1))
        self.assertIsNone(c["tag_test_count"])

    def test_aspects_are_left_out_of_the_overlap_and_counted_as_risk(self):
        tests = [case(A, tags=["dma", "timing"]), case(B, tags=["adc", "timing"]),
                 case(C, tags=["memory_buffers"])]
        categories = {"dma": "area", "adc": "area", "timing": "general", "memory_buffers": "general", "error_handling": "general"}
        change = t.ChangeTags(["dma", "timing", "memory_buffers", "error_handling"], False, ["timing"])
        _, (a, b, c) = self.compute(change, tests, tag_categories=categories)
        self.assertEqual(b["relevance"], 0.0)            # shares only the aspect "timing"
        self.assertGreater(a["relevance"], 0.9)
        self.assertEqual((a["tag_change_count"], a["tag_test_count"]), (1, 1))
        for found in (a, b, c):                          # 0.5 timing + 1 memory; error_handling is not a risk
            self.assertEqual(found["aspect_risk"], 1.5)
        self.assertIsNone(c["relevance"])                # only aspects: nothing to overlap

    def test_without_the_tagger_all_missing(self):
        _, rows = self.compute(None)
        self.assertTrue(all(v is None for found in rows for v in found.values()))

    def test_columns_do_not_depend_on_the_change(self):
        self.assertEqual(self.compute(None)[0].columns, self.compute(t.ChangeTags([]))[0].columns)


if __name__ == "__main__":
    unittest.main()
