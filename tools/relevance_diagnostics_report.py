"""Markdown tables from tools/relevance_diagnostics.py.   python tools/relevance_diagnostics_report.py <eval folder>"""
import pickle
import sys
from pathlib import Path

E = Path(sys.argv[1])
NAMES = (("full", "current formula"), ("coverage", "coverage formula"), ("cooc_max", "co-occurrence, max"),
         ("cooc_sum", "co-occurrence, sum"), ("cooc_top3", "co-occurrence, top-3 mean"),
         ("idf_cos", "IDF cosine"), ("emb_cos", "embedding, cosine"), ("emb_attn", "embedding, attention"),
         ("emb_fail_cos", "embedding + failure links, cosine"), ("emb_fail_attn", "embedding + failure links, attention"),
         ("tt_pool", "two-tower, mean pooling (supervised)"), ("tt_cross", "two-tower, cross attention (supervised)"),
         ("sgns", "word2vec (skip-gram, negative sampling), cosine"),
         ("sgns_fail", "word2vec + failure links, cosine"),
         ("lm_attn", "small language model over tags, learned attention (contextual PMI)"),
         ("lm_uniform", "same, uniform attention (bag of tags)"), ("test failure rate", "(reference) test's own earlier failure rate"))


def f(x, n=3):
    return "-" if x is None else f"{x:.{n}f}"


out = ["## Each score alone against faults (6 December, later run)", "",
       "Failing vs passing (change, test) pairs. Time split: first 25 % of commits history only, 25-50 % validation "
       "(hyper-parameters chosen here, by AUC within test-failure-rate groups), 50-100 % test. Every learned score is "
       "trained on earlier commits only (two-tower refit every 60 commits). No XGBoost. "
       "\"no tag\" = the pairs that share no tag under the current formula. Percentile: of the failing tests among the tests "
       "of the same change (1 = ranked first); hit@k: share of failing commits with a failing test in the first k. "
       "\"within rate\": AUC inside 10 groups of tests with similar earlier failure rate. "
       "\"rate -> rate+score\": test AUC of a logistic model on the rate alone and on rate + score (fitted on the validation slice).", ""]
for p, pname in (("rtdrive", "rtdrive"), ("cjson", "cJSON")):
    d = pickle.load(open(E / f"diag_{p}.pickle", "rb"))
    r = d["result"]
    any_ = next(iter(r.values()))
    out += [f"### {pname}: {any_['pairs']} test pairs, {any_['failing']} failing ({any_['zero_failing']} of them in {any_['zero_pairs']} pairs with no shared tag), {any_['commits']} failing commits", "",
            "| score | AUC | AP | AUC no tag | percentile | percentile no tag | hit@1 | hit@3 | hit@10 | AUC within rate | rate -> rate+score |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, name in NAMES:
        if key not in r:
            continue
        x = r[key]
        out.append(f"| {name} | {f(x['auc'])} | {f(x['ap'])} | {f(x['auc0'])} | {f(x['pct'])} | {f(x['pct0'])} | "
                   f"{f(x['hit'][1], 2)} | {f(x['hit'][3], 2)} | {f(x['hit'][10], 2)} | {f(x['strat'])} | "
                   f"{f(x['rate_alone'])} -> {f(x['rate_plus'])} |")
    out.append("")
    t = d["tuned"]
    out += [f"Chosen on the validation slice: co-occurrence prior {t['cooc']:g} runs; embedding cosine dim/tau {t['emb_cos']}, attention {t['emb_attn']}; "
            f"two-tower pooled dim/sharpness/L2 {t['tt_pool']}, cross {t['tt_cross']}; tag language model (dim, attention, steps) {t.get('lm')}. "
            "Grid:", ""]
    if "lm_tuned" in d:
        out += [f"Tag language model, chosen on validation (dim, learned attention?, steps): {d['lm_tuned'][True]} learned, {d['lm_tuned'][False]} uniform.", ""]
    out += ["| group | settings tried | validation AUC within rate, min - max |", "|---|---|---|"]
    for kind in dict.fromkeys(x[0] for x in d["log"]):
        scores = [x[2] for x in d["log"] if x[0] == kind]
        out.append(f"| {kind} | {len(scores)} | {f(min(scores))} - {f(max(scores))} |")
    out.append("")
print("\n".join(out))
