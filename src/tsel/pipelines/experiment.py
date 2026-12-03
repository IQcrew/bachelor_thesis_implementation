"""What an evaluation needs besides the Tools: ways to make the modules in their variants."""
from collections.abc import Callable
from dataclasses import dataclass

from ..ports.evaluation import Baseline, Evaluator, Report
from ..ports.features import FeatureProvider
from ..ports.risk import HistoryGate, RiskModel
from .tools import Tools


@dataclass
class Experiment:
    tools: Tools
    history: Callable[[str, int], FeatureProvider]              # little-history variant, min_runs
    gate: Callable[[str, int, int], HistoryGate]                # variant, min_runs, min_failures
    risk: Callable[[str, list | None, str], RiskModel]          # name, columns, class weight
    baseline: Callable[[str, int], Baseline]                    # name, seed
    evaluator: Evaluator
    report: Report
    min_runs: int                                               # the settings of the workspace
    min_failures: int
