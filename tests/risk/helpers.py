import random
import statistics

from tsel import types as t


def table(columns, values):
    return t.FeatureTable(list(columns), [f"test/a.c::t{i}" for i in range(len(values))],
                          [list(v) for v in values])


def rare_failures(n=2000, seed=1):
    """Test-level rows: "near" tests fail in 20 % of cases, far ones in 0.5 %; one in ten is near.
    "age" says nothing and is often missing."""
    rng = random.Random(seed)
    values, labels = [], []
    for i in range(n):
        near = float(i % 10 == 0)
        values.append([near, None if rng.random() < 0.5 else rng.random()])
        labels.append(rng.random() < (0.2 if near else 0.005))
    return table(["near", "age"], values), labels, [1.0] * n


def risks(model, blob, values, columns=("near", "age")):
    return list(model.predict(blob, table(columns, values)).values())


def near_far(model, blob):
    """The mean risk of the near and of the far rows of rare_failures() (true: 0.2 and 0.005)."""
    rows, _, _ = rare_failures()
    found = list(model.predict(blob, rows).values())
    return [statistics.fmean(r for r, row in zip(found, rows.values) if row[0] == near)
            for near in (1.0, 0.0)]
