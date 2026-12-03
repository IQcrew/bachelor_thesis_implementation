"""FeatureProvider "relevance": the tag overlap of the change with each test, 0-1.

The measure is the share of the test's tags that are among the change's tags (README leaves the
measure open). Missing if the tagger is off or the test has no tags.
"""
from ...types import ChangeContext, FeatureTable, TestCase


class Relevance:
    name, version = "relevance", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        change = None if ctx.change_tags is None else set(ctx.change_tags.tags)
        values = [[_overlap(change, set(test.tags))] for test in tests]
        return FeatureTable(["relevance"], [test.id for test in tests], values)


def _overlap(change: set[str] | None, test: set[str]) -> float | None:
    if change is None or not test:
        return None
    return len(change & test) / len(test)
