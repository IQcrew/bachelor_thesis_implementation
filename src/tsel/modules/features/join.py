"""InputBuilder "join": put the input groups side by side, matching rows by test."""
from ...types import FeatureTable


class Join:
    name, version = "join", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def join(self, groups: list[FeatureTable]) -> FeatureTable:
        """Rows in the order of the first group."""
        if not groups:
            return FeatureTable()
        columns = [c for group in groups for c in group.columns]
        if len(set(columns)) != len(columns):
            raise ValueError(f"a column name appears twice: {columns}")
        tests = groups[0].tests
        rows = []
        for group in groups:
            if sorted(group.tests) != sorted(tests):
                raise ValueError(f"the groups {groups[0].columns} and {group.columns} hold different tests")
            rows.append(dict(zip(group.tests, group.values)))
        return FeatureTable(columns, list(tests),
                            [[v for group in rows for v in group[test]] for test in tests])
