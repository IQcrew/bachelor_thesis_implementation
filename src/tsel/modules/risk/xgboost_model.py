"""RiskModel "xgboost": gradient-boosted trees. Missing values need no filling.

Training from a base model keeps the base trees and fits further trees on top of them, so the
saved model has one stage per training. A stage may read fewer columns than the next one.

xgboost is imported without scikit-learn, see _import_xgboost.
"""
import math
import sys
from importlib import import_module

import numpy as np

from ...types import FeatureTable, TestId
from .model_data import (check_class_weight, matrix, one_class, pack, sigmoid, training_data, unpack)


def _import_xgboost():
    """import xgboost loads scikit-learn (and with it pandas) if installed, which takes longer than
    the rest of a warm run. Only its scikit-learn style classes need them, and we use none. So
    scikit-learn is hidden during the import; other modules can import it afterwards as usual."""
    if "sklearn" in sys.modules or "xgboost" in sys.modules:
        return import_module("xgboost")
    sys.modules["sklearn"] = None           # an import of it now raises ImportError
    try:
        return import_module("xgboost")
    finally:
        del sys.modules["sklearn"]


xgboost = _import_xgboost()
FORMAT = "tsel-xgboost"
ROUNDS = 100
# One thread and a fixed seed: the same data gives the same model.
PARAMS = {"objective": "binary:logistic", "max_depth": 4, "eta": 0.1, "min_child_weight": 1.0,
          "lambda": 1.0, "tree_method": "hist", "seed": 0, "nthread": 1, "verbosity": 0}


class XgboostModel:
    name, version = "xgboost", "1"

    def __init__(self, columns: list[str] | None = None, class_weight: str = "none",
                 rounds: int = ROUNDS, params: dict | None = None):
        """columns: the inputs to train on; none = every column of the training rows."""
        self.feature_names = list(columns or [])
        self.class_weight = check_class_weight(class_weight)
        self.rounds, self.params = rounds, {**PARAMS, **(params or {})}

    @classmethod
    def from_settings(cls, config, class_weight: str = "none"):
        return cls(class_weight=class_weight)

    def train(self, rows: FeatureTable, labels: list[bool], weights: list[float],
              base: bytes | None = None) -> bytes:
        y, w, factor, prior = training_data(rows, labels, weights, self.class_weight)
        stages = unpack(FORMAT, base) if base is not None else []
        columns = self.feature_names or list(rows.columns)
        x = matrix(rows, columns)
        start = _margin(stages, rows) if stages else np.full(len(y), prior)
        booster = None
        if stages or not one_class(y, w):
            # Fitted from start + log(factor), the new trees come out without the class weight.
            data = xgboost.DMatrix(x, label=y.astype(float), weight=w, base_margin=start + math.log(factor))
            trees = xgboost.train(self.params, data, num_boost_round=self.rounds)
            booster = trees.save_raw(raw_format="json").decode("utf-8")
        stage = {"columns": columns, "intercept": 0.0 if stages else prior, "booster": booster}
        return pack(FORMAT, stages + [stage])

    def predict(self, model: bytes, rows: FeatureTable) -> dict[TestId, float]:
        stages = unpack(FORMAT, model)
        if not rows.tests:
            return {}
        return dict(zip(rows.tests, sigmoid(_margin(stages, rows)).tolist()))


def _margin(stages: list[dict], rows: FeatureTable) -> np.ndarray:
    """The log-odds of each row."""
    total = np.zeros(len(rows.values))
    for stage in stages:
        total += stage["intercept"]
        if stage["booster"] is None:
            continue
        trees = xgboost.Booster()
        trees.load_model(bytearray(stage["booster"].encode("utf-8")))
        data = xgboost.DMatrix(matrix(rows, stage["columns"]), base_margin=np.zeros(len(total)))
        total += trees.predict(data, output_margin=True)
    return total
