"""Build one commit of a project and run its tests (the steps of collect_history)."""
import shutil
from pathlib import Path

import collect_history

from .accept import Result


class Build:
    def __init__(self, cc: str, project: dict, repo: Path, work: Path, sha: str):
        self.root = work / sha
        _, self.programs, errors = collect_history.build(cc, project, repo, sha, work)
        self.broken = len(errors)

    def run(self) -> Result:
        outcomes = {}
        for test_file, exe in self.programs:
            for name, (outcome, _) in collect_history.run_program(self.root, test_file, exe).items():
                outcomes[f"{test_file}::{name}"] = outcome
        return Result(outcomes, self.broken)

    def remove(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)
