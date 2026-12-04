"""RiskModel and CampaignBuilder: every implementation, built from the template settings."""
import unittest
from pathlib import Path

from tsel import registry
from tsel import types as t
from tsel.config import load_config

from .. import fakes
from .helpers import plain

CONFIG = load_config(Path(__file__).resolve().parents[2] / "workspace_template")
ROWS = t.FeatureTable(["changed"], [f"t{i}" for i in range(20)], [[float(i % 2)] for i in range(20)])
LABELS = [i % 4 == 1 for i in range(20)]


class RiskModelContract(unittest.TestCase):
    def models(self):
        return [registry.build("risk", CONFIG, name) for name in registry.MODULES["risk"]] + [fakes.FakeRisk()]

    def test_train_gives_bytes_that_predict_every_row(self):
        for model in self.models():
            with self.subTest(model=model.name):
                self.assertTrue(model.name and model.version)
                self.assertIsInstance(model.feature_names, list)
                blob = model.train(ROWS, LABELS, [1.0] * 20)
                self.assertIsInstance(blob, bytes)
                found = model.predict(blob, ROWS)
                self.assertEqual(list(found), ROWS.tests)
                self.assertTrue(all(type(r) is float and 0 <= r <= 1 for r in found.values()))

    def test_the_settings_name_a_model(self):
        self.assertEqual(registry.build("risk", CONFIG).name, "xgboost")


class CampaignBuilderContract(unittest.TestCase):
    def test_chosen_tests(self):
        risks = {"a": 0.9, "b": 0.5, "c": 0.0}
        durations = {"a": 2.0, "b": 1.0, "c": 1.0}
        settings = t.CampaignSettings(CONFIG.campaign.theta_lo, CONFIG.campaign.theta_hi)
        # the template's overhead_s is left out here: the fake's efficiency is risk / duration
        real = registry.build("campaign", CONFIG)
        real = real.with_settings(overhead_s=0.0) if hasattr(real, "with_settings") else real
        for builder in (real, fakes.FakeCampaign()):
            with self.subTest(builder=builder.name):
                self.assertTrue(builder.name and builder.version)
                campaign = plain(self, builder.build(risks, durations, 10.0, settings))
                self.assertEqual(campaign.budget_s, 10.0)
                self.assertEqual([i.test for i in campaign.items], ["b", "a"])
                self.assertEqual([i.efficiency for i in campaign.items], [0.5, 0.45])


if __name__ == "__main__":
    unittest.main()
