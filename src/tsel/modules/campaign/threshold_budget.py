"""CampaignBuilder "threshold_budget", see README step 5 of pipeline A.

Tests with risk >= theta_hi always run, however long they take. Their time comes out of the budget
first. What is left is filled with tests of risk >= theta_lo by decreasing efficiency (risk per
second; one that does not fit is skipped), or with the single test of highest risk that fits, if
its risk is higher than the sum of those. All chosen tests run in decreasing efficiency.

Whether the likely failures count against the budget is not said in the README; here they do.
"""
import math

from ...types import Campaign, CampaignItem, CampaignSettings, TestId

ROUNDING_S = 1e-9       # 0.1 s + 0.2 s must fit into 0.3 s


class ThresholdBudget:
    name, version = "threshold_budget", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign:
        if not budget_s >= 0:
            raise ValueError(f"the budget must be 0 or more seconds, not {budget_s}")
        items = sorted((_item(test, risk, durations) for test, risk in risks.items()),
                       key=lambda i: (-i.efficiency, i.test))
        always = [i for i in items if i.risk >= settings.theta_hi]
        rest = [i for i in items if settings.theta_lo <= i.risk < settings.theta_hi]

        left = budget_s - math.fsum(i.duration_s for i in always) + ROUNDING_S
        fill = _by_efficiency(rest, left)
        best = min((i for i in rest if i.duration_s <= left), key=lambda i: (-i.risk, i.test), default=None)
        if best is not None and best.risk > math.fsum(i.risk for i in fill):
            fill = [best]
        chosen = {i.test for i in always + fill}
        return Campaign([i for i in items if i.test in chosen], float(budget_s))


def _by_efficiency(items: list[CampaignItem], left: float) -> list[CampaignItem]:
    taken = []
    for item in items:
        if item.duration_s <= left:
            taken.append(item)
            left -= item.duration_s
    return taken


def _item(test: TestId, risk: float, durations: dict[TestId, float]) -> CampaignItem:
    duration = durations.get(test)
    if duration is None or not duration > 0:
        raise ValueError(f"{test}: needs a duration above 0, not {duration}")
    if not 0 <= risk <= 1:
        raise ValueError(f"{test}: risk must be 0 to 1, not {risk}")
    return CampaignItem(test, float(risk), float(duration), risk / duration)
