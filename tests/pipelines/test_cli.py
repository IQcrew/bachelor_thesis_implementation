"""End to end on the mini C project: the command line, the real modules, a real git repository.
The language model is off."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tsel.cli import main

from ..test_git_cli import TempRepo

MINI = Path(__file__).resolve().parents[1] / "fixtures" / "mini_c"
FILES = {p.relative_to(MINI).as_posix(): p.read_text(encoding="utf-8")
         for folder in ("src", "test") for p in (MINI / folder).iterdir()}
NAMES = ("test_send_writes_data", "test_irq_stores_byte", "test_parity", "test_read_with_timeout")


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.ws = self.folder / "ws"
        self.repo = TempRepo(self)
        self.first = self.repo.commit(FILES)
        changed = dict(FILES)
        changed["src/uart.c"] = (MINI / "changes" / "uart_real_change.c").read_text(encoding="utf-8")
        self.change = self.repo.commit(changed)
        commented = dict(changed)
        commented["src/util.c"] = "/* only a comment */\n" + changed["src/util.c"]
        self.comment = self.repo.commit(commented)

    def tsel(self, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            found = main([str(a) for a in args])
        self.assertEqual(found, code, out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    def init(self, llm_off=False):
        self.tsel("init", "--ws", self.ws, "--repo", self.repo.path)
        settings = self.ws / "workspace.toml"
        text = settings.read_text(encoding="utf-8")
        for old, new in (('["CHANGE_ME/**/*.c", "CHANGE_ME/**/*.h"]', '["src/*.c", "src/*.h"]'),
                         ('["CHANGE_ME/**/*.c"]', '["test/*.c"]'),
                         ('tagger = "llm_tagger"', 'tagger = "llm_tagger"' if llm_off else 'tagger = "none"'),
                         ('enabled = true', 'enabled = false' if llm_off else 'enabled = true'),
                         ('min_failures = 10', 'min_failures = 0')):   # the mini history has few
            self.assertIn(old, text)
            text = text.replace(old, new)
        settings.write_text(text, encoding="utf-8")

    def select(self, base, head, *extra):
        out = self.folder / "campaign.json"
        self.tsel("select", "--ws", self.ws, "--base", base, "--head", head,
                  "--budget", "100", "--out", out, *extra)
        return json.loads(out.read_text(encoding="utf-8"))

    def runs(self, failed=()):
        return [{"test": f"test/test_uart.c::{n}", "outcome": "failed" if n in failed else "passed",
                 "duration_s": 1.5} for n in NAMES]

    def results(self, failed=()):
        path = self.folder / "results.json"
        path.write_text(json.dumps({"full_run": True, "runs": self.runs(failed)}), encoding="utf-8")
        return path

    def test_from_a_new_workspace_to_a_trained_model(self):
        self.init()
        self.assertIn("4 active", self.tsel("add-tests", "--ws", self.ws, "--commit", self.first))

        cold = self.select(self.first, self.change)
        self.assertEqual(cold["model_version"], "default")       # the built-in model
        self.assertIn("test/test_uart.c::test_send_writes_data", [i["test"] for i in cold["tests"]])

        self.tsel("update", "--ws", self.ws, "--commit", self.first, "--results", self.results())
        self.tsel("update", "--ws", self.ws, "--commit", self.change,
                  "--results", self.results(failed=("test_send_writes_data",)))
        self.assertIn("model 0", self.tsel("train", "--ws", self.ws))

        # a change of a comment only: nothing to run
        self.assertEqual(self.select(self.change, self.comment, "--recall")["tests"], [])
        # a real change now goes through the model
        warm = self.select(self.first, self.change)
        self.assertNotIn(warm["model_version"], (None, "default"))

        self.assertTrue(list((self.ws / "intermediates").iterdir()))
        shutil.rmtree(self.ws / "data" / "cache")           # the cache can be deleted at any time
        self.assertEqual(self.select(self.first, self.change)["tests"], warm["tests"])

    def test_without_the_llm_nothing_uses_tags(self):
        """[llm] enabled = false with the tagger still named: no server is asked (none runs here)."""
        self.init(llm_off=True)
        self.tsel("add-tests", "--ws", self.ws, "--commit", self.first)
        cold = self.select(self.first, self.change)
        self.assertIsNone(cold["model_version"])                 # no builtin model: the fixed score
        self.tsel("update", "--ws", self.ws, "--commit", self.first, "--results", self.results())
        self.tsel("update", "--ws", self.ws, "--commit", self.change,
                  "--results", self.results(failed=("test_send_writes_data",)))
        self.assertIn("model 0", self.tsel("train", "--ws", self.ws))
        meta = json.loads(next((self.ws / "data" / "models").glob("*.json")).read_text(encoding="utf-8"))
        self.assertTrue(meta["features"])
        self.assertFalse([c for c in meta["features"] if c in ("relevance", "aspect_risk") or c.startswith("tag_")])
        self.assertNotIn(self.select(self.first, self.change)["model_version"], (None, "default"))
        # switching the mode on a used workspace is refused
        settings = self.ws / "workspace.toml"
        settings.write_text(settings.read_text(encoding="utf-8").replace("enabled = false", "enabled = true"),
                            encoding="utf-8")
        self.assertIn("new workspace", self.tsel("train", "--ws", self.ws, code=1))

    def test_import_and_replay(self):
        self.init()
        history = self.folder / "history.json"
        history.write_text(json.dumps({"commits": [
            {"sha": sha, "date": f"2030-01-0{n}T00:00:00Z", "full_run": True, "runs": self.runs()}
            for n, sha in enumerate((self.first, self.change, self.comment), 1)]}), encoding="utf-8")
        out = self.tsel("replay", "--ws", self.ws, "--history", history, "--budget", "100", "--warmup", "1")
        self.assertIn("3 commits, 2 predicted, 12 runs", out)
        self.assertIn("0 commits imported, 3 already there",
                      self.tsel("import", "--ws", self.ws, "--history", history))

    def test_errors_are_a_message_not_a_traceback(self):
        self.assertIn("workspace.toml", self.tsel("train", "--ws", self.folder / "nowhere", code=1))
        self.init()
        self.assertIn("nonsense", self.tsel("add-tests", "--ws", self.ws, "--commit", "nonsense", code=1))
        self.assertIn("exists", self.tsel("init", "--ws", self.ws, "--repo", self.repo.path, code=1))


if __name__ == "__main__":
    unittest.main()
