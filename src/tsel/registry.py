"""Settings name -> implementation. A new module is one line in MODULES."""
from importlib import import_module

# kind -> the interfaces (ports) that a module of this kind implements
INTERFACES = {
    "vcs": ("VersionControl",),
    "files": ("FileLister",),
    "parser": ("SourceParser",),
    "indexer": ("CodeIndexer",),
    "locator": ("ChangeLocator",),
    "llm": ("LlmClient",),
    "tagger": ("Tagger",),
    "drafter": ("TagSetDrafter",),
    "rater": ("RelevanceRater",),
    "store": ("CatalogStore", "RunStore", "RoundStore", "ModelStore", "CacheStore", "StateStore", "Store"),
    "history": ("HistorySource",),
    "simulated": ("SimulatedSource",),
    "catalog_updater": ("CatalogUpdater",),
    "features": ("FeatureProvider",),
    "input_builder": ("InputBuilder",),
    "input_transform": ("InputTransform",),
    "durations": ("DurationProvider",),
    "history_gate": ("HistoryGate",),
    "risk": ("RiskModel",),
    "cold_start": ("ColdStartScorer",),
    "risk_merger": ("RiskMerger",),
    "training_set": ("TrainingSetBuilder",),
    "change_gate": ("ChangeGate",),
    "campaign": ("CampaignBuilder",),
    "evaluator": ("Evaluator",),
    "baseline": ("Baseline",),
    "report": ("Report",),
    "snapshots": ("RunSnapshots",),
}

# kind -> name in workspace.toml -> "module:Class", imported only when used
MODULES: dict[str, dict[str, str]] = {kind: {} for kind in INTERFACES}
MODULES["vcs"]["git_cli"] = "tsel.modules.vcs.git_cli:GitCli"
MODULES["files"]["globs"] = "tsel.modules.files.globs:Globs"
MODULES["files"]["json"] = "tsel.modules.files.json_file:JsonFile"
MODULES["parser"]["c_raw"] = "tsel.modules.code.c_raw:CRawParser"
MODULES["indexer"]["graph"] = "tsel.modules.code.graph:Graph"
MODULES["locator"]["by_hash"] = "tsel.modules.code.by_hash:ByHash"
MODULES["llm"]["local_llama"] = "tsel.modules.llm.local_llama:LocalLlama"
MODULES["tagger"]["llm_tagger"] = "tsel.modules.llm.llm_tagger:LlmTagger"
MODULES["store"]["local_files"] = "tsel.modules.store.local_files:LocalFiles"
MODULES["history"]["history_json"] = "tsel.modules.history.history_json:HistoryJson"
MODULES["simulated"]["simulated_json"] = "tsel.modules.history.simulated_json:SimulatedJson"
MODULES["features"]["history"] = "tsel.modules.features.history:History"
MODULES["features"]["static_graph"] = "tsel.modules.features.static_graph:StaticGraph"
MODULES["features"]["relevance"] = "tsel.modules.features.relevance:Relevance"
MODULES["features"]["change_scope"] = "tsel.modules.features.change_scope:ChangeScope"
MODULES["features"]["executed"] = "tsel.modules.features.executed:Executed"
MODULES["features"]["change_shape"] = "tsel.modules.features.change_shape:ChangeShape"
MODULES["features"]["test_side"] = "tsel.modules.features.test_side:TestSide"
MODULES["features"]["change_labels"] = "tsel.modules.features.change_labels:ChangeLabelColumns"
MODULES["input_builder"]["join"] = "tsel.modules.features.join:Join"
MODULES["input_transform"]["none"] = "tsel.modules.features.input_transform:NoTransform"
MODULES["input_transform"]["commit_log_zscore"] = "tsel.modules.features.input_transform:CommitLogZscore"
MODULES["durations"]["run_statistic"] = "tsel.modules.features.run_statistic:RunStatistic"
MODULES["history_gate"]["min_runs"] = "tsel.modules.risk.min_runs:MinRuns"
MODULES["risk"]["xgboost"] = "tsel.modules.risk.xgboost_model:XgboostModel"
MODULES["risk"]["logreg"] = "tsel.modules.risk.logreg_model:LogregModel"
MODULES["campaign"]["threshold_budget"] = "tsel.modules.campaign.threshold_budget:ThresholdBudget"
MODULES["cold_start"]["fixed_score"] = "tsel.modules.risk.fixed_score:FixedScore"
MODULES["risk_merger"]["union"] = "tsel.modules.risk.union:Union"
MODULES["training_set"]["from_rounds"] = "tsel.modules.risk.from_rounds:FromRounds"
MODULES["change_gate"]["entities_and_flag"] = "tsel.modules.campaign.entities_and_flag:EntitiesAndFlag"
MODULES["catalog_updater"]["sync"] = "tsel.modules.catalog.sync:Sync"
MODULES["evaluator"]["metrics"] = "tsel.modules.evaluation.metrics:Metrics"
MODULES["report"]["tables"] = "tsel.modules.evaluation.tables:Tables"
MODULES["baseline"]["run_all"] = "tsel.modules.evaluation.baselines:RunAll"
MODULES["baseline"]["random"] = "tsel.modules.evaluation.baselines:Random"
MODULES["baseline"]["failure_rate"] = "tsel.modules.evaluation.baselines:FailureRate"
MODULES["baseline"]["recent_failure"] = "tsel.modules.evaluation.baselines:RecentFailure"
MODULES["baseline"]["shortest_first"] = "tsel.modules.evaluation.baselines:ShortestFirst"
MODULES["baseline"]["static_reach"] = "tsel.modules.evaluation.baselines:StaticReach"
MODULES["snapshots"]["json_folder"] = "tsel.modules.snapshot.json_folder:JsonFolder"

