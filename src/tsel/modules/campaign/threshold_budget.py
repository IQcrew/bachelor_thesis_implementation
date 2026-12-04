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
All scores divide by the duration plus `overhead_s` (default 0.5 s in the workspace: starting a test,
its setup and handling its result cost time besides the run itself). The overhead is used in the
score only; the budget and the times reported are the real durations.
`min_score` (average mode, "lambda"): no budget per change. Every test with risk >= theta_lo and efficiency
score >= min_score runs, so the time of a change follows its risks; `average_share_threshold` finds the
min_score that gives a target average share of the suite time over earlier changes.
`stretch`: a test with risk >= `stretch_risk` may take the total time up to `stretch` * budget past
the budget (stretch 0 = never past it).
"""
import math

from ...types import Campaign, CampaignItem, CampaignSettings, TestId

ROUNDING_S = 1e-9       # 0.1 s + 0.2 s must fit into 0.3 s


SCORES = {
    "linear": lambda risk, cost, x: risk / cost,
    "duration_power": lambda risk, cost, x: risk / cost ** x,
    "risk_power": lambda risk, cost, x: risk ** x / cost,
    "hazard": lambda risk, cost, x: -math.log1p(-min(risk, 1 - 1e-6)) / cost ** x,
}


class ThresholdBudget:
    name, version = "threshold_budget", "1"

    def __init__(self, score: str = "linear", exponent: float = 1.0, stretch: float = 0.0,
                 stretch_risk: float = 1.0, overhead_s: float = 0.0, min_score: float | None = None):
        if score not in SCORES:
            raise ValueError(f"score must be one of {sorted(SCORES)}, not {score!r}")
        if not 0 <= exponent <= 8 or not stretch >= 0 or not overhead_s >= 0:
            raise ValueError("exponent must be 0 to 8, stretch and overhead_s 0 or more")
        self.score, self.exponent, self.stretch, self.stretch_risk = score, exponent, stretch, stretch_risk
        self.overhead_s, self.min_score = overhead_s, min_score

    def average_threshold(self, changes: list[tuple[dict, dict]], target: float, settings: CampaignSettings) -> float:
        """min_score for a target average share, see average_share_threshold."""
        return average_share_threshold(self, changes, target, settings)

    def with_settings(self, **changes) -> "ThresholdBudget":
        """The same builder with some settings changed (for comparisons)."""
        settings = dict(score=self.score, exponent=self.exponent, stretch=self.stretch,
                        stretch_risk=self.stretch_risk, overhead_s=self.overhead_s, min_score=self.min_score)
        return ThresholdBudget(**{**settings, **changes})

    @classmethod
    def from_settings(cls, config):
        c = config.campaign
        return cls(c.score, c.exponent, c.stretch, c.stretch_risk, c.overhead_s)

    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign:
        if not budget_s >= 0:
            raise ValueError(f"the budget must be 0 or more seconds, not {budget_s}")
        items = sorted((self._item(test, risk, durations) for test, risk in risks.items()),
                       key=lambda i: (-i.efficiency, i.test))
        always = [i for i in items if i.risk >= settings.theta_hi]
        rest = [i for i in items if settings.theta_lo <= i.risk < settings.theta_hi]

        if self.min_score is not None:      # average mode: the budget is not used
            chosen = {i.test for i in always + [i for i in rest if i.efficiency >= self.min_score]}
            return Campaign([i for i in items if i.test in chosen], float(budget_s))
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
                            SCORES[self.score](risk, duration + self.overhead_s, self.exponent))


def average_share_threshold(builder: ThresholdBudget, changes: list[tuple[dict, dict]], target: float,
                            settings: CampaignSettings) -> float:
    """The smallest min_score at which the changes use on average at most `target` (0 to 1) of the
    time of their whole suite. changes: (risks, durations) of earlier changes; a change with no
    tests to run is (risks, durations) with all risks 0. Tests with risk >= theta_hi count as
    always chosen. Returns math.inf if even those use more than the target."""
    scored = []
    for risks, durations in changes:
        items = [builder._item(test, risk, durations) for test, risk in risks.items()]
        total = math.fsum(i.duration_s for i in items) or 1.0
        always = math.fsum(i.duration_s for i in items if i.risk >= settings.theta_hi) / total
        rest = [(i.efficiency, i.duration_s / total) for i in items if settings.theta_lo <= i.risk < settings.theta_hi]
        scored.append((always, rest))
    if not scored:
        return math.inf

    # every test of every change by decreasing score; the share grows as the threshold falls
    share = math.fsum(a for a, _ in scored) / len(scored)
    if share > target:
        return math.inf
    tests = sorted(((e, t / len(scored)) for _, rest in scored for e, t in rest), reverse=True)
    best, i = math.inf, 0
    while i < len(tests):
        score, group = tests[i][0], 0.0
        while i < len(tests) and tests[i][0] == score:       # tests with the same score come together
            group += tests[i][1]
            i += 1
        if share + group > target:
            break
        share += group
        best = score
    return best
