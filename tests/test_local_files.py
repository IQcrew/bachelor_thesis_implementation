import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tsel import registry
from tsel import types as t
from tsel.config import load_config
from tsel.modules.store.local_files import LocalFiles
from tsel.ports.store import StoreError

from .contract.helpers import day, make_run, make_test
from .contract.test_store import AllStoreContracts

TEMPLATE = Path(__file__).resolve().parents[1] / "workspace_template"


def temp_dir(case):
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    return Path(tmp.name)


class LocalFilesContractTest(AllStoreContracts, unittest.TestCase):
    def make(self):
        return LocalFiles(temp_dir(self) / "data")


class LocalFilesTest(unittest.TestCase):
    def setUp(self):
        self.root = temp_dir(self) / "data"
        self.store = LocalFiles(self.root)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def test_location_comes_from_the_settings(self):
        ws = temp_dir(self) / "ws"
        shutil.copytree(TEMPLATE, ws)
        config = load_config(ws)
        store = registry.build("store", config)
        store.set_state(t.State("abc"))
        self.assertIn("abc", (ws / "data" / "state.json").read_text(encoding="utf-8"))

    def test_template_data(self):
        shutil.copytree(TEMPLATE / "data", self.root)
        self.assertEqual((self.store.tests(), self.store.runs(), self.store.rounds()), ([], [], []))
        self.assertEqual(self.store.state(), t.State())
        self.assertIn("timer", [tag.name for tag in self.store.tagset().tags])

    def test_everything_is_still_there_after_reopening(self):
        s = self.store
        s.put_tests([make_test("x")])
        s.put_tagset(t.TagSet([t.Tag("a")]))
        s.add_runs([make_run("x", 1)])
        s.put_round(t.Round("abc", day(1)))
        meta = t.ModelMeta("xgboost", "1")
        version = s.put_model(b"m", meta)
        s.put("k", b"v")
        s.set_state(t.State("abc", version))
        again = LocalFiles(self.root)
        self.assertEqual(again.tests(), [make_test("x")])
        self.assertEqual(again.tagset(), t.TagSet([t.Tag("a")]))
        self.assertEqual(again.runs(), [make_run("x", 1)])
        self.assertEqual(again.rounds(), [t.Round("abc", day(1))])
        self.assertEqual((again.get_model(version), again.get("k")), (b"m", b"v"))
        self.assertEqual(again.state(), t.State("abc", version))
        self.assertEqual((again.meta(version), again.latest()), (meta, version))
        for path in self.root.rglob("*.*"):
            if path.suffix in (".json", ".jsonl", ".yaml"):
                self.assertNotIn(b"\r", path.read_bytes(), path.name)
        self.assertEqual(list(self.root.rglob("*.tmp")), [])

    def test_run_line_of_the_readme(self):
        line = ('{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", '
                '"date": "2025-03-14T10:22:00Z", "outcome": "passed", "duration_s": 12.4, '
                '"source": "imported", "selected_by_tool": false, "full_run": true, "provisional": false}')
        self.write("test_runs.jsonl", line)          # no newline at the end, as after a hand edit
        (run,) = self.store.runs()
        self.assertEqual((run.commit, run.duration_s, run.full_run), ("a1b2c3d", 12.4, True))
        self.store.add_runs([make_run("x", 1000)])
        lines = (self.root / "test_runs.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(len(self.store.runs()), 2)

    def test_returned_runs_cannot_change_the_store(self):
        self.store.add_runs([make_run("x", 1)])
        self.store.runs()[0].outcome = "failed"
        self.assertEqual(self.store.runs()[0].outcome, "passed")

    def test_runs_written_by_another_instance_are_seen(self):
        self.assertEqual(self.store.runs(), [])
        LocalFiles(self.root).add_runs([make_run("x", 1)])
        self.assertEqual(len(self.store.runs()), 1)

    def test_catalog_file(self):
        self.write("catalog/tests.yaml",
                   "# kept comment\n\ntests:\n"
                   '  - id: "test/a.c::b"\n    name: b\n    file: test/a.c\n    tags: []\n')
        self.assertEqual(self.store.tests(), [make_test("b")])      # optional keys have defaults
        self.store.put_tests([make_test("a", description="ž")])
        text = (self.root / "catalog" / "tests.yaml").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# kept comment\n\nschema_version: 1\ntests:\n"), text)
        self.assertEqual(text.count("schema_version"), 1)
        self.assertLess(text.index("test/a.c::a"), text.index("test/a.c::b"))
        self.assertIn("ž", text)

    def test_bad_files_name_the_file(self):
        cases = {
            "catalog/tests.yaml": ("tests:\n  - id: x\n", self.store.tests),
            "catalog/tags.yaml": ("tags: [\n", self.store.tagset),
            "test_runs.jsonl": ("{\n", self.store.runs),
            "state.json": ("[]", self.store.state),
        }
        for name, (text, read) in cases.items():
            self.write(name, text)
            with self.subTest(name), self.assertRaisesRegex(StoreError, Path(name).name):
                read()

    def test_model_files_and_versions(self):
        meta = t.ModelMeta("xgboost", "1", "abc", ["x"], "default")
        first = self.store.put_model(b"a", meta)
        stored = json.loads((self.root / "models" / f"{first}.json").read_text(encoding="utf-8"))
        self.assertEqual((stored["module"], stored["features"]), ("xgboost", ["x"]))
        second = LocalFiles(self.root).put_model(b"b", meta)
        self.assertEqual((first, second), ("0001", "0002"))
        self.assertIsNone(self.store.get_model("../state"))
        self.assertIsNone(self.store.meta("../state"))
        self.write("models/0009.json", "{}")          # a write that stopped before the model
        self.assertEqual((self.store.latest(), self.store.put_model(b"c", meta)), (second, "0010"))

    def test_commit_name_cannot_leave_the_folder(self):
        with self.assertRaises(StoreError):
            self.store.put_round(t.Round("../x", day(1)))

    def test_file_system_errors_are_store_errors(self):
        self.root.parent.mkdir(parents=True, exist_ok=True)
        self.root.write_text("a file where the store folder should be", encoding="utf-8")
        calls = {
            "runs": lambda: self.store.add_runs([make_run("x", 1)]),
            "round": lambda: self.store.put_round(t.Round("abc", day(1))),
            "model": lambda: self.store.put_model(b"m", t.ModelMeta("m", "1")),
            "cache": lambda: self.store.put("k", b"v"),
            "pointer": lambda: self.store.set_state(t.State()),
        }
        for name, call in calls.items():
            with self.subTest(name), self.assertRaises(StoreError):
                call()
