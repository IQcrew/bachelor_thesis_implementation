"""Ablation of the LLM inputs on the evaluation of 5 December 2026. Changes nothing in tsel: it takes
the prepared samples (inputs computed without the model) and the stored tag answers of that run,
leaves tag-derived columns out per variant, and evaluates with the modules of `tsel evaluate`.
The language model is never asked.

    python tools/ablation_llm.py <eval folder> <rtdrive|cjson>

<eval folder>: common.py, samples_<p>.pickle, answers_<p>.pickle, ws_<p>/ of the 5 December run
(its workspaces need `default_model = ""` under [risk]). Run from the repository root. Writes
<eval folder>/ablation_<p>.pickle; tools/ablation_report.py turns it into tables.

Variants: full; no_llm (no relevance group, no change tags in the no-functional-change gate);
no_relevance (the column `relevance` left out, the rest as full). In both the fixed score loses its
relevance part and is the static part alone.
Models: "default" (as tsel trains it) and "s1".."s5": subsample and colsample_bytree 0.8 with that
seed. Without subsampling XGBoost's seed changes nothing, so these show the training noise.
"""
import dataclasses
import pickle
import sys
import time
from pathlib import Path
from statistics import median

HERE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE))
from common import SPLITS, load  # noqa: E402
from tsel.pipelines import evaluate as ev, evaluate_folds as folds, evaluate_settings as sett  # noqa: E402
from tsel.pipelines.samples import older  # noqa: E402
from tsel.assembly import build_experiment  # noqa: E402
from tsel.config import load_config  # noqa: E402
from tsel.modules.features.relevance import Relevance  # noqa: E402
from tsel.modules.llm.local_llama import LocalLlama  # noqa: E402
from tsel.modules.risk.xgboost_model import XgboostModel  # noqa: E402
from tsel.pipelines.fractions import by_count, by_time  # noqa: E402
from tsel.types import Campaign, CampaignItem, FeatureTable  # noqa: E402


def _blocked(self, prompt):
    raise RuntimeError("a request to the LLM server was blocked")


LocalLlama.complete = _blocked

VARIANTS = ("full", "no_llm", "no_relevance")
MODELS = ("default", "s1", "s2", "s3", "s4", "s5")
SHARES = (1, 5, 10, 20)
COLD = (0.1, 0.2)           # training = this first share of the commits
COLD_BLOCK = 0.2            # measured: the next this share of all commits
BASELINES = (("failure rate", "failure_rate", 1), ("most recent failure", "recent_failure", 1),
             ("shortest first", "shortest_first", 1), ("random", "random", 10))

project = sys.argv[2]
config = load_config(HERE / f"ws_{project}")
assert not config.risk.default_model, 'set default_model = "" under [risk]'
exp = build_experiment(config)
records, main, commits, _, splits, _, _ = load(project, exp.tools, config)
kept = pickle.load(open(HERE / f"samples_{project}.pickle", "rb"))["real"]
answers = pickle.load(open(HERE / f"answers_{project}.pickle", "rb"))
tagset = exp.tools.store.tagset()
groups = {t.name: t.group for t in tagset.tags if t.group}
categories = {t.name: t.category for t in tagset.tags if t.category}


def sample_of(sha: str, variant: str):
    s = kept[sha]
    change = answers["tags"].get(sha)
    tests = [dataclasses.replace(x, tags=answers["tests"][x.id].tags, slight=answers["tests"][x.id].slight)
             if x.id in answers["tests"] else x for x in s.tests]
    context = dataclasses.replace(s.context, change_tags=change, tag_groups=groups, tag_categories=categories)
    features, scores, nothing = dict(s.groups), s.scores, s.no_change
    if tests:
        table = Relevance().compute(context, tests)
        if variant != "full":
            names = [] if variant == "no_llm" else [c for c in table.columns if c != "relevance"]
            at = [table.columns.index(c) for c in names]
            table = FeatureTable(names, table.tests, [[row[i] for i in at] for row in table.values])
        features["relevance"] = table
        scores = exp.tools.cold_start.risk(exp.tools.input_builder.join(list(features.values())))
    if variant != "no_llm":
        nothing = nothing and (change is None or change.no_functional_change)
    return dataclasses.replace(s, tests=tests, context=context, groups=features, scores=scores, no_change=nothing)


runs = sorted((dataclasses.replace(r, date=c.date) for c in commits for r in records[c.sha].runs),
              key=lambda r: r.date)
failed = []
for c in commits:
    outcomes = {}
    for r in records[c.sha].runs:
        outcomes[r.test] = outcomes.get(r.test, False) or r.outcome == "failed"
    failed.append(outcomes)
