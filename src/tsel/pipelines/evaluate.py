"""`tsel evaluate`: train on the older commits of main, measure on the newest ones, and compare
settings and baselines on the same changes.

- The commits of main with recorded runs are split in time: the last `test_share` is held out.
  Nothing before it is counted, so a warm-up is never in a metric.
- The held-out part is one block, or `blocks` consecutive ones (rolling evaluation, for histories
  whose failures a single split misses). Each block's model is trained once, on the inputs each
  earlier commit had at its time; the results of all blocks are pooled.
- The history inputs of a held-out change use the real runs of all earlier commits.
- Simulated changes are training rows only. Their runs are never history, and only those made
  from a training commit are used.
- Nothing of the workspace changes except its cache and the report.

The settings compared are in `COMPARISONS`. They are measured on the held-out commits, so a
default chosen from them is tuned on the data it is reported on.
"""
import dataclasses
import random
from collections.abc import Callable
from pathlib import Path
from statistics import median

from ..ports.history import HistorySource
from ..types import (Campaign, CampaignItem, CampaignSettings, ChangeResult, CommitRecord, FeatureTable,
                     MethodResult, Round, SimulatedChange, TrainingSet)
from .common import (average_campaign, default_risks, gate_campaign, gated_risks, parent_of,
                     training_rounds)
from .experiment import Experiment
from .fractions import FRACTIONS, by_count, by_time
from .samples import Sample, collect, inputs, older
from .simulated import merge, pick_simulated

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
_TODAY = Setting(min_failures=0, theta_lo=0.01)
_SIM = dataclasses.replace(_TODAY, sim_share=0.25)
_PROPOSED = dataclasses.replace(_SIM, min_failures=10, theta_lo=0.001)
TOGETHER = (
    ("today", _TODAY),
    ("min_failures 10 and theta_lo 0.001, no simulated", dataclasses.replace(_PROPOSED, sim_share=0.0)),
    ("simulated 25 %", _SIM),
    ("simulated, min_failures 10", dataclasses.replace(_SIM, min_failures=10)),
    ("simulated, theta_lo 0.001", dataclasses.replace(_SIM, theta_lo=0.001)),
    ("proposed: simulated, min_failures 10, theta_lo 0.001", _PROPOSED),
    ("today + static reach", dataclasses.replace(_TODAY, reach="union")),
    ("simulated 25 % + static reach", dataclasses.replace(_SIM, reach="union")),
    ("proposed + static reach", dataclasses.replace(_PROPOSED, reach="union")),
    ("today + static reach, within the budget", dataclasses.replace(_TODAY, reach="within")),
    ("proposed + static reach, within the budget", dataclasses.replace(_PROPOSED, reach="within")),
)
SIMULATED = ((0.0, SIM_WEIGHT), (0.1, SIM_WEIGHT), (0.25, SIM_WEIGHT), (0.5, SIM_WEIGHT),
             (0.25, 1.0), (0.5, 1.0))
EXPLORATION = (0.0, 0.05, 0.1, 0.2)


def split_commits(commits: list, test_share: float) -> tuple[list, list]:
    if not 0 < test_share < 1:
        raise ValueError(f"the held-out share must be between 0 and 1, not {test_share}")
    at = len(commits) - max(1, round(len(commits) * test_share))
    if at < 1:
        raise ValueError(f"{len(commits)} commits with runs are too few to split")
    return commits[:at], commits[at:]


