import dataclasses
import unittest

from tsel import types as t
from tsel.modules.features import cooccurrence as co
from tsel.modules.features.relevance import Relevance

from .helpers import A, B, C, case, context, run

DAYS = 40


def history(failing=(A,), tags=("timing",), days=DAYS):
    """Every test ran on days 1..days; the tests in `failing` failed each time; each change had `tags`."""
    runs = [run(x, n, "failed" if x in failing else "passed") for n in range(1, days + 1) for x in (A, B, C)]
    past = {f"c{n}": t.ChangeTags(list(tags)) for n in range(1, days + 1)}
    return runs, past


class CooccurrenceTest(unittest.TestCase):
    TESTS = [case(A, tags=["adc"]), case(B, tags=["gpio"]), case(C, tags=[])]

    def compute(self, change, runs, past, tests=None, relevance=None, **kw):
        found = None if change is None else t.ChangeTags(change)
        table = (relevance or Relevance("cooccurrence")).compute(
            context(change_tags=found, runs=runs, past_tags=past, **kw), tests or self.TESTS)
        return [row[0] for row in table.values]

    def test_pair_rate_is_smoothed_toward_the_global_rate(self):
        runs, past = history()
        p0 = (DAYS + 0.1) / (3 * DAYS + 10)
        found = self.compute(["timing"], runs, past)
        self.assertAlmostEqual(found[0], (DAYS + co.PRIOR * p0) / (DAYS + co.PRIOR))
        self.assertAlmostEqual(found[1], co.PRIOR * p0 / (DAYS + co.PRIOR))
        self.assertIsNone(found[2])                     # a test without tags has no value

    def test_a_pair_never_seen_has_the_global_rate(self):
        runs, past = history()
        found = self.compute(["flash"], runs, past)
        p0 = (DAYS + 0.1) / (3 * DAYS + 10)
        self.assertAlmostEqual(found[0], p0)
        self.assertAlmostEqual(found[1], p0)

    def test_the_mean_of_the_top_pairs(self):
        runs, past = history()
        tests = [case(A, tags=["adc", "gpio", "pwm", "dma"]), case(B, tags=["x"]), case(C, tags=["y"])]
        p0 = (DAYS + 0.1) / (3 * DAYS + 10)
        # adc: carried by A alone: DAYS runs, DAYS failures. gpio, pwm, dma: tags on no other test: same runs of A
        # (all four tags are on A only), so the four pairs have the same rate and the mean of 3 is that rate
        rate = (DAYS + co.PRIOR * p0) / (DAYS + co.PRIOR)
        self.assertAlmostEqual(self.compute(["timing"], runs, past, tests)[0], rate)

    def test_too_few_failures_fall_back_to_the_overlap(self):
        runs, past = history(failing=(), days=DAYS)
        tests = [case(A, tags=["adc"]), case(B, tags=["gpio"]), case(C, tags=["adc"])]
        found = self.compute(["adc"], runs, past, tests)
        self.assertEqual(found, [row[0] for row in Relevance("cosine").compute(
            context(change_tags=t.ChangeTags(["adc"])), tests).values])

    def test_failures_below_the_limit_are_not_enough(self):
        runs, past = history(days=co.MIN_FAILURES - 1)
        tests = [case(A, tags=["adc"]), case(B, tags=["gpio"]), case(C, tags=["adc"])]
        found = self.compute(["adc"], runs, past, tests)
        self.assertEqual(found, [row[0] for row in Relevance("cosine").compute(
            context(change_tags=t.ChangeTags(["adc"])), tests).values])
        runs, past = history(days=co.MIN_FAILURES)
        self.assertNotEqual(self.compute(["adc"], runs, past, tests), found)

    def test_only_earlier_runs_count(self):
        runs, past = history()
        base = self.compute(["timing"], runs, past)
        same_day = [run(B, 100, "failed")] + [run(x, 101, "failed") for x in (A, B)]
        more = past | {"c100": t.ChangeTags(["timing"]), "c101": t.ChangeTags(["timing"])}
        self.assertEqual(self.compute(["timing"], runs + same_day, more), base)

    def test_runs_the_tool_chose_and_provisional_ones_do_not_count(self):
        runs, past = history()
        extra = [dataclasses.replace(run(B, n, "failed"), selected_by_tool=True) for n in range(1, DAYS + 1)]
        extra += [dataclasses.replace(run(B, n, "failed"), provisional=True) for n in range(1, DAYS + 1)]
        self.assertEqual(self.compute(["timing"], runs + extra, past), self.compute(["timing"], runs, past))

    def test_commits_without_tags_count_for_the_global_rate_only(self):
        runs, past = history()
        past = {k: v for k, v in past.items() if int(k[1:]) > 5}        # the first 5 changes were not tagged
        p0 = (DAYS + 0.1) / (3 * DAYS + 10)
        found = self.compute(["timing"], runs, past)
        n = DAYS - 5
        self.assertAlmostEqual(found[0], (n + co.PRIOR * p0) / (n + co.PRIOR))

    def test_a_change_without_tags_or_with_the_tagger_off(self):
        runs, past = history()
        self.assertEqual(self.compute(None, runs, past), [None, None, None])
        self.assertAlmostEqual(self.compute([], runs, past)[0], (DAYS + 0.1) / (3 * DAYS + 10))

    def test_general_aspects_are_left_out(self):
        runs, past = history(tags=("timing", "adc"))
        tests = [case(A, tags=["adc", "timing"]), case(B, tags=["gpio"]), case(C, tags=[])]
        found = Relevance("cooccurrence").compute(
            context(change_tags=t.ChangeTags(["timing", "adc"]), runs=runs, past_tags=past,
                    tag_categories={"timing": "general"}), tests)
        plain_runs, plain_past = history(tags=("adc",))
        plain = Relevance("cooccurrence").compute(
            context(change_tags=t.ChangeTags(["adc"]), runs=plain_runs, past_tags=plain_past),
            [case(A, tags=["adc"]), case(B, tags=["gpio"]), case(C, tags=[])])
        self.assertEqual([r[0] for r in found.values], [r[0] for r in plain.values])

    def test_counting_on_from_the_runs_seen_gives_the_same_values(self):
        runs, past = history()
        later = runs + [run(x, DAYS + 1, "failed" if x == B else "passed") for x in (A, B, C)]
        past = past | {f"c{DAYS + 1}": t.ChangeTags(["timing"])}
        step = Relevance("cooccurrence")
        self.compute(["timing"], runs, past, relevance=step)
        self.assertEqual(self.compute(["timing"], later, past, relevance=step),
                         self.compute(["timing"], later, past, relevance=Relevance("cooccurrence")))
        # going back in time starts the counts again
        self.assertEqual(self.compute(["timing"], runs, past, relevance=step),
                         self.compute(["timing"], runs, past, relevance=Relevance("cooccurrence")))

    def test_the_other_columns_stay(self):
        runs, past = history()
        table = Relevance("cooccurrence").compute(
            context(change_tags=t.ChangeTags(["timing"]), runs=runs, past_tags=past), self.TESTS)
        self.assertEqual(table.columns, ["relevance", "tag_change_count", "tag_test_count", "aspect_risk"])
        self.assertEqual(table.values[0][1:3], [1.0, 1.0])

    def test_version_and_runs_flag(self):
        self.assertEqual(Relevance("cooccurrence").version, "5-cooccurrence")
        self.assertTrue(Relevance("cooccurrence").uses_runs)
        self.assertFalse(Relevance("cosine").uses_runs)


if __name__ == "__main__":
    unittest.main()
