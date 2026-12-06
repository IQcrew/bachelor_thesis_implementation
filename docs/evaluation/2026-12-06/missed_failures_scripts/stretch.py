"""Rolling evaluation (as the 5 Dec one-off, stored tags, no LLM) in average mode with/without stretch, and at 20 % fixed.
python stretch.py <eval folder> <cjson|rtdrive> <out.json>"""
import csv, dataclasses, json, pickle, sys
from pathlib import Path
from statistics import median

EVAL = Path(sys.argv[1]).resolve()
project = sys.argv[2]
OUT = Path(sys.argv[3])
sys.path.insert(0, str(EVAL))
sys.path.insert(0, "src")
from common import SP, config_of, generated, load  # noqa: E402
from tsel.assembly import build_experiment  # noqa: E402
from tsel.modules.features.relevance import Relevance  # noqa: E402
from tsel.modules.llm.local_llama import LocalLlama  # noqa: E402
from tsel.pipelines import evaluate as ev  # noqa: E402
from tsel.pipelines import evaluate_folds as ef  # noqa: E402
from tsel.types import ChangeContext  # noqa: E402
ChangeContext.past_tags = {}   # old pickles lack the field the uncommitted work added
ev.split_blocks, ev.new_failures, ev._Data, ev._Fold, ev._Shared, ev._Evaluation = (
    ef.split_blocks, ef.new_failures, ev.Data, ev.Fold, ev.Shared, ev.Evaluation)
from tsel.pipelines.evaluate_settings import Setting  # noqa: E402


def _blocked(self, prompt):
    raise RuntimeError("LLM blocked")


LocalLlama.complete = _blocked

config = config_of(project)
config = dataclasses.replace(config, risk=dataclasses.replace(config.risk, default_model=""))
exp = build_experiment(config)
records, main, commits, simulated, splits, picks, wanted = load(project, exp.tools, config)
kept = pickle.load(open(SP / f"samples_{project}.pickle", "rb"))
answers = pickle.load(open(SP / f"answers_{project}.pickle", "rb"))
tagset = exp.tools.store.tagset()
groups = {t.name: t.group for t in tagset.tags if t.group}
categories = {t.name: t.category for t in tagset.tags if t.category}


def with_tags(s):
    change = answers["tags"].get(s.commit)
    s.tests = [dataclasses.replace(x, tags=answers["tests"][x.id].tags, slight=answers["tests"][x.id].slight)
               if x.id in answers["tests"] else x for x in s.tests]
    s.context = dataclasses.replace(s.context, change_tags=change, tag_groups=groups, tag_categories=categories)
    if s.tests:
        s.groups = {**s.groups, "relevance": Relevance().compute(s.context, s.tests)}
        s.scores = exp.tools.cold_start.risk(exp.tools.input_builder.join(list(s.groups.values())))
    s.no_change = s.no_change and (change is None or change.no_functional_change)
    return s


real = {c.sha: with_tags(kept["real"][c.sha]) for c in commits}
runs = sorted((dataclasses.replace(r, date=c.date) for c in commits for r in records[c.sha].runs), key=lambda r: r.date)
failed = []
for c in commits:
    o = {}
    for r in records[c.sha].runs:
        o[r.test] = o.get(r.test, False) or r.outcome == "failed"
    failed.append(o)
new = dict(zip((c.sha for c in commits), ev.new_failures(failed)))
gen = generated(project)

data = ev._Data.__new__(ev._Data)
data.runs, data.new, data.sim, data.folds = runs, new, {}, []
for (train, block) in splits["rolling"]:
    s = [real[c.sha] for c in train]
    data.folds.append(ev._Fold(s, [real[c.sha] for c in block], {}, median(
        sum(r.duration_s or 0.0 for r in x.outcomes) for x in s)))


class Rec(ev._Evaluation):
    def __init__(self, *a):
        super().__init__(*a)
        self.cur, self.log = None, []

    def _risks(self, setting, sample, past, trained, gate, recorded_all=True):
        risks, durations = super()._risks(setting, sample, past, trained, gate, recorded_all)
        self.cur = (risks, durations)
        return risks, durations

    def measure(self, sample, campaign, order):
        res = super().measure(sample, campaign, order)
        self.log.append((sample, campaign, order, self.cur[0], self.cur[1], res))
        return res


def st(average, stretch, risk=0.3, cap=None):
    c = (("overhead_s", 0.0),) + ((("stretch", stretch), ("stretch_risk", risk)) if stretch else ())
    return Setting(average=average, cap=cap, campaign=c)


RUNS = [
    ("average 5 %, no stretch", st(True, 0), 5),
    ("average 5 %, stretch 0.5 from risk 0.3", st(True, 0.5), 5),
    ("average 5 %, stretch 1.0 from risk 0.3", st(True, 1.0), 5),
    ("fixed 20 %, no stretch", st(False, 0), 20),
    ("fixed 20 %, stretch 0.5 from risk 0.3", st(False, 0.5), 20),
    ("fixed 20 %, stretch 1.0 from risk 0.3", st(False, 1.0), 20),
]
shared = ev._Shared()
summary, miss_rows = {}, []
for label, setting, share in RUNS:
    caught = total = commits_f = commits_c = commits_all = 0
    tshare, tsel, tfull, n = 0.0, 0.0, 0.0, 0
    causes = {}
    for number, fold in enumerate(data.folds):
        e = Rec(exp, data, fold, shared, 20, print)
        e.tool(setting, share)
        budget = fold.full_time * share / 100
        for (sample, campaign, order, risks, durations, res) in e.log:
            if not res.full_time_s:
                continue
            o = res.overall
            caught += o.caught
            total += o.caught + o.missed
            if o.caught + o.missed:
                commits_f += 1
                commits_c += o.caught > 0
                commits_all += o.missed == 0
            tshare += o.time_s / res.full_time_s
            n += 1
            if not o.missed:
                continue
            chosen = {i.test for i in campaign.items}
            order_ids = [i.test for i in order.items]
            rank = {t: k + 1 for k, t in enumerate(order_ids)}
            reached = set(sample.reached)
            fails = {r.test for r in sample.outcomes if r.outcome == "failed"}
            for t in fails:
                if t in chosen:
                    continue
                dur = durations.get(t, 0.0)
                cause = ("no history/not reached" if t not in reached and not sample.tests else None)
                cause = ("longer than budget" if dur > budget else
                         "not reached by the graph" if t not in reached else "ranked below the cut")
                causes[cause] = causes.get(cause, 0) + 1
                miss_rows.append(dict(setting=label, project=project, commit=sample.commit, test=t, cause=cause,
                                      generated=sample.commit in gen, new=t in new[sample.commit],
                                      risk=risks.get(t), rank=rank.get(t), dur=dur, budget=budget))
    summary[label] = dict(caught=caught, failures=total, commits_failing=commits_f, commits_caught_any=commits_c,
                          commits_caught_all=commits_all, mean_time_share=tshare / n if n else None, changes=n, causes=causes)
    print(project, label, summary[label], flush=True)
    json.dump(summary, open(OUT, "w"), indent=1)
with open(str(OUT) + ".misses.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(miss_rows[0]))
    w.writeheader()
    w.writerows(miss_rows)
