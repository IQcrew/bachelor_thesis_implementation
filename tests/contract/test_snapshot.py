"""Contract of RunSnapshots, and what "json_folder" writes."""
import json
import tempfile
import unittest
from pathlib import Path

from tsel import registry
from tsel import types as t
from tsel.config import ConfigError, load_config
from tsel.ports.snapshot import SnapshotError
from tsel.serialize import from_dict

from .helpers import day

TEMPLATE = (Path(__file__).resolve().parents[2] / "workspace_template" / "workspace.toml").read_text(
    encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name).resolve()
        self.root = self.ws / "intermediates"

    def make(self, keep=10):
        return registry.create("snapshots", "json_folder", self.root, keep)

    def folders(self):
        return sorted(p for p in self.root.iterdir() if p.is_dir()) if self.root.exists() else []

    def read(self, folder, name):
        return json.loads((folder / name).read_text(encoding="utf-8"))


class RunFolderTest(Base):
    def test_a_step_writes_a_numbered_file_and_returns_its_value(self):
        entity = t.Entity("f", "f", "function", "a.c")
        with self.make().start("select", {"head": "abc"}) as run:
            changed = [entity]
            self.assertIs(run.step("changed_entities", changed), changed)
            run.step("risks", {"test/a.c::one": 0.5})
        folder, = self.folders()
        self.assertTrue(folder.name.endswith("-select"))
        self.assertEqual(sorted(p.name for p in folder.iterdir()),
                         ["01_changed_entities.json", "02_risks.json", "run.json"])
        self.assertEqual(from_dict(t.Entity, self.read(folder, "01_changed_entities.json")[0]), entity)
        self.assertEqual(self.read(folder, "02_risks.json"), {"test/a.c::one": 0.5})

    def test_run_json_lists_the_run_and_its_steps(self):
        with self.make().start("select", {"head": "abc"}) as run:
            run.step("tests", [t.TestCase("a.c::one", "one", "a.c")])
            run.step("diff", t.Diff("x", "y"))
            folder, = self.folders()
            self.assertEqual(self.read(folder, "run.json")["status"], "running")
        meta = self.read(folder, "run.json")
        self.assertEqual((meta["command"], meta["info"], meta["status"], meta["error"]),
                         ("select", {"head": "abc"}, "ok", None))
        self.assertLessEqual(meta["started"], meta["finished"])
        self.assertEqual([(s["file"], s["type"]) for s in meta["steps"]],
                         [("01_tests.json", "list[TestCase]"), ("02_diff.json", "Diff")])
        self.assertEqual(meta["steps"][1]["bytes"], (folder / "02_diff.json").stat().st_size)

    def test_a_failed_run_is_kept_with_its_error(self):
        with self.assertRaises(KeyError):
            with self.make().start("update") as run:
                run.step("one", 1)
                raise KeyError("boom")
        folder, = self.folders()
        meta = self.read(folder, "run.json")
        self.assertEqual(meta["status"], "failed")
        self.assertIn("KeyError", meta["error"])
        self.assertEqual(self.read(folder, "01_one.json"), 1)

    def test_short_values_stay_on_one_line(self):
        table = t.FeatureTable(["a", "b"], [f"test/some/long/path.c::test_number_{i}" for i in range(9)],
                               [[0.25, None]] * 9)
        with self.make().start("select") as run:
            run.step("inputs", table)
        text = (self.folders()[0] / "01_inputs.json").read_text(encoding="utf-8")
        self.assertIn('\n    [0.25, null],\n', text)
        self.assertEqual(from_dict(t.FeatureTable, json.loads(text)), table)

    def test_a_row_of_numbers_is_one_line_however_long(self):
        row = [1 / 3, None, 0.0] * 12
        with self.make().start("select") as run:
            run.step("inputs", t.FeatureTable([f"c{i}" for i in range(36)], ["a.c::one"], [row]))
        text = (self.folders()[0] / "01_inputs.json").read_text(encoding="utf-8")
        self.assertIn(json.dumps(row), text)

    def test_other_values(self):
        with self.make().start("train") as run:
            run.step("split", (["a"], []))
            run.step("model", b"12345")
            run.step("date", {"head": day(0)})
            run.step("nothing", None)
        folder, = self.folders()
        self.assertEqual(self.read(folder, "01_split.json"), [["a"], []])
        self.assertEqual(self.read(folder, "02_model.json"), {"binary_bytes": 5})
        self.assertEqual(self.read(folder, "03_date.json"), {"head": "2025-03-01T00:00:00Z"})
        self.assertIsNone(self.read(folder, "04_nothing.json"))

    def test_a_value_that_is_not_plain_data_is_an_error(self):
        for value in (object(), (x for x in []), {1, 2}):
            with self.subTest(value=value), self.assertRaises(SnapshotError):
                with self.make().start("select") as run:
                    run.step("bad", value)

    def test_names_that_are_not_safe_file_names_are_errors(self):
        for command in ("", "../x", "a b"):
            with self.subTest(command), self.assertRaises(SnapshotError):
                self.make().start(command)
        with self.make().start("select") as run:
            for step in ("", "../x", "a/b"):
                with self.subTest(step), self.assertRaises(SnapshotError):
                    run.step(step, 1)

    def test_a_folder_that_cannot_be_written_is_a_snapshot_error(self):
        self.root.write_text("a file, not a folder", encoding="utf-8")
        with self.assertRaises(SnapshotError):
            self.make().start("select")


