"""Loading workspace.toml. Keys of workspace_template are required (except where a default is
written here); unknown keys are errors."""
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path

from .serialize import from_dict


class ConfigError(ValueError):
    pass


@dataclass
class Project:
    repo: str
    sources: list[str]
    tests: list[str]
    main_branch: str
    test_run_macros: list[str]      # macros that run a test case, e.g. RUN_TEST
    isr_patterns: list[str] = field(default_factory=lambda: ["*_IRQHandler"])
    register_block_forms: list[str] = field(default_factory=lambda: ["cast"])     # cast | address
    test_frameworks: list[str] = field(default_factory=lambda: ["auto"])        # see c_raw/frameworks
    plain_test_pattern: str = "*"                   # "plain": names of the test functions
    plain_test_folders: list[str] = field(default_factory=list)                 # "plain": empty = all
    file_list: str = "files.json"                   # read when [modules] files = "json"


@dataclass
class Modules:
    vcs: str
    analyzer: str
    tagger: str
    features: list[str]
    risk: str
    cold_start: str
    campaign: str
    history: str
    # Interfaces with a default in the registry; a line here is only needed to change one.
    indexer: str | None = None
    locator: str | None = None
    llm: str | None = None
    drafter: str | None = None
    rater: str | None = None
    catalog_updater: str | None = None
    input_builder: str | None = None
    durations: str | None = None
    history_gate: str | None = None
    risk_merger: str | None = None
    training_set: str | None = None
    change_gate: str | None = None
    evaluator: str | None = None
    report: str | None = None
    snapshots: str | None = None
    input_transform: str | None = None
    files: str | None = None


@dataclass
class StoreSettings:
    kind: str
    path: str


@dataclass
class HistoryVariant:
    name: str
    windows: list[int]
    days: list[int]


@dataclass
class HistorySettings:
    active: str
    variant: list[HistoryVariant]


@dataclass
class RiskSettings:
    base_model: str
    min_runs: int
    min_failures: int
    default_model: str = "builtin"   # used until the own model takes over: builtin | a .bin file | "" = off
    simulated: str = ""             # file of simulated failing changes to train with; empty = none
    simulated_share: float = 0.25
    simulated_weight: float = 0.5


@dataclass
class CampaignConfig:
    theta_lo: float
    theta_hi: float
    duration_stat: str
    default_duration_s: float
    score: str = "linear"               # efficiency score: linear | duration_power | risk_power | hazard
    exponent: float = 1.0               # p or k of the score (1 = as linear for the power scores)
    stretch: float = 0.0                # tests with risk >= stretch_risk may exceed the budget by this share of it
    stretch_risk: float = 1.0
    target_share: float = 0.05          # average mode (select without --budget): average share of the suite time
    window: int = 100                   # average mode: earlier changes that tune the threshold
    cap_share: float = 0.0              # average mode: one change takes at most this many times the target; 0 = no cap
    gate_risk: float = 0.8              # second line of defence: tests with risk >= this run even when the change is flagged
                                        # "no functional change"; above 1 = never
    overhead_s: float = 0.5             # added to a test's duration in the efficiency score only (start, setup, results)
    explore_share: float = 0.0          # optional exploration: extra time, as a share of the budget, for random tests the campaign did not choose; 0 = off
    explore_seed: int = 1               # exploration: with the commit, fixes which tests are drawn
    explore_max_weight: float = 20.0    # exploration: training weight of an explored run is 1 / pick probability, at most this


@dataclass
class LlmSettings:
    """The optional [llm] section: switch for the language model, and where its server is."""
    enabled: bool = True        # false: no model server, no tags, the inputs and the model use no tag column
    url: str = "http://127.0.0.1:8080"
    model: str = ""             # for a server with several models (Ollama); llama-server needs none
    timeout_s: float = 600.0


@dataclass
class RelevanceSettings:
    """The optional [relevance] section."""
    formula: str = "cooccurrence" # tag overlap of a change and a test: cosine | coverage | cooccurrence


@dataclass
class SnapshotSettings:
    """The optional [snapshots] section: what each step of the latest runs produced."""
    keep: int = 100             # runs kept; 0 = no snapshots
    path: str = "intermediates"


