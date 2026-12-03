"""Record old results. A commit that already has runs is skipped, so importing twice is safe."""
import dataclasses

from ..ports.history import HistorySource
from .tools import Tools


def import_history(tools: Tools, history: HistorySource) -> tuple[int, int]:
    """(commits imported, commits skipped)."""
    with tools.snapshots.start("import") as run:
        known = {r.commit for r in tools.store.runs(provisional=None)}
        runs, imported, skipped = [], 0, 0
        for record in history.commits():
            if not record.runs:
                continue
            if record.commit in known:
                skipped += 1
                continue
            provisional = not tools.vcs.is_on_main(record.commit)
            runs += [dataclasses.replace(r, source="imported", selected_by_tool=False,
                                         provisional=provisional) for r in record.runs]
            imported += 1
        tools.store.add_runs(runs)
        run.step("import", {"commits": imported, "skipped": skipped, "runs": len(runs)})
    return imported, skipped
