"""Contracts of the implementations of the feature, duration and cold-start interfaces, built from
the template settings as the pipelines will build them."""
import dataclasses
import unittest
from pathlib import Path

from tsel import registry
from tsel import types as t
from tsel.config import load_config

from .helpers import day, make_run, make_test, plain

CONFIG = load_config(Path(__file__).resolve().parents[2] / "workspace_template")
ONE, TWO = make_test("one", tags=["uart"]), make_test("two")
ENTITY = t.Entity("f", "f", "function", "a.c")
CONTEXT = t.ChangeContext(
    "x", t.CommitInfo("y", ["x"], day(1)), t.Diff("x", "y"), [ENTITY],
    t.CodeIndex([ENTITY], test_map={"f": [ONE.id]}), t.ChangeTags(["uart"]),
    [make_run("one", 0)], ["x", "y"])


def build(kind, name=None):
    return registry.build(kind, CONFIG, name)


class FeatureModulesContract(unittest.TestCase):
    def groups(self):
        return [build("features", name).compute(CONTEXT, [ONE, TWO]) for name in CONFIG.modules.features]

    def test_every_group_has_one_row_per_test(self):
        for table in self.groups():
            plain(self, table)
            self.assertEqual(table.tests, [ONE.id, TWO.id])
            self.assertTrue(all(len(row) == len(table.columns) for row in table.values))
            self.assertTrue(all(v is None or isinstance(v, float) for row in table.values for v in row))

    def test_modules_have_name_and_version(self):
        for kind, names in (("features", CONFIG.modules.features), ("input_builder", [None]),
                            ("durations", [None]), ("history_gate", [None]),
                            ("risk_merger", [None]), ("cold_start", [None])):
            for name in names:
                module = build(kind, name)
                self.assertTrue(module.name and module.version)
                self.assertTrue(name is None or module.name == name)

    def test_from_inputs_to_one_risk_list(self):
        rows = plain(self, build("input_builder").join(self.groups()))
        # the template waits for more failures than this context has
        few = dataclasses.replace(CONFIG, risk=dataclasses.replace(CONFIG.risk, min_failures=0))
        with_history, without = registry.build("history_gate", few).split(rows.tests, CONTEXT.runs)
        self.assertEqual((with_history, without), ([ONE.id], [TWO.id]))
        scores = build("cold_start").risk(rows)
        self.assertEqual(set(scores), set(rows.tests))
        self.assertTrue(all(0 <= r <= 1 for r in scores.values()))
        merged = build("risk_merger").merge({ONE.id: 0.3}, {TWO.id: scores[TWO.id]})
        self.assertEqual(set(merged), {ONE.id, TWO.id})
        durations = build("durations").durations(rows.tests, CONTEXT.runs)
        self.assertTrue(all(durations[x] > 0 for x in rows.tests))


if __name__ == "__main__":
    unittest.main()
