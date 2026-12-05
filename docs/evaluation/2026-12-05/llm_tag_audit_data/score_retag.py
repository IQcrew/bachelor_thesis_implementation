"""Scores the retag_*.json files against the hand judgements (judge.py) and the stored answers.
Run from the repository root:  python docs/evaluation/2026-12-05/llm_tag_audit_data/score_retag.py"""
import json
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, "src")
from judge import CH  # noqa: E402

def score(sets, project, sample):
    tp = fp = fn = exact = main_hit = real = flag_ok = 0
    for i, sha in enumerate(sample):
        cm, cs, nf = CH[project][i]
        got = sets[sha]
        s = set(got["tags"]); c = set(cm + cs)
        tp += len(s & c); fp += len(s - c); fn += len(c - s); exact += s == c
        if cm:
            real += 1; main_hit += bool(s & set(cm))
        flag_ok += bool(got["no_functional_change"] or not s) == bool(nf) if nf else 0
    return dict(precision=round(tp / (tp + fp), 2) if tp + fp else 0, recall=round(tp / (tp + fn), 2), exact=f"{exact}/{len(sample)}",
                main_found=f"{main_hit}/{real}", nofunc_found=f"{flag_ok}/{sum(1 for i in range(len(sample)) if CH[project][i][2])}")
for project in ("cjson", "rtdrive"):
    sample = json.loads((HERE / f"sample_{project}.json").read_text())
    shas = sample["fail"] + sample["pass"]
    stored = pickle.load(open(f"docs/evaluation/default_model/stored_answers/answers_{project}.pickle", "rb"))["tags"]
    rows = {"stored (4 Dec)": {s: {"tags": stored[s].tags, "no_functional_change": stored[s].no_functional_change} for s in shas}}
    for f in sorted(HERE.glob(f"retag*_{project}.json")):
        rows[f.name[:-len(project) - 6]] = json.loads(f.read_text())
    print("==", project)
    for name, sets in rows.items():
        print(name, score(sets, project, shas))
