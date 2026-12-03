"""FeatureProvider "relevance": the tag overlap of the change with each test, 0-1.

A tag of a change or a test has one of three strengths: 1 (main), 0.5 (slightly touched, listed in
`slight`) or 0 (not listed). The measure is the cosine between the change's and the test's tags,
each entry being strength times how rare the tag is among the tests:
ln(1 + tagged tests / tests with the tag). So a tag that most tests carry says little, and a change
that names many tags does not give every test the full score. A change tag that no test carries
cannot match and is left out. Missing if the tagger is off or the test has no tags.
"""
from collections import Counter
from math import log, sqrt

from ...types import ChangeContext, FeatureTable, TestCase

SLIGHT = 0.5


class Relevance:
    name, version = "relevance", "3"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        found = ctx.change_tags
        change = None if found is None else _strengths(found.tags, found.slight)
        weights = _weights(tests)
        values = [[_overlap(change, _strengths(test.tags, test.slight), weights)] for test in tests]
        return FeatureTable(["relevance"], [test.id for test in tests], values)


def _strengths(tags: list[str], slight: list[str]) -> dict[str, float]:
    return {tag: SLIGHT if tag in slight else 1.0 for tag in tags}


def _weights(tests: list[TestCase]) -> dict[str, float]:
    """Tag -> its weight; only the tags that some test carries."""
    tagged = [set(test.tags) for test in tests if test.tags]
    counts = Counter(tag for tags in tagged for tag in tags)
    return {tag: log(1 + len(tagged) / count) for tag, count in counts.items()}


def _overlap(change: dict[str, float] | None, test: dict[str, float],
             weights: dict[str, float]) -> float | None:
    if change is None or not test:
        return None

    def vector(strengths):
        return {tag: strengths[tag] * weights[tag] for tag in sorted(strengths) if tag in weights}

    def length(entries):
        return sqrt(sum(x ** 2 for x in entries.values()))

    a, b = vector(change), vector(test)
    if not a:
        return 0.0
    return min(1.0, sum(x * b.get(tag, 0.0) for tag, x in a.items()) / (length(a) * length(b)))
