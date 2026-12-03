"""What running only a fraction of the tests catches: a method's order of the tests, cut off at a
share of their number or of their time. No budget, risk cut-off or change gate applies here."""

FRACTIONS = (1, 2, 3, 5, 10, 20, 30, 40, 50, 100)      # percent


def by_count(order: list, percent: float, total: int) -> list:
    """The first percent of all `total` tests (at least one). An order may name only some."""
    return order[:max(1, round(total * percent / 100))]


def by_time(order: list, durations: dict, percent: float) -> list:
    """In order while the time of all tests in `durations` times percent lasts; a test that does
    not fit is skipped."""
    left = sum(durations.values()) * percent / 100 * (1 + 1e-9)
    taken = []
    for test in order:
        if durations[test] <= left:
            taken.append(test)
            left -= durations[test]
    return taken
