# Google's per-commit pre-processing, on against off

Switch: `[modules] input_transform = "commit_log_zscore"` in `workspace.toml`. The default is `"commit_log_zscore"` (on), also for a workspace without the key; `"none"` is off.
After changing it, run `tsel train`.

Per commit, over the tests the change reaches, each `static_graph` number is shifted so that the
smallest is 0, then `log10(1 + x)`, then z-scored. The other inputs are not transformed.

All runs include simulated changes in training. Language model tagger off. "Usual thresholds" are
`sim_share` 0.25, `min_failures` 10, `theta_lo` 0.001. "Ranking only" is `min_failures` 0 and
`theta_lo` 0. Each cell is: failures caught (newly failing caught), mean tests per change.
Reproduce with `tsel evaluate`, table `preprocessing`.

## Rolling blocks

rtdrive: `--test-share 0.8 --blocks 8`, 96 changes, 62 failures (23 new).
cJSON: `--test-share 0.8 --blocks 9`, 226 changes, 20 failures (6 new), 19 of them in one block.

| model, thresholds | rtdrive off | rtdrive on | cJSON off | cJSON on |
|---|---|---|---|---|
| xgboost, usual | 59 (22), 5.6 | 59 (22), 6.3 | 7 (5), 8.1 | 7 (5), 8.1 |
| logreg, usual | 60 (22), 15.4 | 60 (22), 16.0 | 6 (4), 7.6 | 6 (4), 7.8 |
| xgboost, ranking only | 60 (23), 51.1 | 60 (23), 51.3 | 9 (4), 69.2 | 8 (3), 69.1 |
| logreg, ranking only | 61 (23), 48.0 | 60 (22), 47.9 | 7 (3), 67.0 | 7 (2), 68.0 |

APFDc, off to on: rtdrive 0.97 in all eight runs. cJSON 0.73 to 0.70, 0.66 to 0.69, 0.81 to 0.76,
0.72 to 0.75 (rows in the order above).

## Single split

rtdrive: `--test-share 0.2`, 24 changes, 17 failures (7 new).
cJSON: `--test-share 0.3`, 85 changes, 1 failure. Every variant catches it, so it says nothing.

| model, thresholds | rtdrive off | rtdrive on |
|---|---|---|
| xgboost, usual | 15 (7), 5.7 | 16 (7), 5.0 |
| logreg, usual | 15 (6), 13.2 | 15 (6), 13.5 |
| xgboost, ranking only | 15 (7), 39.3 | 16 (7), 43.5 |
| logreg, ranking only | 15 (6), 28.1 | 15 (6), 29.2 |

## Reading

No measurable gain or loss with either model. Differences are at most one failure and go in both
directions. The limits: no repeats with other seeds, only two small examples, and only the graph
numbers are transformed. It was made the default anyway, by choice, to follow the Google study.

## Earlier tables

The other tables in this folder (`summary.md`, `analysis.md`, `fractions.md`, `misses.md` and the
per-project `.md` and `.json`) were measured on 3 December 2026 with the pre-processing **off**. To
reproduce them, set `input_transform = "none"` in the workspace.
