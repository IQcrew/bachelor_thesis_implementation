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


@dataclass
class CampaignConfig:
    theta_lo: float
    theta_hi: float
    duration_stat: str
    default_duration_s: float


@dataclass
class Config:
    project: Project
    modules: Modules
    store: StoreSettings
    history: HistorySettings
    risk: RiskSettings
    campaign: CampaignConfig
    workspace: Path = field(default=Path("."))

    def resolve(self, text: str) -> Path:
        """Relative paths are relative to the folder of workspace.toml."""
        return (self.workspace / text).resolve()

    @property
    def repo_path(self) -> Path:
        return self.resolve(self.project.repo)

    def active_history(self) -> HistoryVariant:
        return next(v for v in self.history.variant if v.name == self.history.active)


def load_config(workspace: Path | str) -> Config:
    workspace = Path(workspace).resolve()
    path = workspace / "workspace.toml"
    sections = {f.name: f.type for f in fields(Config) if f.name != "workspace"}
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        if set(raw) != set(sections):
            raise ValueError(f"expected the sections {sorted(sections)}, got {sorted(raw)}")
        config = Config(**{name: from_dict(cls, raw[name]) for name, cls in sections.items()},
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
    c = config.campaign
    if not 0 <= c.theta_lo <= c.theta_hi <= 1:
        raise ValueError("[campaign] needs 0 <= theta_lo <= theta_hi <= 1")
    if c.duration_stat not in ("median", "mean"):
        raise ValueError("[campaign] duration_stat must be median or mean")
