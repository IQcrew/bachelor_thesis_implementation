"""What `tsel evaluate` compares: the settings of the tool (`Setting`), and the tables they are
measured in. Data only; the runner is in evaluate.py.

The settings compared are in `COMPARISONS`. They are measured on the held-out commits, so a
default chosen from them is tuned on the data it is reported on.
"""
import dataclasses

SIM_WEIGHT = 0.5                # of a simulated row, a real one weighs 1
LITTLE_RUNS = 20                # min_runs of the little-history variants (README: first value to try)
BASELINES = (("random", "random", 10), ("failure rate", "failure_rate", 1),
             ("most recent failure", "recent_failure", 1), ("shortest first", "shortest_first", 1))


@dataclasses.dataclass(frozen=True)
class Setting:
    """One way to run the tool; None = as the workspace says."""
    risk: str = "xgboost"
    little: str = "bypass"
    min_runs: int | None = None
    min_failures: int | None = None
    class_weight: str = "none"
    without: tuple = ()             # inputs left out of the model, by the start of their name
    sim_share: float = 0.0
    sim_weight: float = SIM_WEIGHT
    theta_lo: float | None = None
    theta_hi: float | None = None
    gate_risk: float | None = None  # risk from which a test runs although the change is flagged "no functional change"
    average: bool = False           # average mode: the share is the target of the average, not a budget per change
    cap: float | None = None        # average mode: most one change takes, in targets (None = as the workspace says)
    campaign: tuple = ()            # ThresholdBudget settings as (name, value) pairs; () = as the workspace says
    fixed_only: bool = False        # no model: the fixed score for every test
    reach: str = ""                 # also run what the graph reaches: union | within (the budget)
    transform: str | None = None    # the InputTransform of the model inputs


HISTORY_COLUMNS = ("failure_rate", "runs_last", "commits_since", "history_runs")
GRAPH_COLUMNS = ("static_path", "distance", "tree_size", "max_outdegree", "paths", "interface_paths")
COMPARISONS = {
    "min_failures": [(f"min_failures = {n}", Setting(min_failures=n)) for n in (0, 5, 10, 20, 50)],
    "theta_lo": [(f"theta_lo = {v:g}", Setting(theta_lo=v)) for v in (0.01, 0.001, 0.0001, 0.0)],
    "little_history": (
        [(f"xgboost, {v}", Setting(little=v, min_runs=LITTLE_RUNS))
         for v in ("bypass", "empty", "median", "mean")]
        + [(f"logreg, {v}", Setting("logreg", v, LITTLE_RUNS)) for v in ("bypass", "median", "mean")]),
    "inputs": [("all inputs", Setting()), ("without history", Setting(without=HISTORY_COLUMNS)),
               ("without static graph", Setting(without=GRAPH_COLUMNS)),
               ("balanced class weight", Setting(class_weight="balanced"))],
}
# How the campaign builder ranks the tests (the model and everything else as the workspace says).
# "linear" is the rule up to now. The thresholds are those of the workspace unless a row says so.
COMPARISONS["campaign_score"] = [
    # overhead_s 0 = the duration alone, as before; the others add it to the duration in the score
    (label, Setting(theta_hi=hi, campaign=(("overhead_s", overhead),) + extra))
    for label, hi, overhead, extra in (
        ("linear (risk / duration)", None, 0.0, ()),
        ("risk / duration^0.75", None, 0.0, (("score", "duration_power"), ("exponent", 0.75))),
        ("risk / duration^0.5", None, 0.0, (("score", "duration_power"), ("exponent", 0.5))),
        ("risk / duration^0.25", None, 0.0, (("score", "duration_power"), ("exponent", 0.25))),
        ("risk only (duration^0)", None, 0.0, (("score", "duration_power"), ("exponent", 0.0))),
        ("risk^2 / duration", None, 0.0, (("score", "risk_power"), ("exponent", 2.0))),
        ("risk^3 / duration", None, 0.0, (("score", "risk_power"), ("exponent", 3.0))),
        ("-ln(1 - risk) / duration", None, 0.0, (("score", "hazard"),)),
        ("-ln(1 - risk) / duration^0.5", None, 0.0, (("score", "hazard"), ("exponent", 0.5))),
        ("linear, always run risk >= 0.5", 0.5, 0.0, ()),
        ("linear, always run risk >= 0.3", 0.3, 0.0, ()),
        ("linear, risk >= 0.3 may stretch the budget by 50 %", None, 0.0, (("stretch", 0.5), ("stretch_risk", 0.3))),
        ("risk / duration^0.5, risk >= 0.3 may stretch by 50 %", None, 0.0,
         (("score", "duration_power"), ("exponent", 0.5), ("stretch", 0.5), ("stretch_risk", 0.3))),
        ("linear, overhead 0.5 s", None, 0.5, ()),
        ("linear, overhead 1 s", None, 1.0, ()),
        ("-ln(1 - risk) / (duration + 0.5 s)", None, 0.5, (("score", "hazard"),)),
        ("risk / (duration + 0.5 s)^0.5", None, 0.5, (("score", "duration_power"), ("exponent", 0.5))),
    )
]
# Fixed budget per change against the average mode, at each budget share (as the target of the average
# in the average mode). overhead_s 0 in all but the last row, as in campaign_score.
AVERAGE = tuple(
    (label, Setting(average=average, cap=cap, campaign=(("overhead_s", overhead),) + extra))
    for label, average, cap, overhead, extra in (
        ("fixed budget per change", False, None, 0.0, ()),
        ("fixed budget + stretch 1.0 from risk 0.3", False, None, 0.0, (("stretch", 1.0), ("stretch_risk", 0.3))),
        ("average mode", True, 0.0, 0.0, ()),
        ("average mode, at most 3 x the target per change", True, 3.0, 0.0, ()),
        ("average mode, overhead 0.5 s", True, 0.0, 0.5, ()),
    ))
