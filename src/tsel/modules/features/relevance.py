"""FeatureProvider "relevance": the tag overlap of the change with each test, 0-1.

A tag of a change or a test has one of three strengths: 1 (main), 0.5 (slightly touched, listed in
`slight`) or 0 (not listed). The measure is the cosine between the change's and the test's tags,
each entry being strength times how rare the tag is among the tests:
ln(1 + tagged tests / tests with the tag). So a tag that most tests carry says little, and a change
that names many tags does not give every test the full score. A change tag that no test carries
cannot match and is left out. Missing if the tagger is off or the test has no tags.

The other columns, all starting with "tag_", say the same in parts: the number of shared tags and of
those that are main on both sides, the rarity of the rarest shared tag, the numbers of change and
test tags, the share of the change's and of the test's weighted tags that the other side has, and,
where the tag set has groups or categories, the part of the relevance that each group and each
category gives (the parts of each kind add up to it).
"""
from collections import Counter
from math import log, sqrt

from ...types import ChangeContext, FeatureTable, TestCase

SLIGHT = 0.5
PARTS = ("tag_matches", "tag_main_matches", "tag_best_rarity", "tag_change_count", "tag_test_count",
         "tag_change_covered", "tag_test_covered")


class Relevance:
    name, version = "relevance", "4"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        found = ctx.change_tags
        change = None if found is None else _strengths(found.tags, found.slight)
        weights = _weights(tests)
        groups = sorted(set(ctx.tag_groups.values()))
        categories = sorted(set(ctx.tag_categories.values()))
        columns = ["relevance", *PARTS, *(f"tag_group_{group}" for group in groups),
                   *(f"tag_category_{category}" for category in categories)]
        values = []
        for test in tests:
            own = _strengths(test.tags, test.slight)
            overlap = _overlap(change, own, weights)
            if overlap is None:
                values.append([None] * len(columns))
                continue
            row = [overlap, *_parts(change, own, weights)]
            shares = _shares(change, own, weights)
            row += [sum(x for tag, x in shares.items() if ctx.tag_groups.get(tag) == group)
                    for group in groups]
            row += [sum(x for tag, x in shares.items() if ctx.tag_categories.get(tag) == category)
                    for category in categories]
            values.append(row)
        return FeatureTable(columns, [test.id for test in tests], values)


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


def _parts(change: dict[str, float], test: dict[str, float], weights: dict[str, float]) -> list[float]:
    """The values of PARTS. A shared tag covers as much as its weaker side."""
    a, b = _vector(change, weights), _vector(test, weights)
    shared = [tag for tag in a if tag in b]
    covered = sum(min(a[tag], b[tag]) for tag in shared)
    return [float(len(shared)), float(sum(change[tag] == test[tag] == 1.0 for tag in shared)),
            max((weights[tag] for tag in shared), default=0.0), float(len(change)), float(len(test)),
            covered / sum(a.values()) if a else 0.0, covered / sum(b.values()) if b else 0.0]
