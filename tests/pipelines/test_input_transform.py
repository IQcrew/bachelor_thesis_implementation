"""Where the InputTransform is applied: to what the model learns and predicts from, nowhere else."""
import unittest

from tsel import types as t
from tsel.pipelines.select import select
from tsel.pipelines.update_after_merge import update

from .. import fakes
from .test_pipelines import A, make_tools, results


class Times(fakes.Fake):
    """Multiplies every value."""

    def __init__(self, name, factor):
        self.name, self.factor = name, factor

    def transform(self, table):
        return t.FeatureTable(list(table.columns), list(table.tests),
                              [[v * self.factor for v in row] for row in table.values])


class Risk(fakes.FakeRisk):
    """Keeps the rows it was given."""

    def __init__(self, seen):
        self.seen = seen

    def train(self, rows, labels, weights, base=None):
        self.seen["train"] = rows.values
        return super().train(rows, labels, weights, base)

    def predict(self, model, rows):
        self.seen["predict"] = rows.values
        return super().predict(model, rows)


def tools_with(transform):
    tools, seen = make_tools(), {}
    tools.input_transform = transform
    tools.transform_by_name = {"ten": Times("ten", 10), "none": Times("none", 1)}.__getitem__
    tools.risk = Risk(seen)
    tools.risk_by_name = lambda name: tools.risk
    return tools, seen


class InputTransformTest(unittest.TestCase):
    def test_the_model_learns_and_predicts_from_transformed_rows(self):
        tools, seen = tools_with(Times("ten", 10))
        done = update(tools, "c1", results((A, "failed")))
        self.assertEqual(seen["train"], [[10.0, 5.0]])
        self.assertEqual(tools.store.meta(done.model_version).input_transform, "ten")
        rnd = select(tools, "c1", "c2", budget_s=10)
        self.assertEqual(seen["predict"], [[10.0, 5.0]])
        self.assertIn("model_inputs", tools.snapshots.runs[-1][1])
        # rounds keep the inputs as they were computed, and the fixed score comes from those
        self.assertEqual(tools.store.get_round("c1").features.values, [[1.0, 0.5]])
        self.assertEqual(rnd.features.values, [[1.0, 0.5], [1.0, 0.5]])

    def test_a_model_is_used_with_the_transform_it_was_trained_with(self):
        tools, seen = tools_with(Times("none", 1))
        update(tools, "c1", results((A, "failed")))
        tools.input_transform = Times("ten", 10)            # the setting changed after training
        select(tools, "c1", "c2", budget_s=10)
        self.assertEqual(seen["predict"], [[1.0, 0.5]])
        self.assertNotIn("model_inputs", tools.snapshots.runs[-1][1])
        self.assertEqual(tools.module_versions()["InputTransform"], "ten@1")


if __name__ == "__main__":
    unittest.main()
