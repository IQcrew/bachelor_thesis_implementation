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


class CoverageTest(unittest.TestCase):
    """The formula "coverage". Every tag below is on one test unless said otherwise, so all weigh the same."""
    GROUPS = {"send": "uart", "receive": "uart", "period": "timer", "count": "timer",
              "pin": "gpio", "clock": "platform", "dma": "platform"}

    def scores(self, change, *tests, slight=(), categories=None):
        names = [A, B, C]
        found = [case(names[i], tags=list(tags)) for i, tags in enumerate(tests)]
        table = Relevance("coverage").compute(
            context(change_tags=t.ChangeTags(list(change), False, list(slight)), tag_groups=self.GROUPS,
                    tag_categories=categories or {}), found)
        return [row[0] for row in table.values]

    def test_one_of_one_is_full_and_one_of_many_is_less(self):
        one = self.scores(["send"], ["send"], ["pin"])
        many = self.scores(["send", "period", "pin"], ["send"], ["period"], ["pin"])
        self.assertEqual(one, [1.0, 0.0])
        self.assertAlmostEqual(many[0], 0.3 + 0.55 / 3)

    def test_one_match_is_clearly_above_none_even_among_many(self):
        change = [f"tag{i}" for i in range(12)]
        found = self.scores(change, ["tag0"], ["other"], change)
        self.assertGreaterEqual(found[0] - found[1], 0.3)

    def test_all_is_clearly_above_all_but_one(self):
        change = [f"tag{i}" for i in range(8)]
        found = self.scores(change, change, change[:-1])
        self.assertAlmostEqual(found[0], 1.0)
        self.assertGreater(found[0] - found[1], 0.15)

    def test_a_tag_of_the_same_group_gives_some_credit(self):
        only_group, other = self.scores(["send"], ["receive"], ["pin"])
        self.assertEqual((only_group, other), (0.0, 0.0))             # the change tag is on no test
        found = self.scores(["send"], ["send"], ["receive"], ["pin"])
        self.assertAlmostEqual(found[1], 0.15)
        self.assertEqual(found[2], 0.0)
        partial = self.scores(["send", "period"], ["send", "count"], ["send"], ["period"])
        self.assertGreater(partial[0], partial[1])

    def test_platform_groups_give_no_credit(self):
        found = self.scores(["clock"], ["clock"], ["dma"], categories={"clock": "platform", "dma": "platform"})
        self.assertEqual(found, [1.0, 0.0])

    def test_strengths_of_both_sides_count(self):
        tests = [case(A, tags=["send"], slight=["send"]), case(B, tags=["send"]), case(C, tags=["pin"])]
        found = Relevance("coverage").compute(context(change_tags=t.ChangeTags(["send", "pin"])), tests)
        self.assertGreater(found.values[1][0], found.values[0][0])
        tests = [case(A, tags=["send"]), case(B, tags=["pin"]), case(C, tags=[])]
        found = Relevance("coverage").compute(
            context(change_tags=t.ChangeTags(["send", "pin"], False, ["pin"])), tests)
        self.assertGreater(found.values[0][0], found.values[1][0])
        self.assertIsNone(found.values[2][0])

    def test_general_aspects_stay_out(self):
        found = self.scores(["send", "timing"], ["send", "timing"], ["pin", "timing"],
                            categories={"timing": "general"})
        self.assertEqual(found, [1.0, 0.0])

    def test_missing_without_the_tagger_and_zero_without_tags(self):
        self.assertEqual(self.scores([], ["send"]), [0.0])
        table = Relevance("coverage").compute(context(change_tags=None), [case(A, tags=["send"])])
        self.assertIsNone(table.values[0][0])

    def test_the_formula_is_named_in_the_version(self):
        self.assertEqual(Relevance().version, "5")
        self.assertEqual(Relevance("coverage").version, "5-coverage")
        with self.assertRaises(ValueError):
            Relevance("other")


if __name__ == "__main__":
    unittest.main()
