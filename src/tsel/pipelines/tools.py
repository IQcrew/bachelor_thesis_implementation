"""What a pipeline works with: the modules, behind their interfaces, and a few settings.
tsel.assembly builds it from workspace.toml; tests build it from fakes."""
from collections.abc import Callable
from dataclasses import dataclass

from ..ports.campaign import CampaignBuilder, ChangeGate
from ..ports.catalog import CatalogUpdater
from ..ports.code import ChangeLocator, CodeIndexer, SourceParser
from ..ports.files import FileLister
from ..ports.features import DurationProvider, FeatureProvider, InputBuilder, InputTransform
from ..ports.llm import Tagger
from ..ports.risk import ColdStartScorer, HistoryGate, RiskMerger, RiskModel, TrainingSetBuilder
from ..ports.snapshot import RunSnapshots
from ..ports.store import Store
from ..ports.vcs import VersionControl
from ..types import CampaignSettings, ModelMeta, SimulatedChange


@dataclass
class Simulated:
    """Simulated failing changes to train with, see pipelines/simulated.py."""
    changes: list[SimulatedChange]
    share: float                                # of real + simulated commits
    weight: float                               # of a simulated row; a real one weighs 1


@dataclass
class DefaultModel:
    """Scores the tests until the workspace's own model takes over."""
    blob: bytes
    meta: ModelMeta


@dataclass
class Tools:
    vcs: VersionControl
    parser: SourceParser
    indexer: CodeIndexer
    locator: ChangeLocator
    tagger: Tagger | None                       # None = language model off
    features: list[FeatureProvider]
    input_builder: InputBuilder
    input_transform: InputTransform             # of the rows the next model learns from
    transform_by_name: Callable[[str], InputTransform]     # the one of a stored model
    durations: DurationProvider
    history_gate: HistoryGate
    risk: RiskModel                             # the one that is trained
    risk_by_name: Callable[[str], RiskModel]    # to read a stored model
    cold_start: ColdStartScorer
    risk_merger: RiskMerger
    change_gate: ChangeGate
    campaign: CampaignBuilder
    training_set: TrainingSetBuilder
    store: Store                                # the six store interfaces (ports/store.py)
    snapshots: RunSnapshots
    updater: Callable[[dict[str, str]], CatalogUpdater]     # takes path -> content
    settings: CampaignSettings
    history_variant: str
    main_branch: str
    base_model: bytes | None = None
    simulated: Simulated | None = None
    files: FileLister | None = None             # None = which files are tests is not known
    default_model: DefaultModel | None = None   # None = off: the fixed score while there is no model
    llm_on: bool = True                         # [llm] enabled

    def module_versions(self) -> dict[str, str]:
        """Interface -> "name@version", as a round records them."""
        used = {"VersionControl": self.vcs, "SourceParser": self.parser, "CodeIndexer": self.indexer,
                "ChangeLocator": self.locator, "Tagger": self.tagger,
                "InputBuilder": self.input_builder, "InputTransform": self.input_transform,
                "DurationProvider": self.durations,
                "HistoryGate": self.history_gate, "RiskModel": self.risk,
                "ColdStartScorer": self.cold_start, "RiskMerger": self.risk_merger,
                "ChangeGate": self.change_gate, "CampaignBuilder": self.campaign}
        versions = {port: f"{m.name}@{m.version}" for port, m in used.items() if m is not None}
        versions["FeatureProvider"] = ",".join(f"{m.name}@{m.version}" for m in self.features)
        return versions
