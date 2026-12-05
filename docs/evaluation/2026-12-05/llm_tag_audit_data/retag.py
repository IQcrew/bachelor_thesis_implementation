"""Re-tags the sampled changes of the audit with the current tagger (cosmetic-hunk filter, version 5).
Run from the repository root with the repository's python, with the GPU server of `tsel llm start`
already running (it is only asked, never started):

    .venv\Scripts\python.exe docs\evaluation\2026-12-05\llm_tag_audit_data\retag.py

Writes retag_<project>.json next to this file. Reads the workspaces, writes nothing into them and
does not use their cache: the stored answers stay as they were."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "src")
from tsel.assembly import build_tools                      # noqa: E402
from tsel.config import load_config                        # noqa: E402
from tsel.modules.llm.llm_tagger import LlmTagger          # noqa: E402
from tsel.modules.llm.local_llama import LocalLlama        # noqa: E402

HERE = Path(__file__).resolve().parent
for project in ("cjson", "rtdrive"):
    config = load_config(f"ws_{project}")
    tools = build_tools(config)
    tagger = LlmTagger(LocalLlama(config.llm.url, config.llm.model, config.llm.timeout_s))
    tagset = tools.store.tagset()
    sample = json.loads((HERE / f"sample_{project}.json").read_text())
    out, started = {}, time.time()
    for sha in sample["fail"] + sample["pass"]:
        base = tools.vcs.commit(sha).parents[0]
        diff = tools.vcs.diff(base, sha)
        answer = tagger.tag_change(diff, tagset)
        out[sha] = {"tags": answer.tags, "slight": answer.slight, "no_functional_change": answer.no_functional_change}
        print(project, sha[:8], out[sha], flush=True)
    (HERE / f"retag_{project}.json").write_text(json.dumps(out, indent=1))
    print(project, "done in", round(time.time() - started), "s", flush=True)
