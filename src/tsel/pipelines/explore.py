"""The optional exploration slice: a few random tests the campaign did not choose also run, so the
model sees tests it would never pick.

The extra time is `explore_share` of the budget (average mode: target_share of the suite time). Every
test the campaign did not choose is drawn independently with the same probability p, set so that the
drawn tests take the extra time on average. A run of a drawn test stands for 1 / p such tests in
training (inverse-propensity weight, see FromRounds). Tests that were neither chosen nor drawn have
no run and no label: they are never counted as passed.
"""
import hashlib
import random
from dataclasses import dataclass

from ..types import Campaign, CampaignItem, CampaignSettings, Exploration, Round, TestId, TestRun


def explore_seconds(settings: CampaignSettings, budget_s: float | None, suite_s: float) -> float:
    """The extra time for one change: the share of its budget, or in average mode of the target share of the suite."""
    base = budget_s if budget_s is not None else settings.target_share * suite_s
    return settings.explore_share * base


def draw(settings: CampaignSettings, commit: str, risks: dict[TestId, float], durations: dict[TestId, float],
         campaign: Campaign, extra_s: float) -> Exploration | None:
    """The tests drawn from those the campaign did not choose; None if nothing can be drawn."""
    chosen = {item.test for item in campaign.items}
    pool = sorted(t for t in risks if t not in chosen and durations.get(t, 0) > 0)
    total = sum(durations[t] for t in pool)
    if extra_s <= 0 or not total > 0:
        return None
    p = min(1.0, extra_s / total)
    rng = random.Random(seed_of(settings.explore_seed, commit))
    items = [CampaignItem(t, float(risks[t]), float(durations[t]), 0.0) for t in pool if rng.random() < p]
    return Exploration(p, settings.explore_seed, items)


def seed_of(seed: int, commit: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{seed}:{commit}".encode()).digest()[:8], "big")


@dataclass
class Estimate:
    """What the exploration says about the campaigns of the rounds that drew it."""
    changes: int = 0
    explored: int = 0               # explored runs
    explored_failed: int = 0
    chosen_failed: int = 0          # failed runs of chosen tests in those rounds
    missed_estimate: float = 0.0    # explored failures, each counted 1 / p: failures of unchosen tests

    @property
    def recall(self) -> float | None:
        """Estimated share of the failures that the campaigns caught; None without a failure."""
        total = self.chosen_failed + self.missed_estimate
        return self.chosen_failed / total if total else None


def estimate(rounds: list[Round], runs: list[TestRun]) -> Estimate:
    """Recall of the campaigns from the explored runs of main. Rounds with a full run are left out."""
    found = Estimate()
    by_commit: dict[str, list[TestRun]] = {}
    for run in runs:
        if not run.provisional:
            by_commit.setdefault(run.commit, []).append(run)
    for rnd in rounds:
        if rnd.exploration is None or rnd.recall or rnd.commit not in by_commit:
            continue
        here = by_commit[rnd.commit]
        if any(r.full_run for r in here):
            continue
        found.changes += 1
        explored = {item.test for item in rnd.exploration.items}
        failed = {r.test for r in here if r.outcome == "failed"}
        found.chosen_failed += len({r.test for r in here if r.selected_by_tool and r.outcome == "failed"})
        found.explored += len(explored)
        hit = len(explored & failed)
        found.explored_failed += hit
        found.missed_estimate += hit / rnd.exploration.probability
    return found
