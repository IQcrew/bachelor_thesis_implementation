"""The campaign of a change: which of the branches decides, and the average mode."""
from collections.abc import Callable

from ..ports.campaign import CampaignBuilder
from ..types import Campaign, CampaignSettings, TestId

MIN_HISTORY = 10        # average mode: earlier changes needed before the threshold is tuned

Risks = dict[TestId, float]
Durations = dict[TestId, float]
Earlier = list[tuple[Risks, Durations]]


def decide_campaign(builder: CampaignBuilder, risks: Risks, durations: Durations, settings: CampaignSettings,
                    *, no_change: bool, budget_s: float | None, earlier: Earlier | None = None,
                    within: Callable[[], Campaign] | None = None, info: dict | None = None) -> Campaign:
    """The first that applies: the change is flagged "no functional change" (gate_campaign); `within`
    (the reached tests first, inside the budget); budget_s None = average mode over `earlier`
    (`info` gets what it tuned); else the tests that fit the budget."""
    if no_change:
        return gate_campaign(builder, risks, durations, settings)
    if within is not None:
        return within()
    if budget_s is None:
        return average_campaign(builder, earlier or [], risks, durations, settings, info)
    return builder.build(risks, durations, budget_s, settings)


def gate_campaign(builder: CampaignBuilder, risks: Risks, durations: Durations,
                  settings: CampaignSettings) -> Campaign:
    """A change flagged "no functional change": nothing runs except the tests whose risk is at least
    settings.gate_risk, in case the flag is wrong (a second line of defence, whatever the budget)."""
    return builder.build(risks, durations, 0.0,
                         CampaignSettings(theta_lo=settings.gate_risk, theta_hi=settings.gate_risk))


def gated_risks(risks: Risks, settings: CampaignSettings) -> Risks:
    """The risks of a round as the window of the average mode sees them when the change was flagged
    "no functional change": only what ran anyway counts."""
    return {test: (risk if risk >= settings.gate_risk else 0.0) for test, risk in risks.items()}


def average_campaign(builder: CampaignBuilder, past: Earlier, risks: Risks, durations: Durations,
                     settings: CampaignSettings, info: dict | None = None) -> Campaign:
    """Average mode: no budget per change. The tests whose efficiency score is at least a threshold
    run, and the threshold is tuned on the last `settings.window` earlier changes (their risks and
    durations; a change with nothing to run counts with risks 0) so that on average the changes use
    `settings.target_share` of their suite time. With fewer than MIN_HISTORY earlier changes the
    campaign has a budget of that share of this change's suite time. cap_share > 0: one change takes
    at most that many times the target; the lowest scores go first (tests at theta_hi stay)."""
    whole = sum(durations.get(test, 0.0) for test in risks)
    recent = past[-settings.window:]
    if info is not None:
        info.update(changes_used=len(recent), suite_seconds=whole, tuned=len(recent) >= MIN_HISTORY)
    if len(recent) < MIN_HISTORY:
        return builder.build(risks, durations, settings.target_share * whole, settings)
    threshold = builder.average_threshold(recent, settings.target_share, settings)
    if info is not None:
        info["threshold"] = threshold
    campaign = builder.with_settings(min_score=threshold).build(risks, durations, 0.0, settings)
    if settings.cap_share > 0:
        limit, used, kept = settings.cap_share * settings.target_share * whole, 0.0, []
        for item in campaign.items:             # in decreasing efficiency
            if item.risk >= settings.theta_hi or used + item.duration_s <= limit:
                kept.append(item)
                used += item.duration_s
        campaign = Campaign(kept, 0.0)
    return campaign
