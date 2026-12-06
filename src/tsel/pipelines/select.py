"""Pipeline A: choose the tests for a change. Writes only the round (and the caches).

recall = True: recall mode. The campaign is only a prediction; it does not decide what runs, so
the results recorded later do not count as chosen by the tool.
"""
from ..ports.snapshot import SnapshotRun
from ..ports.store import StoreError
from ..types import Round, TestId
from .analysis import analyse
from .decide import decide_campaign, gated_risks
from .explore import draw, explore_seconds
from .inputs import Inputs, build_inputs, check_llm_mode, uses_tags
from .risks import ScoringModel, predict_risks
from .tools import Tools


def select(tools: Tools, base: str, head: str, budget_s: float | None = None, recall: bool = False) -> Round:
    """budget_s None = average mode (the default of the command line): no budget for this change, the
    campaign follows from the average share of suite time the settings ask for (see decide.average_campaign)."""
    if budget_s is not None and not budget_s >= 0:
        raise ValueError(f"the budget must be 0 or more seconds, not {budget_s}")
    info = {"base": base, "head": head, "budget_s": budget_s, "recall": recall}
    with tools.snapshots.start("select", info) as run:
        base = tools.vcs.commit(base).sha if base else ""
        analysis = analyse(tools, base, head, run)
        inputs = build_inputs(tools, analysis, run)
        ids = inputs.table.tests
        risks, model_version = _risks(tools, inputs, ids, run)
        run.step("risks", risks)
        durations = run.step("durations", tools.durations.durations(ids, inputs.runs))
        earlier = _earlier(tools, head, durations)
        run.step("campaign_inputs", {"mode": "budget" if budget_s is not None else "average",
                                     "budget_s": budget_s, "earlier_changes": len(earlier),
                                     "settings": tools.settings})
        no_change = run.step("no_functional_change",
                             tools.change_gate.no_functional_change(analysis.changed, inputs.change_tags))
        tuned = {}
        campaign = decide_campaign(tools.campaign, risks, durations, tools.settings, no_change=no_change,
                                   budget_s=budget_s, earlier=earlier, info=tuned)
        if not no_change and budget_s is None:
            run.step("average_threshold", tuned)
        run.step("campaign", campaign)
        exploration = None
        if tools.settings.explore_share > 0 and not recall and not no_change:
            extra = explore_seconds(tools.settings, budget_s, sum(durations.get(t, 0.0) for t in risks))
            exploration = run.step("exploration", draw(tools.settings, analysis.head.sha, risks, durations,
                                                       campaign, extra))
        rnd = Round(analysis.head.sha, analysis.head.date, None if budget_s is None else float(budget_s), analysis.changed,
                    inputs.change_tags, inputs.table, risks, campaign, model_version,
                    tools.settings.theta_lo, tools.settings.theta_hi, tools.module_versions(),
                    recall=recall, exploration=exploration)
        tools.store.put_round(run.step("round", rnd))
    return rnd


def _earlier(tools: Tools, head: str, durations: dict) -> list[tuple[dict, dict]]:
    """Risks and durations of the changes decided before: what their rounds predicted, with the
    durations of now. A round whose change had nothing to run counts with risks 0."""
    found = []
    rounds = tools.store.rounds()
    check_llm_mode(tools, rounds)
    for rnd in rounds:
        if rnd.commit == head or not rnd.risks:
            continue
        nothing = not rnd.changed and (rnd.change_tags is None or rnd.change_tags.no_functional_change)
        risks = {test: risk for test, risk in rnd.risks.items() if test in durations}
        found.append((gated_risks(risks, tools.settings) if nothing else risks, durations))
    return found


def _risks(tools: Tools, inputs: Inputs, ids: list[TestId],
           run: SnapshotRun) -> tuple[dict[TestId, float], str | None]:
    """The own model's risk for tests with history, the fixed score for the others (see predict_risks).
    With them the version of the model, if it scored any ("default" for the default model)."""
    version = tools.store.state().current_model

    def load() -> ScoringModel:
        blob, meta = tools.store.get_model(version), tools.store.meta(version)
        if blob is None or meta is None:
            raise StoreError(f"the model {version} of the state is not in the store; run tsel train")
        if not tools.llm_on and any(uses_tags(c) for c in meta.features):
            raise StoreError(f"the model {version} reads tag columns, but [llm] enabled = false; "
                             "use a new workspace for the other mode")
        transform = None if meta.input_transform == "none" else tools.transform_by_name(meta.input_transform)
        return ScoringModel(tools.risk_by_name(meta.module), blob, transform)

    risks, by = predict_risks(tools, inputs.table, ids, inputs.runs, inputs.scores, tools.history_gate,
                                  None if version is None else load, tools.default_model, run.step)
    return risks, {"default": "default", "own": version}.get(by)
