"""The risk of every test of a change: select and evaluate score the tests with this one function."""
from collections.abc import Callable
from dataclasses import dataclass

from ..ports.features import InputTransform
from ..ports.risk import HistoryGate, RiskModel
from ..types import FeatureTable, TestId, TestRun
from .tools import DefaultModel, Tools

# The inputs the default model gets as missing: it stands in where the history is not known.
HISTORY_INPUTS = ("failure_rate_last_", "runs_last_", "commits_since_failure")


@dataclass
class ScoringModel:
    """A trained model with what it needs to score: the transform of its inputs (None = none)."""
    module: RiskModel
    blob: bytes
    transform: InputTransform | None


def _keep(name: str, value):
    return value


def rows_of(table: FeatureTable, tests: list[TestId]) -> FeatureTable:
    """The rows of the given tests, in that order."""
    rows = dict(zip(table.tests, table.values))
    return FeatureTable(list(table.columns), list(tests), [rows[test] for test in tests])


def default_risks(tools: Tools, table: FeatureTable, step: Callable = _keep) -> dict[TestId, float]:
    """The default model's risk of every test of the table. It gets the columns it learned from;
    the history columns, and those the workspace does not compute, are missing."""
    model = tools.default_model
    if model.meta.input_transform != "none":
        table = step("model_inputs", tools.transform_by_name(model.meta.input_transform).transform(table))
    at = [None if name.startswith(HISTORY_INPUTS) or name not in table.columns else table.columns.index(name)
          for name in model.meta.features]
    rows = step("model_rows", FeatureTable(list(model.meta.features), list(table.tests),
                                           [[None if i is None else row[i] for i in at] for row in table.values]))
    return tools.risk_by_name(model.meta.module).predict(model.blob, rows)


def predict_risks(tools: Tools, table: FeatureTable, ids: list[TestId], runs: list[TestRun],
                  scores: dict[TestId, float], gate: HistoryGate,
                  load_model: Callable[[], ScoringModel] | None, default: DefaultModel | None,
                  step: Callable = _keep) -> tuple[dict[TestId, float], str]:
    """(risk of each test, who scored them: \"own\" if the own model scored any, \"default\", or \"fixed\"). The own model scores the tests with
    history, the fixed score (`scores`) the others. Until there is an own model (`load_model` is
    None, or called only when a test has history) and the history holds enough failures: the
    default model for all tests, or the fixed score if there is none. `runs`: older than the change.
    `step(name, value)` keeps what was computed on the way, for a snapshot."""
    if default and ids and (load_model is None or not gate.enough_failures(runs)):
        step("history_gate", {"with_history": [], "without": ids})
        return step("predicted", default_risks(tools, table, step)), "default"
    with_history, without = gate.split(ids, runs)
    if load_model is None:
        with_history, without = [], ids
    step("history_gate", {"with_history": with_history, "without": without})
    predicted = {}
    if with_history:
        model = load_model()
        if model.transform is not None:          # as the model learned: over all tests of the change
            table = step("model_inputs", model.transform.transform(table))
        rows = step("model_rows", rows_of(table, with_history))         # exactly what the model gets
        predicted = model.module.predict(model.blob, rows)
    step("predicted", predicted)
    return tools.risk_merger.merge(predicted, {test: scores[test] for test in without}), "own" if with_history else "fixed"
