"""Runs tools/default_model_study.py unchanged, with the stored tag answers of the 4 December
evaluation instead of the language model. Any request to the LLM server fails instead of being sent.
A test or change without a stored answer stays untagged; the numbers are written to
tag_coverage.json. Run from the repository root, with the script and its arguments:

    python docs/evaluation/default_model/run_with_stored_answers.py tools/default_model_study.py ...
"""
import json
import pickle
import runpy
import sys
from pathlib import Path

from tsel import assembly
from tsel.modules.llm.local_llama import LocalLlama
from tsel.types import TestTags

HERE = Path(__file__).resolve().parent
coverage = {}


def _blocked(self, prompt):
    raise RuntimeError("a request to the LLM server was blocked")


class Stored:
    def __init__(self, project):
        with open(HERE / "stored_answers" / f"answers_{project}.pickle", "rb") as file:
            self.answers = pickle.load(file)
        self.seen = coverage[project] = {"tests": {}, "changes": {}}

    def tag_test(self, test, source, tagset):
        answer = self.answers["tests"].get(test.id)
        self.seen["tests"][str(test.id)] = "stored" if answer else "no answer"
        return answer or TestTags()

    def tag_change(self, diff, tagset):
        answer = self.answers["tags"].get(diff.head)
        self.seen["changes"][diff.head] = ("stored" if answer else
                                           "unreadable" if diff.head in self.answers["tags"] else "no answer")
        return answer


build_tools = assembly.build_tools


def build_with_stored(config):
    tools = build_tools(config)
    tools.tagger = Stored(config.workspace.resolve().name.removeprefix("ws_"))
    tools.store.tests = lambda: []      # as in the evaluation: test tags come from the stored answers only
    return tools


def summary():
    return {project: {kind: {"all": len(found), **{state: sum(v == state for v in found.values())
                      for state in ("stored", "unreadable", "no answer")}}
                      for kind, found in seen.items()}
            for project, seen in coverage.items()}


LocalLlama.complete = _blocked
assembly.build_tools = build_with_stored
sys.argv = sys.argv[1:]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    (out / "tag_coverage.json").write_text(json.dumps(summary(), indent=1), encoding="utf-8")
    print("tag coverage:", json.dumps(summary()), file=sys.stderr, flush=True)
