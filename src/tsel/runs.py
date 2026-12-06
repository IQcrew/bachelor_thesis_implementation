"""What counts as the history of runs."""
from .types import TestRun


def usable(runs: list[TestRun]) -> list[TestRun]:
    """The runs that count as history: of commits on main and not chosen by the tool."""
    return [r for r in runs if not r.selected_by_tool and not r.provisional]
