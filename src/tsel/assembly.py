"""The modules that workspace.toml names, put together for the pipelines."""
from . import registry
from .config import Config, ConfigError
from .modules.code.cached_parser import CachedParser
from .modules.llm.cached_tagger import CachedTagger
from .pipelines.experiment import Experiment
from .pipelines.tools import Simulated, Tools
from .types import CampaignSettings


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
    if config.modules.tagger != "none":
        tagger = CachedTagger(build("tagger"), store, {
            "llm": config.modules.llm, "url": config.llm.url, "model": config.llm.model})
    base_model = None
    if config.risk.base_model:
        try:
            base_model = config.resolve(config.risk.base_model).read_bytes()
        except OSError as error:
            raise ConfigError(f"[risk] base_model cannot be read: {error}") from error
    simulated = None
    if config.risk.simulated:
        source = build("simulated", path=config.resolve(config.risk.simulated))
        simulated = Simulated(source.changes(), config.risk.simulated_share, config.risk.simulated_weight)
    return Tools(
        vcs=build("vcs", lister=lister), files=lister, parser=parser, indexer=build("indexer"), locator=build("locator"),
        tagger=tagger, features=[build("features", name) for name in config.modules.features],
        input_builder=build("input_builder"), input_transform=build("input_transform"),
        transform_by_name=lambda name: build("input_transform", name), durations=build("durations"),
        history_gate=build("history_gate"), risk=build("risk"),
        risk_by_name=lambda name: build("risk", name), cold_start=build("cold_start"),
        risk_merger=build("risk_merger"), change_gate=build("change_gate"),
        campaign=build("campaign"), training_set=build("training_set"), store=store,
        snapshots=build("snapshots"),
        updater=lambda sources: build("catalog_updater", store=store, tagger=tagger, sources=sources),
        settings=CampaignSettings(config.campaign.theta_lo, config.campaign.theta_hi, config.campaign.target_share,
                                  config.campaign.window, config.campaign.cap_share, config.campaign.gate_risk),
        history_variant=config.history.active, main_branch=project.main_branch,
        base_model=base_model, simulated=simulated)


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
        return registry.build("baseline", config, name, **({"seed": seed} if name == "random" else {}))

    return Experiment(
        tools=build_tools(config), history=history, gate=gate, risk=risk, baseline=baseline,
        evaluator=registry.build("evaluator", config), report=registry.build("report", config),
        min_runs=config.risk.min_runs, min_failures=config.risk.min_failures)
