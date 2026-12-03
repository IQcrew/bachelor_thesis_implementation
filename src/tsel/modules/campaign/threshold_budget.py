"""CampaignBuilder "threshold_budget", see README step 5 of pipeline A.

Tests with risk >= theta_hi always run, however long they take. Their time comes out of the budget
first. What is left is filled with tests of risk >= theta_lo by decreasing efficiency (risk per
second; one that does not fit is skipped), or with the single test of highest risk that fits, if
its risk is higher than the sum of those. All chosen tests run in decreasing efficiency.

Whether the likely failures count against the budget is not said in the README; here they do.

The efficiency score is a setting (`score` in [campaign]); "linear" is the original:
- linear:         risk / duration
- duration_power: risk / duration ** p      (0 < p <= 1; p = 1 is linear, p = 0 ranks by risk alone)
- risk_power:     risk ** k / duration       (k >= 1; k = 1 is linear)
- hazard:         -ln(1 - risk) / duration ** p   (grows faster than the risk itself, so high risk
                  counts for more: 20 % -> 0.22, 40 % -> 0.51, 80 % -> 1.61)
`stretch`: a test with risk >= `stretch_risk` may take the total time up to `stretch` * budget past
the budget (stretch 0 = never past it).
"""
import math

from ...types import Campaign, CampaignItem, CampaignSettings, TestId

ROUNDING_S = 1e-9       # 0.1 s + 0.2 s must fit into 0.3 s


SCORES = {
    "linear": lambda risk, duration, x: risk / duration,
    "duration_power": lambda risk, duration, x: risk / duration ** x,
    "risk_power": lambda risk, duration, x: risk ** x / duration,
    "hazard": lambda risk, duration, x: -math.log1p(-min(risk, 1 - 1e-6)) / duration ** x,
}


class ThresholdBudget:
    name, version = "threshold_budget", "1"

    def __init__(self, score: str = "linear", exponent: float = 1.0, stretch: float = 0.0,
                 stretch_risk: float = 1.0):
        if score not in SCORES:
            raise ValueError(f"score must be one of {sorted(SCORES)}, not {score!r}")
        if not 0 <= exponent <= 8 or not stretch >= 0:
            raise ValueError("exponent must be 0 to 8 and stretch 0 or more")
        self.score, self.exponent, self.stretch, self.stretch_risk = score, exponent, stretch, stretch_risk

    @classmethod
    def from_settings(cls, config):
        c = config.campaign
        return cls(c.score, c.exponent, c.stretch, c.stretch_risk)

    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign:
        if not budget_s >= 0:
            raise ValueError(f"the budget must be 0 or more seconds, not {budget_s}")
        items = sorted((self._item(test, risk, durations) for test, risk in risks.items()),
                       key=lambda i: (-i.efficiency, i.test))
        always = [i for i in items if i.risk >= settings.theta_hi]
        rest = [i for i in items if settings.theta_lo <= i.risk < settings.theta_hi]

        left = budget_s - math.fsum(i.duration_s for i in always) + ROUNDING_S
        fill = self._by_efficiency(rest, left, self.stretch * budget_s)
        best = min((i for i in rest if i.duration_s <= left), key=lambda i: (-i.risk, i.test), default=None)
        if best is not None and best.risk > math.fsum(i.risk for i in fill):
            fill = [best]
        chosen = {i.test for i in always + fill}
        return Campaign([i for i in items if i.test in chosen], float(budget_s))

    def _by_efficiency(self, items: list[CampaignItem], left: float, extra: float) -> list[CampaignItem]:
        """left may go below 0 by at most `extra`, and only for tests with risk >= stretch_risk."""
        taken = []
        for item in items:
            room = left + extra if item.risk >= self.stretch_risk else left
            if item.duration_s <= room:
                taken.append(item)
                left -= item.duration_s
        return taken

    def _item(self, test: TestId, risk: float, durations: dict[TestId, float]) -> CampaignItem:
        duration = durations.get(test)
        if duration is None or not duration > 0:
            raise ValueError(f"{test}: needs a duration above 0, not {duration}")
        if not 0 <= risk <= 1:
            raise ValueError(f"{test}: risk must be 0 to 1, not {risk}")
        return CampaignItem(test, float(risk), float(duration),
                            SCORES[self.score](risk, duration, self.exponent))
