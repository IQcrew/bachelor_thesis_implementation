"""What the risk models share: checked training data, class weights and the model bytes.

A model is saved as JSON (nothing in it is executed when it is read). Its stages are added up on
the log-odds scale; each stage keeps the names of the columns it reads, so rows are matched by name.
"""
import json
import math

import numpy as np

from ...types import FeatureTable

CLASS_WEIGHTS = ("none", "balanced")


def check_class_weight(class_weight: str) -> str:
    if class_weight not in CLASS_WEIGHTS:
        raise ValueError(f"class weight must be one of {CLASS_WEIGHTS}, not {class_weight!r}")
    return class_weight


def matrix(rows: FeatureTable, columns: list[str]) -> np.ndarray:
    """The named columns of the rows, in that order; a missing value is NaN."""
    if len(set(rows.columns)) != len(rows.columns):
        raise ValueError(f"a column name appears twice: {rows.columns}")
    absent = [c for c in columns if c not in rows.columns]
    if absent:
        raise ValueError(f"the rows lack the columns {absent}")
    picked = [rows.columns.index(c) for c in columns]
    values = [[np.nan if row[i] is None else row[i] for i in picked] for row in rows.values]
    return np.array(values, dtype=float).reshape(len(rows.values), len(columns))


def training_data(rows: FeatureTable, labels: list[bool], weights: list[float], class_weight: str):
    """(labels, weights, factor, prior).

    factor: what the weights of the failures are multiplied by while fitting ("balanced": so
    that failures weigh as much as passes; otherwise 1). It multiplies the odds a model learns,
    so the model takes log(factor) out again and its risk stays a probability.
    prior: log-odds of a failure over all rows, smoothed as (f + 1) / (n + 2).
    """
    y, w = np.array(labels, dtype=bool), np.array(weights, dtype=float)
    if not len(rows.values) == len(rows.tests) == len(y) == len(w):
        raise ValueError(f"{len(rows.values)} rows, {len(y)} labels, {len(w)} weights: they must match")
    if not (np.isfinite(w).all() and (w >= 0).all() and w.sum() > 0):
        raise ValueError("training needs rows with weights >= 0, not all 0")
    failed, passed = float(w[y].sum()), float(w[~y].sum())
    factor = passed / failed if class_weight == "balanced" and failed and passed else 1.0
    return y, w * np.where(y, factor, 1.0), factor, math.log((failed + 1) / (passed + 1))


def one_class(y: np.ndarray, w: np.ndarray) -> bool:
    """Only failures or only passes: there is nothing to tell apart."""
    return len(set(y[w > 0].tolist())) < 2


def sigmoid(margin: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(margin, -500, 500)))


def pack(format_name: str, stages: list[dict]) -> bytes:
    return json.dumps({"format": format_name, "version": 1, "stages": stages}).encode("utf-8")


def unpack(format_name: str, model: bytes) -> list[dict]:
    try:
        data = json.loads(model.decode("utf-8"))
        if data["format"] != format_name or data["version"] != 1 or not data["stages"]:
            raise ValueError("wrong format or version")
        return data["stages"]
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError(f"not a {format_name} model: {error}") from error
