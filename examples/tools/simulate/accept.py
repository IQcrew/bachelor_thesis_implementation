"""Decide whether a candidate is a usable failing change."""
from dataclasses import dataclass, field


@dataclass
class Result:
    outcomes: dict[str, str]     # test id -> passed | failed
    broken: int = 0              # test programs that did not build


@dataclass
class Verdict:
    reason: str                  # "accepted" or why it is rejected
    new_failures: list[str] = field(default_factory=list)


def _new_failures(real: Result, run: Result) -> list[str]:
    return sorted(t for t, o in run.outcomes.items() if o == "failed" and real.outcomes.get(t) == "passed")


def judge(real: Result, first: Result, second: Result, max_fail_fraction: float) -> Verdict:
    """`real` is the commit without the fault; `first` and `second` are two runs with it."""
    if first.broken > real.broken or not first.outcomes:
        return Verdict("does not compile")
    failures = _new_failures(real, first)
    if failures != _new_failures(real, second):
        return Verdict("flaky")
    if not failures:
        return Verdict("survived")
    if len(failures) > max_fail_fraction * len(first.outcomes):
        return Verdict("breaks too much")
    return Verdict("accepted", failures)
