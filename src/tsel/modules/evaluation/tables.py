"""Report "tables": sum the results over the changes and write them as results.md (one table per
compared setting) and results.json."""
import json
from pathlib import Path
from statistics import fmean

from ...types import MethodResult

COLUMNS = ("method", "failures caught", "new", "repeats", "failing changes", "precision", "F1",
           "tests per change", "time of full suite", "mean time", "longest change", "APFDc")


# a positive is a test that fails; one count per test and change
CONFUSION = ("method", "changes", "tests run", "time run", "true pos.", "false pos.", "false neg.",
             "true neg.", "precision", "recall", "accuracy", "failing changes with a failure caught")


class Tables:
    name, version = "tables", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def write(self, results: list[MethodResult], folder: Path) -> None:
        tables: dict[str, list[dict]] = {}
        for result in results:
            tables.setdefault(result.table, []).append(_summary(result))
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "results.json").write_bytes((json.dumps(tables, indent=1) + "\n").encode("utf-8"))
        lines = []
        for name, rows in tables.items():
            columns, cells = (CONFUSION, _confusion) if name.startswith("fractions") else (COLUMNS, _cells)
            lines += [f"## {name}", "", f"{rows[0]['changes']} changes evaluated.", "",
                      "| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
            lines += ["| " + " | ".join(cells(row)) + " |" for row in rows] + [""]
        (folder / "results.md").write_bytes("\n".join(lines).encode("utf-8"))


def _summary(result: MethodResult) -> dict:
    changes, n = result.changes, result.repeats

    def count(value) -> float:
        total = sum(value(c) for c in changes) / n
        return int(total) if total == int(total) else total

    def ratio(a, b):
        return a / b if b else None

    caught = count(lambda c: c.overall.caught)
    failures = count(lambda c: c.overall.caught + c.overall.missed)
    run = count(lambda c: c.overall.tests_run)
    apfdc = [c.apfdc for c in changes if c.apfdc is not None]
    total = count(lambda c: c.tests_total)
    tn = total - run - (failures - caught)
    return {
        "tp": caught, "fp": run - caught, "fn": failures - caught, "tn": tn,
        "recall": ratio(caught, failures), "accuracy": ratio(caught + tn, total),
        "tests_share": ratio(run, total),
        "method": result.method, "changes": count(lambda c: 1),
        "caught": caught, "failures": failures,
        "new_caught": count(lambda c: c.new.caught),
        "new_failures": count(lambda c: c.new.caught + c.new.missed),
        "repeat_caught": count(lambda c: c.repeat.caught),
        "repeat_failures": count(lambda c: c.repeat.caught + c.repeat.missed),
        "failing_changes_caught": count(lambda c: c.overall.caught > 0),
        "failing_changes": count(lambda c: c.overall.caught + c.overall.missed > 0),
        "precision": ratio(caught, run), "f1": ratio(2 * caught, run + failures) if failures else None,
        "tests": ratio(run, count(lambda c: 1)),
        "time_share": ratio(sum(c.overall.time_s for c in changes), sum(c.full_time_s for c in changes)),
        "mean_time_s": ratio(sum(c.overall.time_s for c in changes), len(changes)) or 0.0,
        "max_time_s": max((c.overall.time_s for c in changes), default=0.0),
        "apfdc": fmean(apfdc) if apfdc else None}


def _cells(row: dict) -> list[str]:
    def number(value):
        return f"{value:g}" if value == int(value) else f"{value:.1f}"

    def of(a, b):
        return f"{number(row[a])} of {number(row[b])}"

    def percent(value):
        return "-" if value is None else f"{100 * value:.0f} %"

    def two(value):
        return "-" if value is None else f"{value:.2f}"

    return [row["method"], of("caught", "failures"), of("new_caught", "new_failures"),
            of("repeat_caught", "repeat_failures"), of("failing_changes_caught", "failing_changes"),
            percent(row["precision"]), two(row["f1"]), f"{row['tests'] or 0:.1f}",
            percent(row["time_share"]), f"{row['mean_time_s']:.3g} s", f"{row['max_time_s']:.3g} s", two(row["apfdc"])]


def _confusion(row: dict) -> list[str]:
    def number(value):
        return f"{value:g}" if value == int(value) else f"{value:.1f}"

    def percent(value, digits=0):
        return "-" if value is None else f"{100 * value:.{digits}f} %"

    return [row["method"], number(row["changes"]), percent(row["tests_share"]), percent(row["time_share"]),
            *(number(row[k]) for k in ("tp", "fp", "fn", "tn")),
            *(percent(row[k], 1) for k in ("precision", "recall", "accuracy")),
            f"{number(row['failing_changes_caught'])} of {number(row['failing_changes'])}"]
