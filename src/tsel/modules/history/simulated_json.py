"""SimulatedSource over one file of simulated failing changes: the history JSON format, each
commit also with "parent" and "simulated": {"source_commit"} (examples/tools/simulate)."""
import json
from pathlib import Path

from ...ports.history import HistoryError
from ...types import SimulatedChange
from .history_json import HistoryJson


class SimulatedJson:
    name, version = "simulated_json", "1"

    def __init__(self, path: Path | str):
        path = Path(path)
        records = {r.commit: r for r in HistoryJson(path).commits()}
        try:
            self._changes = [
                SimulatedChange(e["sha"], e["parent"], e["simulated"]["source_commit"], records[e["sha"]].runs)
                for e in json.loads(path.read_text(encoding="utf-8-sig"))["commits"]]
        except (KeyError, TypeError) as error:
            raise HistoryError(f"{path}: not a file of simulated changes: {error!r}") from error

    @classmethod
    def from_settings(cls, config, path: Path | str):
        return cls(path)

    def changes(self) -> list[SimulatedChange]:
        return list(self._changes)
