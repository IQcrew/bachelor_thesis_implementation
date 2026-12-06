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

The settings compared are in evaluate_settings.py (`COMPARISONS`); the folds in evaluate_folds.py. They are measured on the held-out commits, so a
default chosen from them is tuned on the data it is reported on.
"""
import dataclasses
import random
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ..ports.history import HistorySource
from ..types import (Campaign, CampaignItem, CampaignSettings, ChangeResult, FeatureTable, MethodResult, Round,
                     SimulatedChange, TrainingSet)
from .decide import decide_campaign, gated_risks
from .evaluate_folds import Data, Fold
from .evaluate_settings import (AVERAGE, BASELINES, COMPARISONS, EXPLORATION, PROPOSED, SIMULATED, TODAY, TOGETHER,
                                Setting)
from .experiment import Experiment
from .fractions import FRACTIONS, by_count, by_time
from .inputs import training_rounds
from .risks import ScoringModel, predict_risks
from .samples import Sample, inputs, older
from .simulated import merge


def _quiet(text: str) -> None:
    pass


@dataclass
class EvaluateOptions:
    """test_share: the held-out share of the commits. blocks: the held-out part in so many
    blocks. budget, budgets: percent of the median time of all tests of a training commit."""
    test_share: float = 0.2
    budgets: tuple = (5, 10, 20, 50)
    budget: float = 20
    blocks: int = 1
    progress: Callable[[str], None] = _quiet


def evaluate(exp: Experiment, history: HistorySource, simulated: list[SimulatedChange], out: Path,
             options: EvaluateOptions = EvaluateOptions()) -> str:
    """Returns a line saying what was evaluated."""
    data = Data(exp, history, simulated, options.test_share, options.blocks, options.progress)
    shared = Shared()
    parts = [Evaluation(exp, data, fold, shared, options.budget, options.progress).run(options.budgets)
             for fold in data.folds]
    pooled = parts[0]
    for part in parts[1:]:
        for result, more in zip(pooled, part):
            result.changes += more.changes
    labels = {asked(*sim): data.sim_label(*sim) for sim in SIMULATED}
    for result in pooled:
        if result.table == "simulated":
            name, label = result.method.split(", ", 1)
            result.method = f"{name}, {labels[label]}"
    exp.report.write(pooled, out)
    return data.summary(options.budget)


def asked(share: float, weight: float) -> str:
    return f"{share:.0%} asked, weight {weight:g}"


class Shared:
    """What the blocks of one evaluation share: input tables and the exploration loops."""

    def __init__(self):
        self.train_tables, self.test_tables = {}, {}
        self.recorded: dict[tuple, tuple] = {}      # (share, seed) -> (runs recorded, dice)
        self.windows: dict[tuple, list] = {}        # (setting, share) -> earlier changes, for the average mode


class Evaluation:
    """Every method and setting on the held-out commits of one block."""

    def __init__(self, exp: Experiment, data: Data, fold: Fold, shared: Shared, budget: float, progress):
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
            label = asked(share, weight)       # evaluate() adds how many were used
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
            theta_lo=tools.settings.theta_lo if setting.theta_lo is None else setting.theta_lo,
            theta_hi=tools.settings.theta_hi if setting.theta_hi is None else setting.theta_hi,
            target_share=share / 100 if setting.average else tools.settings.target_share,
            window=tools.settings.window,
            cap_share=tools.settings.cap_share if setting.cap is None else setting.cap,
            gate_risk=tools.settings.gate_risk if setting.gate_risk is None else setting.gate_risk)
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
            within = (lambda: self._reach_first(sample, risks, durations, budget, settings)
                      ) if setting.reach == "within" else None
            campaign = decide_campaign(builder, risks, durations, settings, no_change=sample.no_change,
                                       budget_s=None if setting.average else budget, earlier=window,
                                       within=within)
            if setting.average:
                window.append((gated_risks(risks, settings) if sample.no_change else risks, durations))
            # every test in the order the tool would run them, for APFDc
            order = builder.build(risks, durations, float("inf"), CampaignSettings(theta_lo=0.0, theta_hi=1.0))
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
        load = None if trained is None else (
            lambda: ScoringModel(trained[0], trained[1], self._transform(setting)))
        default = None if setting.fixed_only else tools.default_model         # as select does
        risks, _ = predict_risks(tools, table, ids, past, sample.scores, gate, load, default)
        return risks, durations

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

        final = dataclasses.replace(PROPOSED)
        fixed = Setting(fixed_only=True)
        rankings["final output"] = ranked(final)
        rankings["final output, reached tests first"] = ranked(final, reach_first=True)
        rankings["model without simulated"] = ranked(TODAY)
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
