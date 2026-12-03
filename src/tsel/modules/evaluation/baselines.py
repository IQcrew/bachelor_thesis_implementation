"""The baselines: simple ways to choose tests, to compare the tool with. Each takes tests in its
own order while they fit into the budget (one that does not fit is skipped); run_all takes all."""
import random

from ...types import Campaign, CampaignItem, ChangeContext, TestCase, TestId


class _Ordered:
    version = "1"
    limited = True

    @classmethod
    def from_settings(cls, config):
        return cls()

    def choose(self, ctx: ChangeContext, tests: list[TestCase], durations: dict[TestId, float],
               budget_s: float) -> Campaign:
        left, items = budget_s + 1e-9, []
        for test in self.order(ctx, sorted(x.id for x in tests), durations):
            if not self.limited or durations[test] <= left:
                items.append(CampaignItem(test, 0.0, durations[test], 0.0))
                left -= durations[test]
        return Campaign(items, float(budget_s))


class RunAll(_Ordered):
    """The reference: every test, whatever the budget."""
    name, limited = "run_all", False

    def order(self, ctx, tests, durations):
        return tests


class Random(_Ordered):
    name = "random"

    def __init__(self, seed: int = 1):
        self.seed = seed

    @classmethod
    def from_settings(cls, config, seed: int = 1):
        return cls(seed)

    def order(self, ctx, tests, durations):
        random.Random(f"{self.seed}:{ctx.head.sha}").shuffle(tests)
        return tests


class ShortestFirst(_Ordered):
    name = "shortest_first"

    def order(self, ctx, tests, durations):
        return sorted(tests, key=lambda x: durations[x])


class FailureRate(_Ordered):
    """Highest (failures + 1) / (runs + 2) over the older runs first."""
    name = "failure_rate"

    def order(self, ctx, tests, durations):
        runs, failures = {}, {}
        for run in ctx.runs:
            runs[run.test] = runs.get(run.test, 0) + 1
            failures[run.test] = failures.get(run.test, 0) + (run.outcome == "failed")
        return sorted(tests, key=lambda x: (-(failures.get(x, 0) + 1) / (runs.get(x, 0) + 2), durations[x]))


class RecentFailure(_Ordered):
    """The test that failed last first; the ones that never failed after them, shortest first."""
    name = "recent_failure"

    def order(self, ctx, tests, durations):
        last = {}
        for run in ctx.runs:
            if run.outcome == "failed":
                last[run.test] = max(run.date.timestamp(), last.get(run.test, 0.0))
        return sorted(tests, key=lambda x: (-last.get(x, 0.0), durations[x]))
