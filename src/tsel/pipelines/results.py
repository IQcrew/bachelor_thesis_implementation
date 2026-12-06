"""Files the command line hands to the pipelines: a results file, and the campaign file it writes."""
import json
from pathlib import Path

from ..serialize import to_dict
from ..times import parse_time
from ..types import CommitRecord, Round, TestRun
from .tools import Tools

NO_DATE = parse_time("2000-01-01T00:00:00Z")    # a results file has none; the commit's is used


def read_results(path: Path) -> CommitRecord:
    """{"commit": optional, "full_run": optional, "runs": [{"test", "outcome", "duration_s"}]}"""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        commit, full_run = data.get("commit", ""), data.get("full_run", False)
        if type(full_run) is not bool or not isinstance(commit, str):
            raise TypeError("commit must be text, full_run true or false")
        runs = [TestRun(r["test"], commit, NO_DATE, r["outcome"], r.get("duration_s"))
                for r in data["runs"]]
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        raise ValueError(f"{path}: bad results file: {error!r}") from error
    return CommitRecord(commit, NO_DATE, full_run, runs)


def load_results(tools: Tools, commit: str, path: Path) -> CommitRecord:
    """The results file, which must be about this commit if it names one."""
    results = read_results(path)
    if results.commit:
        sha, theirs = tools.vcs.commit(commit).sha, tools.vcs.commit(results.commit).sha
        if sha != theirs:
            raise ValueError(f"{path} holds results of {theirs}, not of {sha}")
    return results


def write_campaign(rnd: Round, out: Path) -> None:
    """The chosen tests of a round as a JSON file."""
    data = {"commit": rnd.commit, "budget_s": rnd.budget_s, "recall": rnd.recall,
            "model_version": rnd.model_version, "tests": to_dict(rnd.campaign.items)}
    if rnd.exploration is not None:     # extra random tests: run them too, report them like the others
        data["exploration"] = {"probability": rnd.exploration.probability, "seed": rnd.exploration.seed,
                               "tests": to_dict(rnd.exploration.items)}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
