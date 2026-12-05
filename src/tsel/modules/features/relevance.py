"""FeatureProvider "relevance": the tag overlap of the change with each test, plus the aspect risk.

A tag of a change or a test has one of three strengths: 1 (main), 0.5 (slightly touched, listed in
`slight`) or 0 (not listed). The overlap is the cosine between the change's and the test's tags,
each entry being strength times how rare the tag is among the tests:
ln(1 + tagged tests / tests with the tag). So a tag that most tests carry says little, and a change
that names many tags does not give every test the full score. A change tag that no test carries
cannot match and is left out. Missing if the tagger is off or the test has no tags.

The overlap uses the tags of the project (area, object, platform) as one set. The general aspects
(category "general") are left out of it; they enter only through `aspect_risk`.

Columns (they do not name any tag, so the tag set can change at any time):
relevance        the overlap, 0-1
tag_change_count number of the change's tags (without the general aspects)
tag_test_count   number of the test's tags (without the general aspects)
aspect_risk      per change, the same for every test: how many of RISK_ASPECTS the change has,
                 a slightly touched one counting half. Missing if the tagger is off.
"""
from collections import Counter
from math import log, sqrt

from ...types import ChangeContext, FeatureTable, TestCase

SLIGHT = 0.5
GENERAL = "general"
# General aspects whose nature raises the chance that tests fail; the others are not counted.
RISK_ASPECTS = ("boundaries_limits", "numeric_precision", "memory_buffers", "indexing_iteration",
                "state_lifecycle", "timing", "interrupts_callbacks")


class Relevance:
    name, version = "relevance", "5"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        found = ctx.change_tags
        general = {tag for tag, category in ctx.tag_categories.items() if category == GENERAL}
        change = None if found is None else _strengths(found.tags, found.slight, general)
        risk = None if found is None else _aspect_risk(found.tags, found.slight)
        owns = [_strengths(test.tags, test.slight, general) for test in tests]
        weights = _weights(owns)
        columns = ["relevance", "tag_change_count", "tag_test_count", "aspect_risk"]
        values = []
        for own in owns:
            overlap = _overlap(change, own, weights)
            if overlap is None:      # no overlap to give, but the aspect risk is the change's own
                values.append([None, None, None, risk])
            else:
                values.append([overlap, float(len(change)), float(len(own)), risk])
        return FeatureTable(columns, [test.id for test in tests], values)


def _strengths(tags: list[str], slight: list[str], general: set[str]) -> dict[str, float]:
    """Tag -> strength, without the general aspects."""
    return {tag: SLIGHT if tag in slight else 1.0 for tag in tags if tag not in general}


def _aspect_risk(tags: list[str], slight: list[str]) -> float:
    return sum((SLIGHT if tag in slight else 1.0 for tag in tags if tag in RISK_ASPECTS), 0.0)


def _weights(owns: list[dict[str, float]]) -> dict[str, float]:
    """Tag -> its weight; only the tags that some test carries."""
    tagged = [set(own) for own in owns if own]
    counts = Counter(tag for tags in tagged for tag in tags)
    return {tag: log(1 + len(tagged) / count) for tag, count in counts.items()}


def _overlap(change: dict[str, float] | None, test: dict[str, float],
             weights: dict[str, float]) -> float | None:
    if change is None or not test:
        return None
    return min(1.0, sum(_shares(change, test, weights).values()))


def _vector(strengths: dict[str, float], weights: dict[str, float]) -> dict[str, float]:
    return {tag: strengths[tag] * weights[tag] for tag in sorted(strengths) if tag in weights}


def _shares(change: dict[str, float], test: dict[str, float], weights: dict[str, float]) -> dict[str, float]:
    """Shared tag -> its part of the cosine."""
    a, b = _vector(change, weights), _vector(test, weights)
    if not a or not b:
        return {}
    length = sqrt(sum(x ** 2 for x in a.values())) * sqrt(sum(x ** 2 for x in b.values()))
    return {tag: x * b[tag] / length for tag, x in a.items() if tag in b}
