"""Campaign score study: the campaign builder's scores compared on the rolling evaluation, and the
inputs of every held-out change saved, so that other scores can be tried without training again.

    python tools/campaign_study.py --ws <ws> --history <history.json> --simulated <simulated.json>
                                   --test-share 0.8 --blocks 8 [--shares 5,10,20,50] [--rows PREFIX [PREFIX ...]] --out <folder>

Writes <folder>/results.md (one table per budget, the rows of COMPARISONS["campaign_score"], on the
proposed settings) and <folder>/changes.json: per held-out change the risks, durations, outcomes
and budgets of the proposed settings, so other scores can be replayed without training again.
--rows keeps only the rows whose label starts with one of the prefixes (one argument each, because
labels contain commas); the row changes.json is taken from runs in any case.
Use a workspace copy with tagger = "none" (the evaluations so far ran without the language model).
"""
import argparse
import dataclasses
import json
import sys
from pathlib import Path

from tsel import registry
from tsel.assembly import build_experiment
from tsel.config import load_config
from tsel.pipelines import evaluate as ev, evaluate_folds as folds, evaluate_settings as sett
from tsel.types import MethodResult

BASE = sett.PROPOSED                 # the final model of docs/evaluation/misses.md


class _Recording(ev.Evaluation):
    sink = None

    def _risks(self, setting, sample, past, trained, gate, recorded_all=True):
        risks, durations = super()._risks(setting, sample, past, trained, gate, recorded_all)
        if self.sink is not None:
            self.sink.append({
                "commit": sample.commit, "no_change": sample.no_change,
                "new": sorted(self.data.new[sample.commit]),
                "outcomes": [[r.test, r.outcome, r.duration_s] for r in sample.outcomes],
                "risks": risks, "durations": durations})
        return risks, durations


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ws", type=Path, required=True)
    p.add_argument("--history", type=Path, required=True)
    p.add_argument("--simulated", type=Path, required=True)
    p.add_argument("--test-share", type=float, default=0.8)
    p.add_argument("--blocks", type=int, default=8)
    p.add_argument("--shares", default="5,10,20,50", help="budgets in %% of the full run, comma list")
    p.add_argument("--rows", nargs="+", help="label prefixes of the rows to run; default all")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    shares = tuple(int(s) for s in args.shares.split(","))
    progress = lambda text: print(text, file=sys.stderr)
    wanted = lambda label: args.rows is None or label.startswith(tuple(args.rows))
    unknown = [r for r in args.rows or () if not any(l.startswith(r) for l, _ in sett.COMPARISONS["campaign_score"])]
    if unknown:
        p.error(f"--rows: no campaign_score row starts with {unknown}")
    config = load_config(args.ws)
    exp = build_experiment(config)
    history = registry.build("history", config, path=args.history)
    simulated = registry.build("simulated", config, path=args.simulated).changes()
    data = folds.Data(exp, history, simulated, args.test_share, args.blocks, progress)
    shared = ev.Shared()
    results, dump = {}, []
    for number, fold in enumerate(data.folds):
        ev_ = _Recording(exp, data, fold, shared, 20, progress)
        for share in shares:
            for label, setting in sett.COMPARISONS["campaign_score"]:
                if not (wanted(label) or label.startswith("linear (")):
                    continue
                setting = dataclasses.replace(BASE, theta_hi=setting.theta_hi, campaign=setting.campaign)
                progress(f"block {number + 1}/{len(data.folds)}, {share} %: {label}")
                ev_.sink = [] if label.startswith("linear (") else None
                changes = ev_.tool(setting, share)
                if ev_.sink is not None:
                    dump += [dict(c, block=number, share=share, budget_s=fold.full_time * share / 100)
                             for c in ev_.sink]
                if not wanted(label):
                    continue
                key = (f"{share} % budget", label)
                results.setdefault(key, MethodResult(key[0], label, [], 1)).changes += changes
    args.out.mkdir(parents=True, exist_ok=True)
    exp.report.write(list(results.values()), args.out)
    (args.out / "changes.json").write_text(json.dumps(dump), encoding="utf-8")
    print(data.summary(20))


if __name__ == "__main__":
    main()
