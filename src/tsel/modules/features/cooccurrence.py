"""Tag relevance by co-occurrence: which tags of a change went with failures of which tags of a test.

No training. From the runs older than the change and the tags those changes had, it counts per
(change tag a, test) how often the test ran and failed under a change with tag a. For a test tag b
the pair (a, b) has the runs and failures of all tests that carry b. Smoothed toward the failure
rate of all earlier runs, p0:

    rate(a, b) = (fails + PRIOR * p0) / (runs + PRIOR)

The value of a (change, test) is the mean of the TOP highest rates over the pairs a x b. A pair never
seen has rate p0. The counts grow run by run; a list of runs that extends the one seen last is
counted from where it stopped, anything else is counted anew. Only runs given are counted, so a
change never sees its own run or a later one.
"""
from collections import defaultdict

from ...types import ChangeTags, TestCase, TestRun

PRIOR = 20.0        # runs the global rate counts for
TOP = 3             # pairs averaged
MIN_FAILURES = 30   # failures under tagged changes needed before the counts are used at all


class PairCounts:
    def __init__(self):
        self._reset()

    def _reset(self) -> None:
        self.by_tag: dict[str, dict[str, list[int]]] = defaultdict(dict)    # change tag -> test -> [runs, fails]
        self.runs = self.fails = 0          # all runs counted
        self.tagged_fails = 0               # failures under changes that have tags
        self._done, self._last = 0, None

    @property
    def p0(self) -> float:
        return (self.fails + 0.1) / (self.runs + 10.0)

    @property
    def informative(self) -> bool:
        return self.tagged_fails >= MIN_FAILURES

    def update(self, runs: list[TestRun], past: dict[str, ChangeTags], skip: set[str]) -> None:
        """runs: ordered by date, the usable history older than the change. past: commit -> its tags."""
        if not (self._done and self._done <= len(runs) and runs[self._done - 1] is self._last):
            self._reset()
        fresh = runs[self._done:]
        outcomes: dict[str, dict[str, bool]] = defaultdict(dict)
        for run in fresh:
            seen = outcomes[run.commit]
            seen[run.test] = seen.get(run.test, False) or run.outcome == "failed"
        for commit, tests in outcomes.items():
            self.runs += len(tests)
            self.fails += sum(tests.values())
            tags = past.get(commit)
            if tags is None:
                continue
            a_tags = {t for t in tags.tags if t not in skip}
            if a_tags:
                self.tagged_fails += sum(tests.values())
            for a in a_tags:
                row = self.by_tag[a]
                for test, failed in tests.items():
                    counted = row.setdefault(test, [0, 0])
                    counted[0] += 1
                    counted[1] += failed
        if fresh:
            self._done, self._last = len(runs), runs[-1]

    def values(self, change: list[str], tests: list[TestCase], skip: set[str]) -> list[float | None]:
        """One value per test; None for a test without tags. change: the tags of the change."""
        a_tags = sorted({t for t in change if t not in skip})
        carriers: dict[str, list[str]] = defaultdict(list)          # test tag -> tests that carry it
        for test in tests:
            for b in {t for t in test.tags if t not in skip}:
                carriers[b].append(test.id)
        p0 = self.p0
        rate: dict[tuple[str, str], float] = {}
        for a in a_tags:
            row = self.by_tag.get(a, {})
            for b, ids in carriers.items():
                counted = [row[i] for i in ids if i in row]
                runs, fails = sum(c[0] for c in counted), sum(c[1] for c in counted)
                rate[a, b] = (fails + PRIOR * p0) / (runs + PRIOR)
        out = []
        for test in tests:
            own = {t for t in test.tags if t not in skip}
            if not own:
                out.append(None)
                continue
            pairs = sorted((rate[a, b] for a in a_tags for b in own), reverse=True)[:TOP]
            out.append(sum(pairs) / len(pairs) if pairs else p0)
        return out
