"""Fit the model on all stored rounds and runs, save it as a new version and use it."""
import dataclasses

from ..ports.snapshot import SnapshotRun
from ..types import ModelMeta
from .inputs import check_llm_mode, training_rounds
from .simulated import add_simulated
from .tools import Tools


def train(tools: Tools) -> str | None:
    """The new model version; None while there is nothing to learn from."""
    with tools.snapshots.start("train") as run:
        return train_step(tools, run)


def train_step(tools: Tools, run: SnapshotRun) -> str | None:
    rounds = tools.store.rounds()
    check_llm_mode(tools, rounds)
    data = tools.training_set.build(training_rounds(tools.input_transform, rounds), tools.store.runs())
    if not data.labels:
        return None
    if tools.simulated:
        data = add_simulated(tools, data)
    run.step("training_set", data)
    blob = tools.risk.train(data.rows, data.labels, data.weights, tools.base_model)
    state = tools.store.state()
    meta = ModelMeta(tools.risk.name, tools.risk.version, state.last_analyzed_commit,
                     list(tools.risk.feature_names or data.rows.columns), tools.history_variant,
                     tools.input_transform.name)
    version = tools.store.put_model(blob, run.step("model_meta", meta))
    state = dataclasses.replace(state, current_model=version)
    tools.store.set_state(run.step("state", state))
    return version
