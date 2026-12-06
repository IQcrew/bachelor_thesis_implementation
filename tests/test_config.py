import importlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tsel import registry
from tsel.assembly import build_tools, load_default_model
from tsel.config import ConfigError, load_config

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "workspace_template" / "workspace.toml").read_text(encoding="utf-8")


class ConfigTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name).resolve()

    def load(self, text=TEMPLATE):
        (self.ws / "workspace.toml").write_text(text, encoding="utf-8")
        return load_config(self.ws)

    def test_template(self):
        cfg = self.load()
        self.assertEqual(cfg.project.main_branch, "main")
        self.assertEqual(cfg.project.test_run_macros, ["RUN_TEST", "T_RUN"])
        self.assertEqual(cfg.store.kind, "local_files")
        self.assertEqual(cfg.modules.vcs, "git_cli")
        self.assertEqual(cfg.modules.features, ["history", "static_graph", "relevance", "change_scope"])
        self.assertEqual(cfg.active_history().windows, [20, 100])
        self.assertEqual(cfg.campaign.theta_hi, 0.8)
        self.assertEqual(cfg.risk.min_runs, 1)

    def test_the_default_model(self):
        line = 'default_model = "builtin"'
        self.assertIn(line, TEMPLATE)
        found = load_default_model(self.load())
        self.assertEqual((found.meta.module, len(found.meta.features)), ("xgboost", 27))
        self.assertIsNone(load_default_model(self.load(TEMPLATE.replace(line, 'default_model = ""'))))
        with self.assertRaisesRegex(ConfigError, "default_model .*gone.bin cannot be read"):
            load_default_model(self.load(TEMPLATE.replace(line, 'default_model = "gone.bin"')))

    def load_real(self, text=TEMPLATE):
        """With a repo folder that exists, so that the modules can be built."""
        subprocess.run(["git", "init", "-q", str(self.ws)], check=True)
        return self.load(text.replace('repo = "CHANGE_ME"', 'repo = "."'))

    def test_llm_on_by_default(self):
        cfg = self.load_real()
        self.assertTrue(cfg.llm_on)
        tools = build_tools(cfg)
        self.assertIsNotNone(tools.tagger)
        self.assertIn("relevance", [f.name for f in tools.features])

    def test_the_relevance_formulas(self):
        for formula in ("cosine", "coverage", "cooccurrence"):
            text = TEMPLATE.replace('formula = "cooccurrence"', f'formula = "{formula}"')
            self.assertEqual(self.load(text).relevance.formula, formula)
        with self.assertRaisesRegex(ConfigError, "cosine, coverage or cooccurrence"):
            self.load(TEMPLATE.replace('formula = "cooccurrence"', 'formula = "other"'))

    def test_cooccurrence_needs_the_runs_and_is_left_out_without_the_llm(self):
        text = TEMPLATE
        tools = build_tools(self.load_real(text))
        self.assertTrue(next(f for f in tools.features if f.name == "relevance").uses_runs)
        off = build_tools(self.load_real(text.replace('enabled = true', 'enabled = false')))
        self.assertNotIn("relevance", [f.name for f in off.features])

    def test_llm_off_has_no_tagger_no_tag_inputs_and_no_builtin_model(self):
        cfg = self.load_real(TEMPLATE.replace('enabled = true', 'enabled = false'))
        self.assertFalse(cfg.llm_on)
        tools = build_tools(cfg)
        self.assertIsNone(tools.tagger)
        self.assertIsNone(tools.default_model)
        self.assertEqual([f.name for f in tools.features], ["history", "static_graph", "change_scope"])

    def test_llm_off_refuses_a_default_model_with_tag_columns(self):
        cfg = self.load(TEMPLATE.replace('enabled = true', 'enabled = false'))
        cfg.risk.default_model = str(ROOT / "src" / "tsel" / "models" / "default_c.bin")
        with self.assertRaisesRegex(ConfigError, "tag columns"):
            load_default_model(cfg)

    def test_enabled_must_be_a_flag(self):
        with self.assertRaises(ConfigError):
            self.load(TEMPLATE.replace('enabled = true', 'enabled = "no"'))

    def test_relative_paths_are_relative_to_the_workspace(self):
        cfg = self.load(TEMPLATE.replace('repo = "CHANGE_ME"', 'repo = "../project"'))
        self.assertEqual(cfg.resolve(cfg.store.path), self.ws / "data")
        self.assertEqual(cfg.repo_path, self.ws.parent / "project")

    def test_absolute_store_path(self):
        other = (self.ws / "elsewhere").as_posix()
        cfg = self.load(TEMPLATE.replace('path = "data"', f'path = "{other}"'))
        self.assertEqual(cfg.resolve(cfg.store.path).as_posix(), other)

    def test_settings_of_further_interfaces_are_optional(self):
        self.assertIsNone(self.load().modules.indexer)
        cfg = self.load(TEMPLATE.replace('vcs = "git_cli"', 'vcs = "git_cli"\nindexer = "other"'))
        self.assertEqual(cfg.modules.indexer, "other")

    def test_store_path_is_left_to_the_store(self):
        cfg = self.load(TEMPLATE.replace('path = "data"', 'path = "postgres://host/db"'))
        self.assertEqual(cfg.store.path, "postgres://host/db")

    def test_example_workspaces(self):
        for name, macros in (("ws_cjson", ["RUN_TEST"]), ("ws_rtdrive", ["T_RUN"])):
            with self.subTest(name):
                if not (ROOT / name / "workspace.toml").exists():
                    self.skipTest(f"{name} not present")        # workspaces are not in git
                self.assertEqual(load_config(ROOT / name).project.test_run_macros, macros)

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_config(self.ws)

    def test_errors(self):
        cases = {
            "unknown key": TEMPLATE.replace("theta_lo", "theta_low"),
            "missing key": TEMPLATE.replace('main_branch = "main"', ""),
            "unknown section": TEMPLATE + "\n[extra]\n",
            "unknown active variant": TEMPLATE.replace('active = "default"', 'active = "short"'),
            "thresholds": TEMPLATE.replace("theta_lo = 0.001", "theta_lo = 0.9"),
            "duration stat": TEMPLATE.replace('duration_stat = "median"', 'duration_stat = "max"'),
            "wrong type": TEMPLATE.replace("min_runs = 1", 'min_runs = "1"'),
            "not toml": "[project",
        }
        for name, text in cases.items():
            with self.subTest(name), self.assertRaises(ConfigError):
                self.load(text)


