"""The InputTransform modules: "none" and Google's per-commit "commit_log_zscore"."""
import dataclasses
import math
import unittest
from pathlib import Path
from statistics import fmean, pstdev

from tsel import registry
from tsel import types as t
from tsel.config import load_config

COLUMNS = ["failure_rate_last_20", "static_path", "distance_min", "paths_max", "relevance"]


def table(*rows):
    return t.FeatureTable(list(COLUMNS), [f"a.c::t{i}" for i in range(len(rows))], [list(r) for r in rows])


def expected(values):
    """Shift so that the smallest is 0, log10(1 + x), then z-score."""
    logs = [math.log10(1 + v - min(values)) for v in values]
    return [(x - fmean(logs)) / pstdev(logs) for x in logs]


def build(name):
    return registry.create("input_transform", name)


class CommitLogZscoreTest(unittest.TestCase):
    def setUp(self):
        self.module = build("commit_log_zscore")

    def column(self, result, name):
        return [row[result.columns.index(name)] for row in result.values]

    def test_graph_columns_of_the_reached_tests_are_shifted_logged_and_standardised(self):
        rows = table([0.5, 1.0, 1.0, 2.0, 1.0], [0.1, 1.0, 2.0, 5.0, 0.0], [0.2, 1.0, 5.0, 2.0, None])
        result = self.module.transform(rows)
        for got, want in zip(self.column(result, "distance_min"), expected([1, 2, 5])):
            self.assertAlmostEqual(got, want)
        for got, want in zip(self.column(result, "paths_max"), expected([2, 5, 2])):
            self.assertAlmostEqual(got, want)
        self.assertEqual((result.columns, result.tests), (rows.columns, rows.tests))

    def test_other_columns_stay(self):
        rows = table([0.5, 1.0, 1.0, 2.0, 1.0], [0.1, 1.0, 3.0, 5.0, None])
        result = self.module.transform(rows)
        for name in ("failure_rate_last_20", "static_path", "relevance"):
            self.assertEqual(self.column(result, name), self.column(rows, name))

    def test_only_reached_tests_count_and_missing_stays_missing(self):
        reached = table([0.5, 1.0, 1.0, 2.0, 1.0], [0.1, 1.0, 3.0, 5.0, 0.0])
        both = table(*reached.values, [0.3, 0.0, None, None, 0.0])
        result = self.module.transform(both)
        self.assertEqual(result.values[:2], self.module.transform(reached).values)
        self.assertEqual(result.values[2], [0.3, 0.0, None, None, 0.0])

    def test_a_column_that_is_the_same_for_all_becomes_zero(self):
        result = self.module.transform(table([0.5, 1.0, 3.0, 7.0, 1.0], [0.1, 1.0, 3.0, 7.0, 0.0]))
        self.assertEqual(self.column(result, "distance_min"), [0.0, 0.0])
        self.assertEqual(self.column(self.module.transform(table([0.5, 1.0, 3.0, 7.0, 1.0])), "paths_max"), [0.0])

    def test_the_input_is_not_changed(self):
        rows = table([0.5, 1.0, 1.0, 2.0, 1.0], [0.1, 1.0, 3.0, 5.0, 0.0])
        before = [list(row) for row in rows.values]
        self.module.transform(rows)
        self.assertEqual(rows.values, before)

    def test_tables_without_graph_columns_or_rows(self):
        plain = t.FeatureTable(["relevance"], ["a.c::one"], [[0.5]])
        self.assertEqual(self.module.transform(plain), plain)
        self.assertEqual(self.module.transform(t.FeatureTable()), t.FeatureTable())


class NoneTest(unittest.TestCase):
    def test_leaves_the_table_as_it_is(self):
        rows = table([0.5, 1.0, 1.0, 2.0, 1.0])
        self.assertEqual(build("none").transform(rows), rows)

    def test_names(self):
        for name in ("none", "commit_log_zscore"):
            module = build(name)
            self.assertEqual((module.name, module.version), (name, "1"))


class DefaultTest(unittest.TestCase):
    """Google's pre-processing is on unless the workspace switches it off."""

    def setUp(self):
        self.config = load_config(Path(__file__).resolve().parents[2] / "workspace_template")

    def built(self, setting):
        modules = dataclasses.replace(self.config.modules, input_transform=setting)
        return registry.build("input_transform", dataclasses.replace(self.config, modules=modules)).name

    def test_the_template_switches_it_on(self):
        self.assertEqual(self.config.modules.input_transform, "commit_log_zscore")

    def test_a_workspace_without_the_setting_has_it_on(self):
        self.assertEqual(self.built(None), "commit_log_zscore")

    def test_none_switches_it_off(self):
        self.assertEqual(self.built("none"), "none")


if __name__ == "__main__":
    unittest.main()