@dataclass
class Config:
    project: Project
    modules: Modules
    store: StoreSettings
    history: HistorySettings
    risk: RiskSettings
    campaign: CampaignConfig
    llm: LlmSettings = field(default_factory=LlmSettings)
    snapshots: SnapshotSettings = field(default_factory=SnapshotSettings)
    relevance: RelevanceSettings = field(default_factory=RelevanceSettings)
    workspace: Path = field(default=Path("."))

    def resolve(self, text: str) -> Path:
        """Relative paths are relative to the folder of workspace.toml."""
        return (self.workspace / text).resolve()

    @property
    def repo_path(self) -> Path:
        return self.resolve(self.project.repo)

    @property
    def llm_on(self) -> bool:
        """[llm] enabled: the language model, its tags and the inputs that need them are used."""
        return self.llm.enabled

    def active_history(self) -> HistoryVariant:
        return next(v for v in self.history.variant if v.name == self.history.active)


def load_config(workspace: Path | str) -> Config:
    workspace = Path(workspace).resolve()
    path = workspace / "workspace.toml"
    sections = {f.name: f.type for f in fields(Config) if f.name != "workspace"}
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        optional = {"llm", "snapshots", "relevance"}
        required = set(sections) - optional
        if not required <= set(raw) <= set(sections):
            raise ValueError(f"expected the sections {sorted(required)} and optionally {sorted(optional)}, got {sorted(raw)}")
        config = Config(**{name: from_dict(sections[name], data) for name, data in raw.items()},
                        workspace=workspace)
        _check(config)
    except (OSError, ValueError) as error:
        raise ConfigError(f"{path}: {error}") from error
    return config


def _check(config: Config) -> None:
    names = [v.name for v in config.history.variant]
    if config.history.active not in names:
        raise ValueError(f"[history] active = {config.history.active!r} is not one of {names}")
    if not set(config.project.register_block_forms) <= {"cast", "address"}:
        raise ValueError("[project] register_block_forms may hold cast and address")
    if not 0 <= config.risk.simulated_share < 1 or not config.risk.simulated_weight > 0:
        raise ValueError("[risk] needs 0 <= simulated_share < 1 and simulated_weight above 0")
    if not isinstance(config.llm.enabled, bool):
        raise ValueError("[llm] enabled must be true or false")
    if config.relevance.formula not in ("cosine", "coverage", "cooccurrence"):
        raise ValueError("[relevance] formula must be cosine, coverage or cooccurrence")
    if config.snapshots.keep < 0:
        raise ValueError("[snapshots] keep must be 0 or more")
    c = config.campaign
    if not 0 <= c.theta_lo <= c.theta_hi <= 1:
        raise ValueError("[campaign] needs 0 <= theta_lo <= theta_hi <= 1")
    if c.duration_stat not in ("median", "mean"):
        raise ValueError("[campaign] duration_stat must be median or mean")
    if not 0 < c.target_share <= 1 or c.window < 1 or c.cap_share < 0:
        raise ValueError("[campaign] needs 0 < target_share <= 1, window >= 1 and cap_share >= 0")
    if not c.gate_risk > 0:
        raise ValueError("[campaign] gate_risk must be above 0 (above 1 = off)")
    if not 0 <= c.explore_share <= 1 or not c.explore_max_weight >= 1 or type(c.explore_seed) is not int:
        raise ValueError("[campaign] needs 0 <= explore_share <= 1, explore_max_weight >= 1 and a whole explore_seed")
    if not c.overhead_s >= 0:
        raise ValueError("[campaign] overhead_s must be 0 or more")
    if c.score not in ("linear", "duration_power", "risk_power", "hazard"):
        raise ValueError("[campaign] score must be linear, duration_power, risk_power or hazard")
    if not 0 <= c.exponent <= 8 or c.stretch < 0 or not 0 <= c.stretch_risk <= 1:
        raise ValueError("[campaign] needs 0 <= exponent <= 8, stretch >= 0 and 0 <= stretch_risk <= 1")
