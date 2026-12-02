"""HistorySource over one history JSON file (format in docs/details.md).

A run takes its commit, date and full_run from its commit entry. "parent" is not used.
"""
import dataclasses
import json
from pathlib import Path

from ...ports.history import HistoryError
from ...times import parse_time
from ...types import CommitRecord, TestRun


class HistoryJson:
    name, version = "history_json", "1"

    def __init__(self, path: Path | str):
        path = Path(path)
        self._commits: dict[str, CommitRecord] = {}
        try:
            for entry in json.loads(path.read_text(encoding="utf-8-sig"))["commits"]:
                sha, date = entry["sha"], parse_time(entry["date"])
                full_run = entry.get("full_run", False)
                if sha in self._commits:
                    raise ValueError(f"commit {sha} is listed twice")
                runs = [TestRun(r["test"], sha, date, r["outcome"], r.get("duration_s"), full_run=full_run)
                        for r in entry["runs"]]
                self._commits[sha] = CommitRecord(sha, date, full_run, runs)
        except (OSError, KeyError, TypeError, ValueError) as error:
            raise HistoryError(f"{path}: bad history file: {error!r}") from error

    @classmethod
    def from_settings(cls, config, path: Path | str):
        """The file is not a setting: it is given with the command."""
        return cls(path)

    def commits(self) -> list[CommitRecord]:
        return [dataclasses.replace(c, runs=[dataclasses.replace(r) for r in c.runs])
                for c in self._commits.values()]