class RegistryTest(unittest.TestCase):
    def test_unknown_name_lists_the_known_ones(self):
        with self.assertRaisesRegex(ValueError, "local_files"):
            registry.create("store", "sqlite")

    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            registry.create("nothing", "x")

    def test_every_entry_imports(self):
        for kind, names in registry.MODULES.items():
            for name in names:
                with self.subTest(f"{kind}/{name}"):
                    cls = registry.load(kind, name)
                    self.assertEqual(cls.name, name)
                    self.assertTrue(cls.version)
                    self.assertTrue(callable(cls.from_settings))

    def test_replacing_a_module_is_one_registry_line(self):
        registry.MODULES["history"]["fake"] = "tests.fakes:FakeHistory"
        self.addCleanup(registry.MODULES["history"].pop, "fake")
        self.assertEqual(registry.create("history", "fake").commits(), [])


class BuildFromSettingsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name).resolve()
        repo = self.ws / "repo"
        subprocess.run(["git", "init", "--quiet", str(repo)], check=True, capture_output=True)
        text = (TEMPLATE.replace('repo = "CHANGE_ME"', 'repo = "repo"')
                .replace('main_branch = "main"', 'main_branch = "trunk"'))
        (self.ws / "workspace.toml").write_text(text, encoding="utf-8")
        self.config = load_config(self.ws)

    def test_store(self):
        store = registry.build("store", self.config)
        self.assertEqual((store.name, store.root), ("local_files", self.ws / "data"))

    def test_parser_gets_its_patterns_from_the_settings(self):
        self.config.project.isr_patterns = ["*_isr"]
        self.config.project.register_block_forms = ["address"]
        facts = registry.build("parser", self.config).parse_file(
            "a.c", "#define G (&g)\nvoid x_isr(void) { }\n")
        self.assertEqual([(e.kind, e.register_block) for e in facts.entities],
                         [("macro", True), ("isr", False)])

    def test_version_control(self):
        vcs = registry.build("vcs", self.config)
        self.assertEqual((vcs.repo, vcs.main_branch), (self.ws / "repo", "trunk"))
        self.assertTrue(vcs.matches("CHANGE_ME/a.h"))
        self.assertFalse(vcs.matches("readme.md"))

    def test_history_gets_its_file_from_the_caller(self):
        path = self.ws / "history.json"
        path.write_text('{"commits": []}', encoding="utf-8")
        self.assertEqual(list(registry.build("history", self.config, path=path).commits()), [])

    def test_another_name_and_a_new_module(self):
        registry.MODULES["features"]["fake"] = "tests.fakes:FakeFeatures"
        self.addCleanup(registry.MODULES["features"].pop, "fake")
        self.assertEqual(registry.build("features", self.config, name="fake").name, "fake")

    def test_module_that_is_not_there_yet(self):
        with mock.patch.dict(registry.MODULES["risk"], clear=True):
            with self.assertRaisesRegex(ValueError, "xgboost"):
                registry.build("risk", self.config)

    def test_default_where_the_settings_name_none(self):
        with mock.patch.dict(registry.MODULES["history_gate"], clear=True):
            with self.assertRaisesRegex(ValueError, "min_runs"):        # the default is asked for
                registry.build("history_gate", self.config)
        self.assertEqual(registry.build("locator", self.config).name, "by_hash")
        registry.MODULES["locator"]["fake"] = "tests.fakes:FakeFeatures"
        self.addCleanup(registry.MODULES["locator"].pop, "fake")
        self.config.modules.locator = "fake"          # a settings line wins over the default
        self.assertEqual(registry.build("locator", self.config).name, "fake")

    def test_every_interface_is_registered(self):
        """Each Protocol in ports belongs to a kind; each kind gets its name from somewhere."""
        protocols = set()
        for path in (ROOT / "src" / "tsel" / "ports").glob("*.py"):
            module = importlib.import_module(f"tsel.ports.{path.stem}")
            protocols |= {n for n, v in vars(module).items()
                          if getattr(v, "_is_protocol", False) and v.__module__ == module.__name__}
        protocols.discard("Module")          # the base of the others
        self.assertEqual(protocols, {n for names in registry.INTERFACES.values() for n in names})
        for kind in registry.MODULES:
            with self.subTest(kind):
                sources = [kind == "store", kind in registry.SETTINGS, kind in registry.DEFAULTS,
                           kind in registry.CHOSEN_BY_CALLER]
                self.assertTrue(any(sources))
        self.assertEqual(set(registry.MODULES), set(registry.INTERFACES))
