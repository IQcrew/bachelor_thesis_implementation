"""FeatureProvider "relevance": the tag overlap of the change with each test, plus the aspect risk.

A tag of a change or a test has one of three strengths: 1 (main), 0.5 (slightly touched, listed in
`slight`) or 0 (not listed). The overlap is the cosine between the change's and the test's tags,
each entry being strength times how rare the tag is among the tests:
ln(1 + tagged tests / tests with the tag). So a tag that most tests carry says little, and a change
that names many tags does not give every test the full score. A change tag that no test carries
cannot match and is left out. Missing if the tagger is off or the test has no tags.

That is formula "cosine" ([relevance] formula; the workspace default is "cooccurrence", see below). Formula "coverage" asks how much of the
change's tags the test has:
  covered = Σ w(x) s_C(x) s_T(x) / Σ w(x) s_C(x) over the change's tags x that some test carries,
where a test without x but with another tag of x's group counts s_T(x) = GROUP_MATCH. Then
  a test with at least one of the change's tags: FLOOR + SPAN * covered, and FULL more if it has all
  a test that only shares groups:                GROUP_ONLY * share of Σ w s_C whose group it shares
  any other test:                                0
So the more tags a change names, the less one match counts; one match stays clearly above none, and
all of them clearly above all but one. Groups of platform tags give no credit.

The overlap uses the tags of the project (area, object, platform) as one set. The general aspects
(category "general") are left out of it; they enter only through `aspect_risk`.

Formula "cooccurrence" ([relevance] formula) learns from the history instead (see cooccurrence.py):
the value is the mean of the 3 highest smoothed failure rates of the pairs (change tag, test tag),
counted over the runs older than the change. It needs the tags the earlier changes had
(ChangeContext.past_tags). Cold start: until the earlier runs hold MIN_FAILURES failures under tagged
changes, the column holds the "cosine" overlap instead; a pair never seen has the global failure
rate. A test without tags, or a change without tags, has no value, as in the other formulas.

Columns (they do not name any tag, so the tag set can change at any time):
relevance        the overlap, 0-1
tag_change_count number of the change's tags (without the general aspects)
tag_test_count   number of the test's tags (without the general aspects)
aspect_risk      per change, the same for every test: how many of RISK_ASPECTS the change has,
                 a slightly touched one counting half. Missing if the tagger is off.
"""
from collections import Counter
from math import log, sqrt

from ...runs import usable
from ...types import ChangeContext, FeatureTable, TestCase
from .cooccurrence import PairCounts

SLIGHT = 0.5
GENERAL = "general"
NO_GROUP_CREDIT = ("general", "platform")      # tag categories whose group says nothing about closeness
FORMULAS = ("cosine", "coverage", "cooccurrence")
# "coverage"; chosen by hand, not fitted
FLOOR, SPAN, FULL = 0.3, 0.55, 0.15            # they add up to 1
GROUP_MATCH, GROUP_ONLY = 0.25, 0.15
# General aspects whose nature raises the chance that tests fail; the others are not counted.
RISK_ASPECTS = ("boundaries_limits", "numeric_precision", "memory_buffers", "indexing_iteration",
                "state_lifecycle", "timing", "interrupts_callbacks")


class Relevance:
    name, version = "relevance", "5"

    def __init__(self, formula: str = "cosine"):
        if formula not in FORMULAS:
            raise ValueError(f"[relevance] formula must be one of {', '.join(FORMULAS)}, not {formula!r}")
        self.formula = formula
        if formula != "cosine":
            self.version = f"{type(self).version}-{formula}"
        self.uses_runs = formula == "cooccurrence"      # its values depend on the history of runs
        self._counts = PairCounts()

    @classmethod
    def from_settings(cls, config):
        return cls(config.relevance.formula)

    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable:
        found = ctx.change_tags
        general = {tag for tag, category in ctx.tag_categories.items() if category == GENERAL}
        change = None if found is None else _strengths(found.tags, found.slight, general)
        risk = None if found is None else _aspect_risk(found.tags, found.slight)
        owns = [_strengths(test.tags, test.slight, general) for test in tests]
        weights = _weights(owns)
        learned = self._learned(ctx, tests, general) if self.formula == "cooccurrence" else None
        groups = {tag: group for tag, group in ctx.tag_groups.items()
                  if ctx.tag_categories.get(tag) not in NO_GROUP_CREDIT}
        columns = ["relevance", "tag_change_count", "tag_test_count", "aspect_risk"]
        values = []
        for number, own in enumerate(owns):
            if learned is not None and learned[number] is not None:
                overlap = learned[number]
            elif self.formula in ("cosine", "cooccurrence"):
                overlap = _overlap(change, own, weights)
            else:
                overlap = _coverage(change, own, weights, groups)
            if overlap is None:      # no overlap to give, but the aspect risk is the change's own
                values.append([None, None, None, risk])
            else:
                values.append([overlap, float(len(change)), float(len(own)), risk])
        return FeatureTable(columns, [test.id for test in tests], values)


    def _learned(self, ctx: ChangeContext, tests: list[TestCase], general: set[str]) -> list[float | None] | None:
        """The co-occurrence value of each test; None where the overlap formula stands in (no tags, or not
        enough failures in the earlier runs)."""
        if ctx.change_tags is None:
            return None
        history = sorted((r for r in usable(ctx.runs) if r.date < ctx.head.date and r.commit != ctx.head.sha),
                         key=lambda r: r.date)
        self._counts.update(history, ctx.past_tags, general)
        if not self._counts.informative:
            return None
        return self._counts.values(ctx.change_tags.tags, tests, general)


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


def _coverage(change: dict[str, float] | None, test: dict[str, float], weights: dict[str, float],
              groups: dict[str, str]) -> float | None:
    if change is None or not test:
        return None
    asked = _vector(change, weights)
    if not asked:
        return 0.0
    total = sum(asked.values())
    near = {groups[tag] for tag in test if tag in groups}
    covered = sum(part * (test[tag] if tag in test else GROUP_MATCH if groups.get(tag) in near else 0.0)
                  for tag, part in asked.items()) / total
    matched = sum(tag in test for tag in asked)
    if not matched:
        return GROUP_ONLY * sum(part for tag, part in asked.items() if groups.get(tag) in near) / total
    return min(1.0, FLOOR + SPAN * covered + (FULL if matched == len(asked) else 0.0))


def _vector(strengths: dict[str, float], weights: dict[str, float]) -> dict[str, float]:
    return {tag: strengths[tag] * weights[tag] for tag in sorted(strengths) if tag in weights}


def _shares(change: dict[str, float], test: dict[str, float], weights: dict[str, float]) -> dict[str, float]:
    """Shared tag -> its part of the cosine."""
    a, b = _vector(change, weights), _vector(test, weights)
    if not a or not b:
        return {}
    length = sqrt(sum(x ** 2 for x in a.values())) * sqrt(sum(x ** 2 for x in b.values()))
    return {tag: x * b[tag] / length for tag, x in a.items() if tag in b}