def split_blocks(commits: list, test_share: float, blocks: int) -> list[tuple[list, list]]:
    """The held-out commits cut into `blocks` consecutive parts: (all commits before, the part)."""
    training, held_out = split_commits(commits, test_share)
    if not 1 <= blocks <= len(held_out):
        raise ValueError(f"the blocks must be between 1 and the {len(held_out)} held-out commits, not {blocks}")
    ends = [len(training) + len(held_out) * i // blocks for i in range(blocks + 1)]
    return [(commits[:a], commits[a:b]) for a, b in zip(ends, ends[1:])]


def new_failures(commits: list[dict]) -> list[set]:
    """commits: per commit test -> failed. The failing tests that did not fail at their last run."""
    last, found = {}, []
    for outcomes in commits:
        found.append({test for test, failed in outcomes.items() if failed and not last.get(test)})
        last.update(outcomes)
    return found


def evaluate(exp: Experiment, history: HistorySource, simulated: list[SimulatedChange],
             out: Path, test_share: float = 0.2, budgets: tuple = (5, 10, 20, 50),
             budget: float = 20, blocks: int = 1,
             progress: Callable[[str], None] = lambda text: None) -> str:
    """budgets, budget: percent of the median time of all tests of a training commit. Returns a line
    saying what was evaluated."""
    data = _Data(exp, history, simulated, test_share, blocks, progress)
    shared = _Shared()
    parts = [_Evaluation(exp, data, fold, shared, budget, progress).run(budgets) for fold in data.folds]
    pooled = parts[0]
    for part in parts[1:]:
        for result, more in zip(pooled, part):
            result.changes += more.changes
    labels = {_asked(*sim): data.sim_label(*sim) for sim in SIMULATED}
    for result in pooled:
        if result.table == "simulated":
            name, asked = result.method.split(", ", 1)
            result.method = f"{name}, {labels[asked]}"
    exp.report.write(pooled, out)
    return data.summary(budget)


def _asked(share: float, weight: float) -> str:
    return f"{share:.0%} asked, weight {weight:g}"


@dataclasses.dataclass
class _Fold:
    train: list[Sample]
    test: list[Sample]
    picked: dict[float, list[SimulatedChange]]      # simulated share -> those used for training
    full_time: float                        # median time of all tests of a training commit


class _Shared:
    """What the blocks of one evaluation share: input tables and the exploration loops."""

    def __init__(self):
        self.train_tables, self.test_tables = {}, {}
        self.recorded: dict[tuple, tuple] = {}      # (share, seed) -> (runs recorded, dice)
        self.windows: dict[tuple, list] = {}        # (setting, share) -> earlier changes, for the average mode


class _Data:
    """The samples: training, held-out and simulated changes, and the folds made of them."""

    def __init__(self, exp, history, simulated, test_share, blocks, progress):
        tools = exp.tools
        records = {r.commit: r for r in history.commits() if r.runs}
        main = tools.vcs.main_commits(tools.main_branch)
        position = {c.sha: i for i, c in enumerate(main)}
        shas = [c.sha for c in main]
        commits = [c for c in main if c.sha in records]
        splits = split_blocks(commits, test_share, blocks)
        # Real runs in time order: the history every held-out change sees.
        self.runs = sorted((dataclasses.replace(run, date=c.date) for c in commits
                            for run in records[c.sha].runs), key=lambda r: r.date)
        picks = [{share: pick_simulated(simulated, {c.sha for c in training}, len(training), share)
                  for share, _ in SIMULATED} for training, _ in splits]
        wanted = {c.sha: c for picked in picks for chosen in picked.values() for c in chosen}
        samples = {}
        for number, commit in enumerate(commits):
            progress(f"inputs of commit {number + 1}/{len(commits)}")
            outcomes = [dataclasses.replace(r, date=commit.date) for r in records[commit.sha].runs]
            samples[commit.sha] = collect(exp, parent_of(commit), commit.sha, outcomes,
                                          shas[:position[commit.sha]])
        self.sim: dict[str, Sample] = {}
        for number, (sha, change) in enumerate(wanted.items()):
            progress(f"inputs of simulated change {number + 1}/{len(wanted)}")
            at = position[change.source_commit]
            date = main[at].date
            outcomes = [dataclasses.replace(r, date=date) for r in change.runs]
            self.sim[sha] = collect(exp, change.parent, sha, outcomes, shas[:at], date=date)
        self.folds = []
        for (training, block), picked in zip(splits, picks):
            train = [samples[c.sha] for c in training]
            self.folds.append(_Fold(train, [samples[c.sha] for c in block], picked, median(
                sum(r.duration_s or 0.0 for r in s.outcomes) for s in train)))
        failed = []
        for commit in commits:
            outcomes = {}
            for run in records[commit.sha].runs:
                outcomes[run.test] = outcomes.get(run.test, False) or run.outcome == "failed"
            failed.append(outcomes)
        self.new = dict(zip((c.sha for c in commits), new_failures(failed)))

    def sim_label(self, share: float, weight: float) -> str:
        counts = [len(f.picked[share]) for f in self.folds]
        used = sum(counts) / (sum(counts) + sum(len(f.train) for f in self.folds))
        many = f"{counts[0]}" if len(counts) == 1 else f"{min(counts)} to {max(counts)} per block"
        return f"{share:.0%} asked, {used:.0%} used ({many}), weight {weight:g}"

    def summary(self, budget) -> str:
        test = [s for f in self.folds for s in f.test]

        def failures(samples):
            return sum(r.outcome == "failed" for s in samples for r in s.outcomes)

        if len(self.folds) == 1:
            split = f"{len(self.folds[0].train)} training and {len(test)} held-out commits"
        else:
            split = (f"{len(self.folds)} blocks over the last {len(test)} commits (first one trained on "
                     f"{len(self.folds[0].train)}), failures per block "
                     + " ".join(str(failures(f.test)) for f in self.folds))
        return (f"{split}, {failures(test)} failures held out "
                f"({sum(len(self.new[s.commit]) for s in test)} new), "
                f"{sum(any(r.outcome == 'failed' for r in s.outcomes) for s in test)} failing commits, "
                f"{len(self.sim)} simulated changes; budget {budget:g} % = "
                + " to ".join(dict.fromkeys(
                    f"{t * budget / 100:.3g}" for t in sorted(
                        (min(f.full_time for f in self.folds), max(f.full_time for f in self.folds))))) + " s")


class _Evaluation:
    """Every method and setting on the held-out commits of one block."""

    def __init__(self, exp: Experiment, data: _Data, fold: _Fold, shared: _Shared, budget: float, progress):
        self.exp, self.data, self.fold, self.shared = exp, data, fold, shared
        self.budget, self.progress = budget, progress
        self._models = {}

    def run(self, budgets) -> list[MethodResult]:
        results = []

        def add(table, method, changes, repeats=1):
            self.progress(f"{table}: {method}")
            results.append(MethodResult(table, method, changes, repeats))

        model, logreg, fixed = Setting(), Setting("logreg"), Setting(fixed_only=True)
        add("methods", "run all", self.baseline("run_all", 1, self.budget))
        add("methods", "model (xgboost)", self.tool(model, self.budget))
        add("methods", "model (logreg)", self.tool(logreg, self.budget))
        add("methods", "fixed score only", self.tool(fixed, self.budget))
        add("methods", "static analysis, all reached", self.static())
        for label, name, seeds in BASELINES:
            add("methods", label, self.baseline(name, seeds, self.budget), seeds)
        for share in budgets:
            add("budget", f"{share:g} %: model", self.tool(model, share))
            add("budget", f"{share:g} %: fixed score only", self.tool(fixed, share))
            for label, name, seeds in BASELINES[:2]:
                add("budget", f"{share:g} %: {label}", self.baseline(name, seeds, share), seeds)
        for share in budgets:
            for label, setting in AVERAGE:
                add("average", f"{share:g} %: {label}", self.tool(setting, share))
        for table, settings in COMPARISONS.items():
            for label, setting in settings:
                add(table, label, self.tool(setting, self.budget))
        for label, setting in TOGETHER:
            add("together", label, self.tool(setting, self.budget))
        add("together", "static analysis alone", self.static())
        for share, weight in SIMULATED:
            label = _asked(share, weight)       # evaluate() adds how many were used
            for setting in (model, logreg):
                add("simulated", f"{setting.risk}, {label}",
                    self.tool(dataclasses.replace(setting, sim_share=share, sim_weight=weight), self.budget))
        for row in self.fractions():
            add(*row)
        add("exploration", "all tests recorded", self.tool(model, self.budget))
        for share in EXPLORATION:
            seeds = 3 if share else 1
            changes = [c for seed in range(seeds) for c in self.tool(model, self.budget, share, seed)]
            add("exploration", f"only chosen runs + {share:.0%} random", changes, seeds)
        return results

    # Training

    def _min_runs(self, setting: Setting) -> int:
        return self.exp.min_runs if setting.min_runs is None else setting.min_runs

    def _history(self, setting: Setting):
        return self.exp.history(setting.little, self._min_runs(setting))

    def _table(self, cache: dict, setting: Setting, sample: Sample) -> FeatureTable:
        """The inputs of a sample under the history variant; kept, as many settings share them."""
        key = (setting.little, self._min_runs(setting), sample.commit)
        if key not in cache:
            cache[key] = inputs(self.exp, sample, self._history(setting),
                                older(self.data.runs, sample.context.head.date))
        return cache[key]

    def _training_set(self, setting: Setting, samples: list[Sample]) -> TrainingSet:
        rounds = [Round(s.commit, s.context.head.date,
                        features=self._table(self.shared.train_tables, setting, s))
                  for s in samples if s.tests]
        return self.exp.tools.training_set.build(
            training_rounds(self._transform(setting), rounds), [run for s in samples for run in s.outcomes])

    def _transform(self, setting: Setting):
        if setting.transform is None:
            return self.exp.tools.input_transform
        return self.exp.tools.transform_by_name(setting.transform)

    def model(self, setting: Setting):
        """(model module, bytes), or None without training rows."""
        key = (setting.risk, setting.little, self._min_runs(setting), setting.class_weight, setting.without,
               setting.sim_share, setting.sim_weight if setting.sim_share else 0, self._transform(setting).name)
        if key not in self._models:
            data = self._training_set(setting, self.fold.train)
            sims = [self.data.sim[c.sha] for c in self.fold.picked.get(setting.sim_share, [])]
            if sims:
                data = merge(data, self._training_set(setting, sims), setting.sim_weight)
            if not data.labels:
                self._models[key] = None
            else:
                columns = [c for c in data.rows.columns if not c.startswith(setting.without)] \
                    if setting.without else None
                module = self.exp.risk(setting.risk, columns, setting.class_weight)
                self._models[key] = (module, module.train(data.rows, data.labels, data.weights))
        return self._models[key]

    # Held-out changes

    def tool(self, setting: Setting, share: float, explore: float | None = None, seed: int = 0) -> list:
        """The tool on every held-out change. explore: None = every test of every commit is recorded;
        otherwise only what ran because the tool chose it, plus this random share of all tests, and
        only the latter counts for the history."""
        exp, tools = self.exp, self.exp.tools
        trained = None if setting.fixed_only else self.model(setting)
        min_failures = exp.min_failures if setting.min_failures is None else setting.min_failures
        gate = exp.gate(setting.little, self._min_runs(setting), min_failures)
        settings = CampaignSettings(
            tools.settings.theta_lo if setting.theta_lo is None else setting.theta_lo,
            tools.settings.theta_hi if setting.theta_hi is None else setting.theta_hi,
            share / 100 if setting.average else tools.settings.target_share, tools.settings.window,
            tools.settings.cap_share if setting.cap is None else setting.cap,
            tools.settings.gate_risk if setting.gate_risk is None else setting.gate_risk)
        window = self.shared.windows.setdefault((setting, share), [])     # earlier changes, over the blocks
        builder = tools.campaign.with_settings(**dict(setting.campaign)) if setting.campaign else tools.campaign
        budget = self.fold.full_time * share / 100
        if explore is None:
            recorded, dice = self.data.runs, None
        else:       # the loop goes on from block to block
            if (explore, seed) not in self.shared.recorded:
                first = self.fold.test[0].context.head.date
                self.shared.recorded[explore, seed] = (list(older(self.data.runs, first)), random.Random(seed))
            recorded, dice = self.shared.recorded[explore, seed]
        changes = []
        for sample in self.fold.test:
            past = older(recorded, sample.context.head.date)
            ids = [x.id for x in sample.tests]
            risks, durations = self._risks(setting, sample, past, trained, gate, explore is None)
            if sample.no_change:
                campaign = gate_campaign(builder, risks, durations, settings)
            elif setting.reach == "within":
                campaign = self._reach_first(sample, risks, durations, budget, settings)
            elif setting.average:
                campaign = average_campaign(builder, window, risks, durations, settings)
            else:
                campaign = builder.build(risks, durations, budget, settings)
            if setting.average:
                window.append((gated_risks(risks, settings) if sample.no_change else risks, durations))
            # every test in the order the tool would run them, for APFDc
            order = builder.build(risks, durations, float("inf"), CampaignSettings(0.0, 1.0))
            if setting.reach == "union":
                campaign, order = _union(campaign, order, set(sample.reached))
            if explore is not None:
                extra = {x for x in ids if dice.random() < explore}
                ran = {i.test for i in campaign.items} | extra
                recorded += [dataclasses.replace(r, selected_by_tool=r.test not in extra)
                             for r in sample.outcomes if r.test in ran]
                recorded.sort(key=lambda r: r.date)
                campaign = Campaign([i for i in order.items if i.test in ran], budget)
            changes.append(self.measure(sample, campaign, order))
        return changes

    def _risks(self, setting, sample, past, trained, gate, recorded_all=True) -> tuple[dict, dict]:
        """(risk, duration) of each test of one change."""
        exp, tools = self.exp, self.exp.tools
        ids = [x.id for x in sample.tests]
        if not ids:
            return {}, {}
        if recorded_all:
            table = self._table(self.shared.test_tables, setting, sample)
        else:
            table = inputs(exp, sample, self._history(setting), past)
        durations = tools.durations.durations(ids, past)
        if tools.default_model and not setting.fixed_only and (trained is None or not gate.enough_failures(past)):
            return default_risks(tools, table), durations                       # as select does
        with_history, without = gate.split(ids, past)
        if trained is None:
            with_history, without = [], ids
        predicted = {}
        if with_history:
            table = self._transform(setting).transform(table)
            rows = dict(zip(table.tests, table.values))
            predicted = trained[0].predict(trained[1], FeatureTable(
                table.columns, with_history, [rows[x] for x in with_history]))
        return tools.risk_merger.merge(predicted, {x: sample.scores[x] for x in without}), durations

    def fractions(self) -> list[tuple[str, str, list, int]]:
        """(table, "share: method", results, seeds): every method's order of the tests of each
        change, cut at each share of their number and of their time."""
        rankings = {}           # method -> per seed -> per sample (by risk, by risk per second, durations)

        def ranked(setting, reach_first=False, only_reached=False):
            trained = None if setting.fixed_only else self.model(setting)
            gate = self.exp.gate(setting.little, self._min_runs(setting),
                                 self.exp.min_failures if setting.min_failures is None else setting.min_failures)
            found = []
            for sample in self.fold.test:
                past = older(self.data.runs, sample.context.head.date)
                risks, durations = self._risks(setting, sample, past, trained, gate)
                reached = set(sample.reached)
                ids = [x for x in risks if not only_reached or x in reached]

                def order(key):
                    if reach_first:
                        return sorted(ids, key=lambda x: (x not in reached,
                                                          -sample.scores[x] if x in reached else 0, key(x), x))
                    return sorted(ids, key=lambda x: (key(x), x))

                found.append((order(lambda x: (-risks[x], durations[x])),
                              order(lambda x: (-risks[x] / durations[x], durations[x])), durations))
            return [found]

        def ordered(name, seeds):
            runs = []
            for seed in range(seeds):
                chooser = self.exp.baseline(name, seed)
                found = []
                for sample in self.fold.test:
                    past = older(self.data.runs, sample.context.head.date)
                    ids = [x.id for x in sample.tests]
                    durations = self.exp.tools.durations.durations(ids, past) if ids else {}
                    context = dataclasses.replace(sample.context, runs=past)
                    order = [i.test for i in chooser.choose(context, sample.tests, durations, float("inf")).items]
                    found.append((order, order, durations))
                runs.append(found)
            return runs

        final = dataclasses.replace(_PROPOSED)
        fixed = Setting(fixed_only=True)
        rankings["final output"] = ranked(final)
        rankings["final output, reached tests first"] = ranked(final, reach_first=True)
        rankings["model without simulated"] = ranked(_TODAY)
        rankings["fixed score only"] = ranked(fixed)
        rankings["static analysis"] = ranked(fixed, only_reached=True)
        for label, name, seeds in BASELINES:
            rankings[label] = ordered(name, seeds)

        results = []
        for table, timed in (("fractions by count", False), ("fractions by time", True)):
            for percent in FRACTIONS:
                for method, runs in rankings.items():
                    changes = []
                    for found in runs:
                        for sample, (by_risk, per_second, durations) in zip(self.fold.test, found):
                            if timed:
                                taken = by_time(per_second, durations, percent)
                            else:
                                taken = by_count(by_risk, percent, len(durations)) if durations else []
                            campaign = Campaign([CampaignItem(x, 0.0, durations[x], 0.0) for x in taken], 0.0)
                            changes.append(self.measure(sample, campaign, Campaign([], 0.0)))
                    results.append((table, f"{percent} %: {method}", changes, len(runs)))
        return results

    def _reach_first(self, sample, risks, durations, budget, settings) -> Campaign:
        """The tests the graph reaches that fit the budget, highest fixed score first; the model
        chooses from the other tests with the time that is left."""
        reached = sorted((x for x in sample.reached if x in risks),
                         key=lambda x: (-sample.scores[x], durations[x], x))
        first, left = [], budget
        for test in reached:
            if durations[test] <= left:
                first.append(CampaignItem(test, risks[test], durations[test], 0.0))
                left -= durations[test]
        taken = {item.test for item in first}
        rest = self.exp.tools.campaign.build({x: r for x, r in risks.items() if x not in taken},
                                             durations, max(left, 0.0), settings)
        return Campaign(first + rest.items, budget)

    def baseline(self, name: str, seeds: int, share: float) -> list:
        budget = self.fold.full_time * share / 100
        changes = []
        for seed in range(seeds):
            chooser = self.exp.baseline(name, seed)
            for sample in self.fold.test:
                past = older(self.data.runs, sample.context.head.date)
                durations = self.exp.tools.durations.durations([x.id for x in sample.tests], past) \
                    if sample.tests else {}
                context = dataclasses.replace(sample.context, runs=past)
                campaign = chooser.choose(context, sample.tests, durations, budget)
                order = chooser.choose(context, sample.tests, durations, float("inf"))
                changes.append(self.measure(sample, campaign, order))
        return changes

    def static(self) -> list:
        """The static analysis baseline; for APFDc the tests it leaves out come after its own."""
        changes = []
        for sample in self.fold.test:
            ids = [x.id for x in sample.tests]
            durations = self.exp.tools.durations.durations(
                ids, older(self.data.runs, sample.context.head.date)) if ids else {}
            reached = set(sample.reached)
            items = [CampaignItem(x, 0.0, durations[x], 0.0) for x in sorted(ids, key=lambda x: x not in reached)]
            changes.append(self.measure(sample, Campaign(items[:len(reached)], float("inf")),
                                        Campaign(items, float("inf"))))
        return changes

    def measure(self, sample: Sample, campaign: Campaign, order: Campaign) -> ChangeResult:
        judge = self.exp.evaluator.evaluate
        new = self.data.new[sample.commit]
        only_new = [r for r in sample.outcomes if r.outcome != "failed" or r.test in new]
        only_repeat = [r for r in sample.outcomes if r.outcome != "failed" or r.test not in new]
        return ChangeResult(sample.commit, judge(campaign, sample.outcomes), judge(campaign, only_new),
                            judge(campaign, only_repeat),
                            float(sum(r.duration_s or 0.0 for r in sample.outcomes)),
                            judge(order, sample.outcomes).apfdc, len({r.test for r in sample.outcomes}))


def _union(campaign: Campaign, order: Campaign, reached: set) -> tuple[Campaign, Campaign]:
    """The campaign with the reached tests added, whatever the budget; they run first."""
    chosen = reached | {item.test for item in campaign.items}
    items = sorted(order.items, key=lambda i: (i.test not in reached, i.test not in chosen))
    return Campaign([i for i in items if i.test in chosen], campaign.budget_s), \
        Campaign(items, order.budget_s)
