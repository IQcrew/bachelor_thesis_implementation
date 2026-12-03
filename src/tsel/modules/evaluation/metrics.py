"""Evaluator "metrics": one campaign against what really happened.

Chosen tests without a recorded outcome are left out. APFDc (Elbaum: all failures equally severe,
a failing test = a fault) is given only when the campaign orders every test that ran: for each
failing test the share of the suite's time still left when it starts, half its own time counted.
"""
from ... import types as t


class Metrics:
    name, version = "metrics", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def evaluate(self, campaign: t.Campaign, outcomes: list[t.TestRun]) -> t.Metrics:
        failed = {r.test for r in outcomes if r.outcome == "failed"}
        recorded = {r.test: r.duration_s for r in outcomes}
        ran = [i for i in campaign.items if i.test in recorded]
        times = [i.duration_s if recorded[i.test] is None else recorded[i.test] for i in ran]
        caught = sum(i.test in failed for i in ran)
        whole = len({i.test for i in ran}) == len(recorded)
        return t.Metrics(
            caught, len(failed) - caught,
            caught / len(failed) if failed else None,
            caught / len(ran) if ran else None,
            2 * caught / (len(ran) + len(failed)) if ran and failed else None,
            float(sum(times)), len(ran),
            _apfdc(ran, times, failed) if failed and whole else None)


def _apfdc(order: list, times: list[float], failed: set) -> float | None:
    total = sum(times)
    if not total:
        return None
    left, shares = total, []
    for item, time in zip(order, times):
        if item.test in failed:
            shares.append((left - time / 2) / total)
        left -= time
    return sum(shares) / len(shares)
