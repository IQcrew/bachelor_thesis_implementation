"""RiskModel "logreg": logistic regression, the comparison for the trees. It starts from scratch
only: a base model is refused.

Logistic regression needs every value: a missing one is filled with the median of the training
rows, and a column that had missing values gets a second input "is missing", so the model can tell
the two apart (README leaves this open). Inputs are then scaled to mean 0 and deviation 1.
"""
import math

import numpy as np
from sklearn.linear_model import LogisticRegression

from ...types import FeatureTable, TestId
from .model_data import (check_class_weight, matrix, one_class, pack, sigmoid, training_data, unpack)

FORMAT = "tsel-logreg"


class LogregModel:
    name, version = "logreg", "1"

    def __init__(self, columns: list[str] | None = None, class_weight: str = "none", c: float = 1.0):
        """columns: the inputs to train on; none = every column of the training rows.
        c: inverse strength of the L2 penalty."""
        self.feature_names = list(columns or [])
        self.class_weight = check_class_weight(class_weight)
        self.c = c

    @classmethod
    def from_settings(cls, config, class_weight: str = "none"):
        return cls(class_weight=class_weight)

    def train(self, rows: FeatureTable, labels: list[bool], weights: list[float],
              base: bytes | None = None) -> bytes:
        if base is not None:
            raise ValueError("logreg cannot continue from a base model; leave [risk] base_model empty")
        y, w, factor, prior = training_data(rows, labels, weights, self.class_weight)
        columns = self.feature_names or list(rows.columns)
        x = matrix(rows, columns)
        missing = np.isnan(x)
        stage = {"columns": columns,
                 "fill": [float(np.median(c[~m])) if not m.all() else 0.0 for c, m in zip(x.T, missing.T)],
                 "flagged": [i for i, m in enumerate(missing.T) if m.any() and not m.all()]}
        z = _inputs(stage, x)
        mean, scale = z.mean(axis=0), z.std(axis=0)
        scale[scale == 0] = 1.0
        stage |= {"mean": mean.tolist(), "scale": scale.tolist()}
        if one_class(y, w) or not z.shape[1]:
            stage |= {"coef": [0.0] * z.shape[1], "intercept": prior}
        else:
            fitted = LogisticRegression(C=self.c, max_iter=1000)
            fitted.fit((z - mean) / scale, y, sample_weight=w)
            stage |= {"coef": fitted.coef_[0].tolist(),
                      "intercept": float(fitted.intercept_[0]) - math.log(factor)}
        return pack(FORMAT, [stage])

    def predict(self, model: bytes, rows: FeatureTable) -> dict[TestId, float]:
        stage, = unpack(FORMAT, model)
        if not rows.tests:
            return {}
        z = _inputs(stage, matrix(rows, stage["columns"]))
        margin = (z - stage["mean"]) / stage["scale"] @ np.array(stage["coef"]) + stage["intercept"]
        return dict(zip(rows.tests, sigmoid(margin).tolist()))


def _inputs(stage: dict, x: np.ndarray) -> np.ndarray:
    """The filled columns, then the "is missing" ones."""
    missing = np.isnan(x)
    filled = np.where(missing, np.array(stage["fill"]), x)
    return np.hstack([filled, missing[:, stage["flagged"]].astype(float)])
