"""Pipeline A: choose the tests for a change. Writes only the round (and the caches).

recall = True: recall mode. The campaign is only a prediction; it does not decide what runs, so
the results recorded later do not count as chosen by the tool.
"""
from ..ports.snapshot import SnapshotRun
from ..ports.store import StoreError
from ..types import Campaign, Round, TestId
from .common import Inputs, analyse, build_inputs, rows_of
from .tools import Tools


def select(tools: Tools, base: str, head: str, budget_s: float, recall: bool = False) -> Round:
    if not budget_s >= 0:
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
        if run.step("no_functional_change",
                    tools.change_gate.no_functional_change(analysis.changed, inputs.change_tags)):
            campaign = Campaign([], float(budget_s))
        else:
            campaign = tools.campaign.build(risks, durations, budget_s, tools.settings)
        run.step("campaign", campaign)
        rnd = Round(analysis.head.sha, analysis.head.date, float(budget_s), analysis.changed,
                    inputs.change_tags, inputs.table, risks, campaign, model_version,
                    tools.settings.theta_lo, tools.settings.theta_hi, tools.module_versions(),
                    recall=recall)
        tools.store.put_round(run.step("round", rnd))
    return rnd


def _risks(tools: Tools, inputs: Inputs, ids: list[TestId],
           run: SnapshotRun) -> tuple[dict[TestId, float], str | None]:
    """The model's risk for tests with history, the fixed score for the others, and for all tests
    while there is no model. With them the version of the model, if it scored any."""
    version = tools.store.state().current_model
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
        predicted = tools.risk_by_name(meta.module).predict(blob, rows_of(table, with_history))
    else:
        version = None
    run.step("predicted", predicted)
    return tools.risk_merger.merge(predicted, {test: inputs.scores[test] for test in without}), version