# The Google pre-processing off and on, as the template sets the rest (simulated failures,
# min_failures 10, theta_lo 0.001) and with no threshold, where only the model's order counts.
_TRANSFORMS = (("raw", "none"), ("per-commit log z-score", "commit_log_zscore"))
COMPARISONS["preprocessing"] = [
    (f"{risk}, {label}{situation}", Setting(risk, transform=name, **values))
    for situation, values in ((", usual thresholds", dict(sim_share=0.25, min_failures=10, theta_lo=0.001)),
                              (", ranking only", dict(sim_share=0.25, min_failures=0, theta_lo=0.0)))
    for risk in ("xgboost", "logreg")
    for label, name in _TRANSFORMS]
# The proposed settings, alone and together; all values given, whatever the workspace says.
TODAY = Setting(min_failures=0, theta_lo=0.01)
SIM = dataclasses.replace(TODAY, sim_share=0.25)
PROPOSED = dataclasses.replace(SIM, min_failures=10, theta_lo=0.001)
TOGETHER = (
    ("today", TODAY),
    ("min_failures 10 and theta_lo 0.001, no simulated", dataclasses.replace(PROPOSED, sim_share=0.0)),
    ("simulated 25 %", SIM),
    ("simulated, min_failures 10", dataclasses.replace(SIM, min_failures=10)),
    ("simulated, theta_lo 0.001", dataclasses.replace(SIM, theta_lo=0.001)),
    ("proposed: simulated, min_failures 10, theta_lo 0.001", PROPOSED),
    ("today + static reach", dataclasses.replace(TODAY, reach="union")),
    ("simulated 25 % + static reach", dataclasses.replace(SIM, reach="union")),
    ("proposed + static reach", dataclasses.replace(PROPOSED, reach="union")),
    ("today + static reach, within the budget", dataclasses.replace(TODAY, reach="within")),
    ("proposed + static reach, within the budget", dataclasses.replace(PROPOSED, reach="within")),
)
SIMULATED = ((0.0, SIM_WEIGHT), (0.1, SIM_WEIGHT), (0.25, SIM_WEIGHT), (0.5, SIM_WEIGHT),
             (0.25, 1.0), (0.5, 1.0))
EXPLORATION = (0.0, 0.05, 0.1, 0.2)