# Where the name comes from: [store] kind, a key of [modules], a default, or the caller.
SETTINGS = {"vcs": "vcs", "parser": "analyzer", "tagger": "tagger", "history": "history",
            "features": "features", "risk": "risk", "cold_start": "cold_start", "campaign": "campaign"}
DEFAULTS = {"files": "globs", "indexer": "graph", "locator": "by_hash", "llm": "local_llama", "drafter": "llm_drafter",
            "catalog_updater": "sync", "input_builder": "join", "durations": "run_statistic",
            "history_gate": "min_runs", "risk_merger": "union", "training_set": "from_rounds",
            "change_gate": "entities_and_flag", "evaluator": "metrics", "report": "tables",
            "snapshots": "json_folder", "simulated": "simulated_json", "input_transform": "commit_log_zscore"}
CHOSEN_BY_CALLER = {"rater", "baseline"}


def load(kind: str, name: str) -> type:
    if kind not in MODULES:
        raise ValueError(f"unknown module kind {kind!r}")
    if name not in MODULES[kind]:
        known = ", ".join(sorted(MODULES[kind])) or "none yet"
        raise ValueError(f"unknown {kind} module {name!r}; available: {known}")
    module, cls = MODULES[kind][name].split(":")
    return getattr(import_module(module), cls)


def create(kind: str, name: str, *args, **kwargs):
    return load(kind, name)(*args, **kwargs)


def build(kind: str, config, name: str | None = None, **inputs):
    """The module that workspace.toml names (or the default), set up from the settings.

    inputs: what is not a setting, e.g. the path of a history file. name is needed
    where the settings list several modules (features) or the caller chooses.
    """
    if name is None:
        if kind == "store":
            name = config.store.kind
        else:
            name = getattr(config.modules, SETTINGS.get(kind, kind), None) or DEFAULTS.get(kind)
        if not isinstance(name, str):
            raise ValueError(f"give the name of the {kind} module; settings have {name}")
    return load(kind, name).from_settings(config, **inputs)
