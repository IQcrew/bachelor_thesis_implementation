"""Run from the repo root: .venv\Scripts\python.exe docs\evaluation\2026-12-05\llm_tag_audit_data\build_blind_pack.py"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from views import changed_functions, view_before_after, view_diff   # noqa: E402
from tsel.assembly import build_tools                                # noqa: E402
from tsel.config import load_config                                  # noqa: E402
from tsel.pipelines.analysis import analyse                            # noqa: E402
from tsel.ports.snapshot import NoSnapshots as _Silent                           # noqa: E402

OUT = HERE.parent / "blind_rater"
OUT.mkdir(exist_ok=True)
TASK = ("You label a code change in a C project with tags. A tag names a feature of the project. Choose the tags of the "
        "functionality whose behaviour the changed lines (those starting with + or -) can affect. Look at the changed lines; "
        "the unchanged lines around them are only context. Do not add a tag because its area is related, nearby or in the same "
        "file. Most changes need one to five tags. Judge by the code, not by its comments. Give each tag one of two strengths: "
        "'main' = the changed lines change what this functionality does; 'slight' = it is only touched indirectly, because it "
        "uses or passes on what changed. Use only the tags of tag_list. Also decide 'no_functional_change': true only if the "
        "program behaves exactly as before. Each change is given twice: 'diff' (the filtered diff) and 'changed_functions' "
        "(the changed functions before and after; other changes as diff). 'no_code_left' = true means no code line changed "
        "after comments and cosmetic edits were removed. The area step: tags have a group; first decide which groups the change "
        "concerns (usually one or two), then pick tags from those groups plus the 'general' and 'platform' tags. You may do this "
        "in one step.")
FORMAT = {"answer_file": "answers_<project>.json", "answer": {"<id>": {"main": ["tag", "..."], "slight": ["tag", "..."], "no_functional_change": False}}}
for project in ("cjson", "rtdrive"):
    tools = build_tools(load_config(f"ws_{project}"))
    sample = json.loads((HERE / f"sample_{project}.json").read_text())
    shas = sample["fail"] + sample["pass"]
    order = list(range(len(shas)))
    random.Random(5).shuffle(order)
    ids, changes = {}, {}
    for number, i in enumerate(order):
        cid = f"c{number:02d}"
        ids[cid] = i
        sha = shas[i]
        base = tools.vcs.commit(sha).parents[0]
        analysis = analyse(tools, base, sha, _Silent())
        funcs = changed_functions(tools, analysis, base)
        diff = view_diff(funcs, analysis)
        changes[cid] = {"diff": diff, "changed_functions": view_before_after(funcs, analysis), "no_code_left": diff == ""}
        print(project, cid, flush=True)
    tags = [{"name": t.name, "category": t.category, "group": t.group, "description": t.description}
            for t in tools.store.tagset().tags]
    (OUT / f"input_{project}.json").write_text(json.dumps({"task": TASK, "answer_format": FORMAT, "tag_list": tags,
                                                           "changes": changes}, indent=1), encoding="utf-8")
    (HERE / f"blind_map_{project}.json").write_text(json.dumps(ids, indent=1))
