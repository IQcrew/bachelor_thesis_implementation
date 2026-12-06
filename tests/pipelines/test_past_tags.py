"""The co-occurrence relevance gets the tags of the earlier changes, from the stored rounds."""
import dataclasses
import unittest

from tsel import types as t
from tsel.pipelines.select import select
from tsel.pipelines.update_after_merge import update

from .. import fakes
from .test_pipelines import A, make_tools, results


class TaggerOn(fakes.FakeTagger):
    def tag_change(self, diff, tagset, impact=None):
        return t.ChangeTags(["x"] if diff.files else [])


class Recorder(fakes.FakeFeatures):
    name = "recorder"
    uses_runs = True

    def __init__(self):
        self.seen = []

    def compute(self, ctx, tests):
        self.seen.append((ctx.head.sha, dict(ctx.past_tags)))
        return super().compute(ctx, tests)


class PastTagsTest(unittest.TestCase):
    def test_a_selection_sees_the_tags_of_the_rounds_before_it(self):
        recorder = Recorder()
        tools = dataclasses.replace(make_tools(), tagger=TaggerOn(), features=[recorder])
        update(tools, "c1", results((A, "failed")))
        update(tools, "c2", results((A, "passed")))
        recorder.seen.clear()
        select(tools, "c2", "c3", budget_s=10)
        (head, past), = recorder.seen
        self.assertEqual(head, "c3")
        self.assertEqual(sorted(past), ["c1", "c2"])
        self.assertEqual(past["c1"].tags, ["x"])

    def test_a_later_round_is_not_given_to_an_earlier_change(self):
        recorder = Recorder()
        tools = dataclasses.replace(make_tools(), tagger=TaggerOn(), features=[recorder])
        update(tools, "c1", results((A, "failed")))
        update(tools, "c3", results((A, "failed")))
        recorder.seen.clear()
        select(tools, "c1", "c2", budget_s=10)
        self.assertEqual(sorted(recorder.seen[0][1]), ["c1"])


if __name__ == "__main__":
    unittest.main()
