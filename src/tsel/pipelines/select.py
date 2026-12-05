"""Pipeline A: choose the tests for a change. Writes only the round (and the caches).

recall = True: recall mode. The campaign is only a prediction; it does not decide what runs, so
the results recorded later do not count as chosen by the tool.
"""
from ..ports.snapshot import SnapshotRun
from ..ports.store import StoreError
from ..types import Round, TestId
from .common import (Inputs, analyse, average_campaign, build_inputs, default_risks, gate_campaign, gated_risks,
                     rows_of)
from .tools import Tools


def select(tools: Tools, base: str, head: str, budget_s: float | None = None, recall: bool = False) -> Round:
    """budget_s None = average mode (the default of the command line): no budget for this change, the
    campaign follows from the average share of suite time the settings ask for (see average_campaign)."""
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
        if run.step("no_functional_change",
                    tools.change_gate.no_functional_change(analysis.changed, inputs.change_tags)):
            campaign = gate_campaign(tools.campaign, risks, durations, tools.settings)
        elif budget_s is None:
            tuned = {}
            campaign = average_campaign(tools.campaign, earlier, risks, durations, tools.settings, tuned)
            run.step("average_threshold", tuned)
        else:
            campaign = tools.campaign.build(risks, durations, budget_s, tools.settings)
        run.step("campaign", campaign)
        rnd = Round(analysis.head.sha, analysis.head.date, None if budget_s is None else float(budget_s), analysis.changed,
                    inputs.change_tags, inputs.table, risks, campaign, model_version,
                    tools.settings.theta_lo, tools.settings.theta_hi, tools.module_versions(),
                    recall=recall)
        tools.store.put_round(run.step("round", rnd))
    return rnd


def _earlier(tools: Tools, head: str, durations: dict) -> list[tuple[dict, dict]]:
    """Risks and durations of the changes decided before: what their rounds predicted, with the
    durations of now. A round whose change had nothing to run counts with risks 0."""
    found = []
    for rnd in tools.store.rounds():
        if rnd.commit == head or not rnd.risks:
            continue
        nothing = not rnd.changed and (rnd.change_tags is None or rnd.change_tags.no_functional_change)
        risks = {test: risk for test, risk in rnd.risks.items() if test in durations}
        found.append((gated_risks(risks, tools.settings) if nothing else risks, durations))
    return found


def _risks(tools: Tools, inputs: Inputs, ids: list[TestId],
           run: SnapshotRun) -> tuple[dict[TestId, float], str | None]:
    """The own model's risk for tests with history, the fixed score for the others. Until there is an own
    model and the history has min_failures failures: the default model for all tests, or the fixed
    score if it is off. With them the version of the model, if it scored any ("default" for the default
    model)."""
    version = tools.store.state().current_model
    if tools.default_model and ids and (version is None or not tools.history_gate.enough_failures(inputs.runs)):
        run.step("history_gate", {"with_history": [], "without": ids})
        predicted = run.step("predicted", default_risks(tools, inputs.table, run))
        return predicted, "default"
    with_history, without = tools.history_gate.split(ids, inputs.runs)
    if version is None:
        with_history, without = [], ids
    run.step("history_gate", {"with_history": with_history, "without": without})
    predicted = {}
    if with_history:
        blob, meta = tools.store.get_model(version), tools.store.meta(version)
        if blob is None or meta is None:
            raise StoreError(f"the model {version} of the state is not in the store; run tsel train")
        table = inputs.table
        if meta.input_transform != "none":          # as the model learned: over all tests of the change
            table = run.step("model_inputs", tools.transform_by_name(meta.input_transform).transform(table))
        rows = run.step("model_rows", rows_of(table, with_history))     # exactly what the model gets
        predicted = tools.risk_by_name(meta.module).predict(blob, rows)
    else:
        version = None
    run.step("predicted", predicted)
    return tools.risk_merger.merge(predicted, {test: inputs.scores[test] for test in without}), version