new = dict(zip((c.sha for c in commits), folds.new_failures(failed)))

parts = {"rolling": splits["rolling"], "single": splits["single"]}
assert set(parts) == set(SPLITS)
for share in COLD:
    at, size = round(len(commits) * share), round(len(commits) * COLD_BLOCK)
    parts[f"cold {share:.0%}"] = [(commits[:at], commits[at:at + size])]


def exp_of(model: str):
    if model == "default":
        return exp
    params = {"seed": int(model[1:]), "subsample": 0.8, "colsample_bytree": 0.8}
    return dataclasses.replace(exp, risk=lambda name, columns, weight: XgboostModel(columns, weight, params=params))


def cell(change):
    return (change.commit, change.overall.caught, change.overall.caught + change.overall.missed, change.new.caught)


out = dict(results={}, info={}, columns={})
started = time.time()
samples = {v: {c.sha: sample_of(c.sha, v) for c in commits} for v in VARIANTS}
out["info"]["no_change"] = {v: sum(s.no_change for s in samples[v].values()) for v in VARIANTS}
out["info"]["static_only"] = all(
    samples["no_llm"][c.sha].scores == samples["no_relevance"][c.sha].scores for c in commits)

for split, folds in parts.items():
    out["info"][split] = [dict(train=len(a), test=len(b),
                               train_failures=sum(r.outcome == "failed" for c in a for r in records[c.sha].runs),
                               train_failing=sum(any(r.outcome == "failed" for r in records[c.sha].runs) for c in a))
                          for a, b in folds]
    for variant in VARIANTS:
        data = folds.Data.__new__(folds.Data)
        data.runs, data.new, data.sim, data.folds = runs, new, {}, []
        for train, block in folds:
            training = [samples[variant][c.sha] for c in train]
            data.folds.append(folds.Fold(training, [samples[variant][c.sha] for c in block], {}, median(
                sum(r.duration_s or 0.0 for r in s.outcomes) for s in training)))
        shared = ev.Shared()
        for model in MODELS:
            for fold in data.folds:
                e = ev.Evaluation(exp_of(model), data, fold, shared, 20, lambda text: None)

                def add(method, metric, changes, repeats=1):
                    found = out["results"].setdefault((split, variant, model, method, metric), ([], repeats))
                    found[0].extend(cell(c) for c in changes)

                for share in SHARES:
                    add("model", f"budget {share}", e.tool(sett.Setting(), share))
                    if model == "default":
                        add("fixed", f"budget {share}", e.tool(sett.Setting(fixed_only=True), share))
                        if variant == "full":
                            for label, name, seeds in BASELINES:
                                add(label, f"budget {share}", e.baseline(name, seeds, share), seeds)

                # rankings, as ev.Evaluation.fractions does them
                for method, setting in (("model", sett.TODAY), ("fixed", sett.Setting(fixed_only=True))):
                    if method == "fixed" and model != "default":
                        continue
                    trained = None if setting.fixed_only else e.model(setting)
                    if trained is not None:
                        data_columns = e._training_set(setting, fold.train).rows.columns \
                            if (variant, model) not in out["columns"] else None
                        if data_columns:
                            out["columns"][variant, model] = list(data_columns)
                    gate = e.exp.gate(setting.little, e._min_runs(setting),
                                      e.exp.min_failures if setting.min_failures is None else setting.min_failures)
                    taken = {}
                    for sample in fold.test:
                        past = older(runs, sample.context.head.date)
                        risks, durations = e._risks(setting, sample, past, trained, gate)
                        by_risk = sorted(risks, key=lambda x: (-risks[x], durations[x], x))
                        per_second = sorted(risks, key=lambda x: (-risks[x] / durations[x], durations[x], x))
                        chosen = [(f"time {p}", by_time(per_second, durations, p)) for p in SHARES]
                        chosen.append(("count 10", by_count(by_risk, 10, len(durations)) if durations else []))
                        for metric, tests in chosen:
                            campaign = Campaign([CampaignItem(x, 0.0, durations[x], 0.0) for x in tests], 0.0)
                            taken.setdefault(metric, []).append(e.measure(sample, campaign, Campaign([], 0.0)))
                    for metric, changes in taken.items():
                        add(method, metric, changes)
            print(f"{split} {variant} {model} ({time.time() - started:.0f}s)", flush=True)
        pickle.dump(out, open(HERE / f"ablation_{project}.pickle", "wb"))
print(f"done in {time.time() - started:.0f}s", flush=True)
