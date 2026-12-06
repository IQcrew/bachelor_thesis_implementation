"""The modules that workspace.toml names, put together for the pipelines."""
import json
from pathlib import Path

from . import registry
from .config import Config, ConfigError
from .modules.code.cached_parser import CachedParser
from .modules.llm.cached_tagger import CachedTagger
from .modules.risk.model_data import unpack
from .pipelines.experiment import Experiment
from .pipelines.inputs import LLM_FEATURES, uses_tags
from .pipelines.tools import DefaultModel, Simulated, Tools
from .serialize import from_dict
from .ports.history import HistorySource
from .types import CampaignSettings, ModelMeta, SimulatedChange

BUILTIN_MODEL = Path(__file__).resolve().parent / "models" / "default_c.bin"


def load_default_model(config: Config) -> DefaultModel | None:
    """The model of [risk] default_model, with its ModelMeta from the .json beside it."""
    named = config.risk.default_model
    if not named or (named == "builtin" and not config.llm_on):
        return None                 # the builtin model reads tag columns; without the LLM the fixed score scores
    path = BUILTIN_MODEL if named == "builtin" else config.resolve(named)
    try:
        blob = path.read_bytes()
        text = path.with_suffix(".json").read_text(encoding="utf-8-sig")
        meta = from_dict(ModelMeta, json.loads(text))
        unpack(f"tsel-{meta.module}", blob)             # fails if these are not the bytes of such a model
    except (OSError, ValueError) as error:
        raise ConfigError(f"[risk] default_model {path} cannot be read: {error} "
                          '(default_model = "" switches it off)') from error
    if not config.llm_on and any(uses_tags(c) for c in meta.features):
        raise ConfigError(f"[risk] default_model {path} reads tag columns, but [llm] enabled = false")
    return DefaultModel(blob, meta)


def build_tools(config: Config) -> Tools:
    def build(kind, name=None, **inputs):
        return registry.build(kind, config, name, **inputs)

    store = build("store")
    lister = build("files")
    project = config.project
    parser = CachedParser(build("parser"), store, {
        "isr_patterns": project.isr_patterns, "register_block_forms": project.register_block_forms,
        "test_run_macros": project.test_run_macros, "test_frameworks": project.test_frameworks,
        "plain_test_pattern": project.plain_test_pattern,
        "plain_test_folders": project.plain_test_folders})
    tagger = None
    if config.llm_on and config.modules.tagger != "none":
        tagger = CachedTagger(build("tagger", llm=build("llm")), store, {
            "llm": config.modules.llm, "url": config.llm.url, "model": config.llm.model})
    base_model = None
    if config.risk.base_model:
        try:
            base_model = config.resolve(config.risk.base_model).read_bytes()
        except OSError as error:
            raise ConfigError(f"[risk] base_model cannot be read: {error}") from error
    simulated = None
    if config.risk.simulated:
        simulated = Simulated(build_simulated_changes(config, config.resolve(config.risk.simulated)),
                              config.risk.simulated_share, config.risk.simulated_weight)
    return Tools(
        vcs=build("vcs", lister=lister), files=lister, parser=parser, indexer=build("indexer"), locator=build("locator"),
        llm_on=config.llm_on, tagger=tagger, features=[build("features", name) for name in config.modules.features
                  if config.llm_on or name not in LLM_FEATURES],
        input_builder=build("input_builder"), input_transform=build("input_transform"),
        transform_by_name=lambda name: build("input_transform", name), durations=build("durations"),
        history_gate=build("history_gate"), risk=build("risk"),
        risk_by_name=lambda name: build("risk", name), cold_start=build("cold_start"),
        risk_merger=build("risk_merger"), change_gate=build("change_gate"),
        campaign=build("campaign"), training_set=build("training_set"), store=store,
        snapshots=build("snapshots"),
        updater=lambda sources: build("catalog_updater", store=store, tagger=tagger, sources=sources),
        settings=CampaignSettings(theta_lo=config.campaign.theta_lo, theta_hi=config.campaign.theta_hi,
                                  target_share=config.campaign.target_share, window=config.campaign.window,
                                  cap_share=config.campaign.cap_share, gate_risk=config.campaign.gate_risk,
                                  explore_share=config.campaign.explore_share,
                                  explore_seed=config.campaign.explore_seed,
                                  explore_max_weight=config.campaign.explore_max_weight),
        history_variant=config.history.active, main_branch=project.main_branch,
        base_model=base_model, simulated=simulated, default_model=load_default_model(config))


def build_history(config: Config, path: Path) -> HistorySource:
    """The old results in the file at `path`, for import, replay and evaluate."""
    return registry.build("history", config, path=path)


def build_simulated_changes(config: Config, path: Path) -> list[SimulatedChange]:
    """The simulated failing changes in the file at `path`."""
    return registry.build("simulated", config, path=path).changes()


def build_experiment(config: Config) -> Experiment:
    """For tsel evaluate: the tools, and the modules in the variants it compares."""
    variant = config.active_history()

    def history(little, min_runs):
        return registry.create("features", "history", variant.windows, variant.days, min_runs, little)

    def gate(little, min_runs, min_failures):
        return registry.create("history_gate", config.modules.history_gate or "min_runs",
                               min_runs, min_failures, little == "bypass")

    def risk(name, columns, class_weight):
        return registry.create("risk", name, columns, class_weight)

    def baseline(name, seed):
        inputs = {"seed": seed} if name == "random" else {}
        if name == "static_reach":
            inputs["graph"] = registry.build("features", config, "static_graph")
        return registry.build("baseline", config, name, **inputs)

    return Experiment(
        tools=build_tools(config), history=history, gate=gate, risk=risk, baseline=baseline,
        evaluator=registry.build("evaluator", config), report=registry.build("report", config),
        min_runs=config.risk.min_runs, min_failures=config.risk.min_failures)
