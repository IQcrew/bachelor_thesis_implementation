"""InputTransform: what is done to the inputs of one change before the model sees them.

"none" leaves them. "commit_log_zscore" is the pre-processing of the Google study (Mehnaz et al.,
2026), on the static graph inputs only: per change and column, over the tests that the static
analysis reaches, shift so that the smallest value is 0, take log10(1 + x), then the z-score
(mean 0, deviation 1; a column with one value everywhere becomes 0). The other tests keep their
missing values; static_path and the other input groups stay as they are.
"""
import math
from statistics import fmean, pstdev

from ...types import FeatureTable
from .graph_columns import MEASURES, SUMMARIES

COLUMNS = frozenset(f"{measure}_{summary}" for measure in MEASURES for summary, _ in SUMMARIES)


class NoTransform:
    name, version = "none", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def transform(self, table: FeatureTable) -> FeatureTable:
        return table


class CommitLogZscore:
    name, version = "commit_log_zscore", "1"

    @classmethod
    def from_settings(cls, config):
        return cls()

    def transform(self, table: FeatureTable) -> FeatureTable:
        """A new table; the given one stays as it is."""
        values = [list(row) for row in table.values]
        for i, column in enumerate(table.columns):
            if column not in COLUMNS:
                continue
            rows = [row for row in values if row[i] is not None]    # only reached tests have values
            if not rows:
                continue
            smallest = min(row[i] for row in rows)
            logs = [math.log10(1 + row[i] - smallest) for row in rows]
            mean, deviation = fmean(logs), pstdev(logs)
            for row, x in zip(rows, logs):
                row[i] = (x - mean) / deviation if deviation > 0 else 0.0
        return FeatureTable(list(table.columns), list(table.tests), values)
