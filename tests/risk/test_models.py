"""What both risk models must do, then what is special to each."""
import json
import tempfile
import unittest

from tsel import types as t
from tsel.modules.risk.logreg_model import LogregModel
from tsel.modules.risk.xgboost_model import XgboostModel
from tsel.modules.store.local_files import LocalFiles

from .helpers import near_far, rare_failures, risks, table

NEAR, FAR = [1.0, 0.5], [0.0, 0.5]


class RiskModelBehaviour:
    """MODEL is set by the subclass."""

    def trained(self, data=None, **kw):
        model = self.MODEL(**kw)
        return model, model.train(*(data or rare_failures()))

    def test_learns_which_rows_fail_and_stays_close_to_a_probability(self):
        for class_weight in ("none", "balanced"):
            with self.subTest(class_weight=class_weight):
                rows, labels, weights = rare_failures()
                model, blob = self.trained((rows, labels, weights), class_weight=class_weight)
                near, far = near_far(model, blob)
                self.assertAlmostEqual(near, 0.2, delta=0.05)
                self.assertLess(far, 0.02)
                mean = sum(model.predict(blob, rows).values()) / len(labels)
                found = model.predict(blob, rows)
                self.assertTrue(all(0 <= r <= 1 for r in found.values()))
                self.assertAlmostEqual(mean, sum(labels) / len(labels), delta=0.01)

    def test_weights_count(self):
        rows, labels, _ = rare_failures()
        model, light = self.trained((rows, labels, [0.2 if y else 1.0 for y in labels]))
        _, full = self.trained((rows, labels, [1.0] * len(labels)))
        self.assertLess(near_far(model, light)[0], near_far(model, full)[0] / 2)

    def test_missing_values(self):
        model, blob = self.trained()
        for risk in risks(model, blob, [[None, None], [1.0, None]]):
            self.assertTrue(0 <= risk <= 1)

    def test_a_column_with_no_value_at_all(self):
        rows, labels, weights = rare_failures()
        for row in rows.values:
            row[1] = None
        model, blob = self.trained((rows, labels, weights))
        self.assertGreater(risks(model, blob, [NEAR])[0], risks(model, blob, [FAR])[0])

    def test_columns_are_matched_by_name(self):
        model, blob = self.trained()
        swapped = risks(model, blob, [[0.5, 1.0, 9.0]], columns=("age", "near", "new"))
        self.assertEqual(swapped, risks(model, blob, [NEAR]))
        with self.assertRaisesRegex(ValueError, "age"):
            risks(model, blob, [[1.0]], columns=("near",))

    def test_only_the_named_columns(self):
        model, blob = self.trained(columns=["near"])
        self.assertEqual(model.feature_names, ["near"])
        self.assertEqual(len(risks(model, blob, [[1.0]], columns=("near",))), 1)

    def test_training_is_repeatable(self):
        model = self.MODEL()
        data = rare_failures()
        self.assertEqual(risks(model, model.train(*data), [NEAR]), risks(model, model.train(*data), [NEAR]))

    def test_a_history_with_no_failure_gives_a_low_constant_risk(self):
        rows, labels, weights = rare_failures(98)
        model, blob = self.trained((rows, [False] * 98, weights), class_weight="balanced")
        for risk in risks(model, blob, [NEAR, FAR]):
            self.assertAlmostEqual(risk, 1 / 100)

    def test_bad_training_data(self):
        model = self.MODEL()
        rows = table(["near"], [[1.0], [0.0]])
        for labels, weights in (([True], [1.0, 1.0]), ([True, False], [1.0]),
                                ([True, False], [0.0, 0.0]), ([True, False], [-1.0, 2.0])):
            with self.assertRaises(ValueError):
                model.train(rows, labels, weights)
        with self.assertRaises(ValueError):
            model.train(t.FeatureTable(["near"]), [], [])
        with self.assertRaises(ValueError):
            self.MODEL(class_weight="some")

    def test_only_its_own_models_are_read(self):
        model = self.MODEL()
        other = json.dumps({"format": "other", "version": 1, "stages": []}).encode()
        for blob in (b"", b"\x80nonsense", b"[1]", other):
            with self.assertRaises(ValueError):
                model.predict(blob, table(["near"], [[1.0]]))

    def test_no_rows_to_predict(self):
        model, blob = self.trained()
        self.assertEqual(model.predict(blob, t.FeatureTable(["near", "age"])), {})

    def test_saved_in_the_model_store_and_loaded_by_another_instance(self):
        model, blob = self.trained()
        with tempfile.TemporaryDirectory() as folder:
            store = LocalFiles(folder)
            meta = t.ModelMeta(model.name, model.version, "abc", ["near", "age"], "default")
            version = store.put_model(blob, meta)
            loaded = store.get_model(version)
        self.assertEqual(risks(self.MODEL(), loaded, [NEAR, FAR]), risks(model, blob, [NEAR, FAR]))


class XgboostModelTest(RiskModelBehaviour, unittest.TestCase):
    MODEL = XgboostModel

    def test_continues_from_a_base_model(self):
        model, base = self.trained(columns=["near"])
        rows, labels, weights = rare_failures(200, seed=2)
        # In this workspace the near tests never fail.
        labels = [y and not row[0] for y, row in zip(labels, rows.values)]
        for class_weight in ("none", "balanced"):
            with self.subTest(class_weight=class_weight):
                own = XgboostModel(class_weight=class_weight)
                blob = own.train(rows, labels, weights, base=base)
                self.assertLess(near_far(own, blob)[0], near_far(model, base)[0] / 2)

    def test_continuing_on_the_same_data_stays_a_probability(self):
        model, base = self.trained()
        own = XgboostModel(class_weight="balanced")
        blob = own.train(*rare_failures(), base=base)
        near, far = near_far(own, blob)
        self.assertAlmostEqual(near, 0.2, delta=0.05)
        self.assertLess(far, 0.02)

    def test_a_base_model_needs_its_columns(self):
        _, base = self.trained()
        with self.assertRaisesRegex(ValueError, "age"):
            XgboostModel().train(table(["near"], [[1.0], [0.0]]), [True, False], [1.0, 1.0], base=base)


class LogregModelTest(RiskModelBehaviour, unittest.TestCase):
    MODEL = LogregModel

    def test_missing_is_told_apart_from_the_filled_value(self):
        values = [[None] if i % 2 else [float(i % 5)] for i in range(400)]
        labels = [row[0] is None and i % 4 == 1 for i, row in enumerate(values)]
        model = LogregModel()
        blob = model.train(table(["since"], values), labels, [1.0] * 400)
        missing, filled = risks(model, blob, [[None], [2.0]], columns=("since",))
        self.assertGreater(missing, 0.3)
        self.assertLess(filled, 0.1)

    def test_no_base_model(self):
        model, blob = self.trained()
        with self.assertRaisesRegex(ValueError, "base"):
            model.train(*rare_failures(), base=blob)


if __name__ == "__main__":
    unittest.main()