class KeepTest(Base):
    def runs(self, count, keep):
        snapshots = self.make(keep)
        for i in range(count):
            with snapshots.start("select") as run:
                run.step("number", i)

    def numbers(self):
        return [self.read(folder, "01_number.json") for folder in self.folders()]

    def test_only_the_newest_runs_are_kept_and_names_sort_by_time(self):
        self.runs(5, keep=3)
        self.assertEqual(self.numbers(), [2, 3, 4])

    def test_a_lower_setting_deletes_more(self):
        self.runs(4, keep=10)
        self.runs(1, keep=2)
        self.assertEqual(self.numbers(), [3, 0])

    def test_other_files_and_folders_are_never_deleted(self):
        (self.root / "mine").mkdir(parents=True)
        (self.root / "20000101T000000.000000Z-select").mkdir()      # named like a run, but no run.json
        (self.root / "notes.txt").write_text("x", encoding="utf-8")
        self.runs(3, keep=1)
        self.assertTrue((self.root / "mine").is_dir())
        self.assertTrue((self.root / "20000101T000000.000000Z-select").is_dir())
        self.assertTrue((self.root / "notes.txt").is_file())
        self.assertEqual(len(self.folders()), 3)

    def test_keep_zero_switches_snapshots_off(self):
        self.runs(2, keep=3)
        value = [1]
        with self.make(0).start("select") as run:
            self.assertIs(run.step("number", value), value)
        self.assertEqual(self.numbers(), [0, 1])        # nothing written, nothing deleted

    def test_negative_keep_is_an_error(self):
        with self.assertRaises(ValueError):
            self.make(-1)


class SettingsTest(Base):
    def config(self, text):
        (self.ws / "workspace.toml").write_text(text, encoding="utf-8")
        return load_config(self.ws)

    def test_template(self):
        snapshots = registry.build("snapshots", self.config(TEMPLATE))
        self.assertEqual((snapshots.name, snapshots.version), ("json_folder", "1"))
        self.assertEqual((snapshots.root, snapshots.keep), (self.root, 100))

    def test_the_section_is_optional_and_checked(self):
        without = TEMPLATE[:TEMPLATE.index("[snapshots]")]
        self.assertEqual((self.config(without).snapshots.keep, self.config(without).snapshots.path),
                         (100, "intermediates"))
        self.assertEqual(self.config(without + "[snapshots]\nkeep = 3\n").snapshots.keep, 3)
        for line in ("keep = -1", "count = 3", 'keep = "3"'):
            with self.subTest(line), self.assertRaises(ConfigError):
                self.config(without + f"[snapshots]\n{line}\n")


if __name__ == "__main__":
    unittest.main()
