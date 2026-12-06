"""Re-tags the sampled changes of the audit in several variants of the change question.
Run from the repository root with the repository's python, the GPU server of `tsel llm start` already
running (it is only asked, never started):

    .venv\Scripts\python.exe docs\evaluation\2026-12-05\llm_tag_audit_data\retag2.py [variant ...]

Writes retag_<variant>_<project>.json next to this file; reads the workspaces, writes nothing into
them, does not use their cache. Variants: users_d0, users_d1, users_d2 (how many levels of callers the
question lists), and the same with the suffix _flat (one step: all tags offered, no area step)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "src")
from tsel.assembly import build_tools                      # noqa: E402
from tsel.config import load_config                        # noqa: E402
from tsel.modules.llm.llm_tagger import LlmTagger          # noqa: E402
from tsel.modules.llm.local_llama import LocalLlama        # noqa: E402
from tsel.pipelines.analysis import analyse, impact_notes    # noqa: E402
from tsel.ports.snapshot import NoSnapshots as _Silent                 # noqa: E402
from tsel.types import TagSet, Tag                         # noqa: E402

HERE = Path(__file__).resolve().parent
VARIANTS = ["users_d0", "users_d1", "users_d2", "users_d0_flat", "users_d1_flat"]
wanted = sys.argv[1:] or VARIANTS
for project in ("cjson", "rtdrive"):
    config = load_config(f"ws_{project}")
    tools = build_tools(config)
    tagger = LlmTagger(LocalLlama(config.llm.url, config.llm.model, config.llm.timeout_s))
    tagset = tools.store.tagset()
    flat = TagSet([Tag(t.name, t.description, "", t.category) for t in tagset.tags])
    sample = json.loads((HERE / f"sample_{project}.json").read_text())
    results = {v: {} for v in wanted}
    started = time.time()
    for sha in sample["fail"] + sample["pass"]:
        base = tools.vcs.commit(sha).parents[0]
        analysis = analyse(tools, base, sha, _Silent())
        for variant in wanted:
            depth = int(variant.split("_")[1][1])
            answer = tagger.tag_change(analysis.diff, flat if variant.endswith("_flat") else tagset,
                                       impact_notes(analysis, depth))
            results[variant][sha] = {"tags": answer.tags, "slight": answer.slight,
                                     "no_functional_change": answer.no_functional_change}
            print(project, sha[:8], variant, results[variant][sha], flush=True)
        for variant in wanted:
            (HERE / f"retag_{variant}_{project}.json").write_text(json.dumps(results[variant], indent=1))
    print(project, "done in", round(time.time() - started), "s", flush=True)
