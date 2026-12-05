# Feature importance of the risk models (5 December 2026, 27 columns)

Models trained on all commits of each rebuilt history (default setup, stored tags, no simulated changes), in temporary workspaces that are not kept. Rows: the last 300 commits, which are in the training range.

gain = how much the splits on a column cut the training loss; cover = rows passing through them; weight = number of splits; SHAP = mean absolute contribution to the log-odds. All as shares of the model total. corr > 0: a higher value raises the risk.

Read the group totals first: correlated columns split their importance arbitrarily, and failing rows are few.

The table of 4 December had a mismatch of about 2 against xgboost. Cause: the script compared in float64, xgboost compares in float32. With float32 the mismatch is about 4e-6. The fix was applied to a temporary copy of `tools/feature_importance.py`; the script in the repository is unchanged.

## cJSON

Trained on commit `9f3f7ff0`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 27 columns. SHAP on 46057 rows of the last 300 stored rounds, 377 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 3.0e-14; max |margin - xgboost margin| = 3.02e-06.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| static graph | 16 | 64.2 | 32.3 | 34.1 | 64.0 | +2.75 |
| fixed score (cold start) | 1 | 4.5 | 7.7 | 5.3 | 18.4 | +0.19 |
| history | 5 | 25.2 | 46.3 | 48.3 | 10.6 | +0.92 |
| change (aspect risk, scope) | 2 | 2.6 | 4.1 | 3.1 | 3.8 | +0.08 |
| tags and overlap | 3 | 3.5 | 9.5 | 9.2 | 3.2 | +0.15 |

### All 27 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `paths_median` (pre-processed) | static graph | 13.8 | 6.4 | 3.1 | 20.7 | -0.75 | +0.60 | 91 |
| 2 | `fixed_score` | fixed score (cold start) | 4.5 | 7.7 | 5.3 | 16.8 | +0.82 | +0.19 | 0 |
| 3 | `tree_size_max` (pre-processed) | static graph | 6.8 | 2.1 | 0.6 | 8.6 | -0.23 | +0.31 | 91 |
| 4 | `interface_paths_min` (pre-processed) | static graph | 2.0 | 2.0 | 1.0 | 6.0 | +0.25 | +0.09 | 91 |
| 5 | `tree_size_median` (pre-processed) | static graph | 29.0 | 2.0 | 0.7 | 5.7 | -0.11 | +1.29 | 91 |
| 6 | `runs_last_7_days` | history | 5.4 | 15.3 | 12.9 | 5.2 | +0.22 | +0.27 | 0 |
| 7 | `distance_min` (pre-processed) | static graph | 1.8 | 2.0 | 5.2 | 3.9 | +0.02 | +0.08 | 91 |
| 8 | `paths_max` (pre-processed) | static graph | 2.4 | 2.3 | 3.2 | 3.8 | -0.32 | +0.09 | 91 |
| 9 | `commits_since_failure` | history | 13.4 | 16.4 | 17.9 | 3.6 | -0.43 | +0.36 | 28 |
| 10 | `max_outdegree_min` (pre-processed) | static graph | 3.5 | 3.4 | 5.2 | 3.6 | -0.38 | +0.11 | 91 |
| 11 | `max_outdegree_median` (pre-processed) | static graph | 1.0 | 1.7 | 1.9 | 3.4 | -0.36 | +0.03 | 91 |
| 12 | `change_scope` | change (aspect risk, scope) | 2.1 | 3.2 | 2.0 | 3.3 | -0.90 | +0.06 | 0 |
| 13 | `runs_last_28_days` | history | 4.6 | 10.1 | 9.8 | 2.8 | +0.11 | +0.31 | 0 |
| 14 | `tag_test_count` | tags and overlap | 1.5 | 3.2 | 4.5 | 2.2 | +0.50 | +0.06 | 10 |
| 15 | `failure_rate_last_100` | history | 1.5 | 3.9 | 5.9 | 2.1 | +0.73 | -0.03 | 0 |
| 16 | `tree_size_min` (pre-processed) | static graph | 0.1 | 0.3 | 0.1 | 1.5 | +0.53 | +0.00 | 91 |
| 17 | `interface_paths_max` (pre-processed) | static graph | 0.2 | 0.8 | 0.6 | 1.4 | +0.32 | +0.01 | 91 |
| 18 | `tag_change_count` | tags and overlap | 0.9 | 4.0 | 2.4 | 1.2 | -0.74 | +0.07 | 10 |
| 19 | `distance_median` (pre-processed) | static graph | 1.3 | 2.3 | 2.2 | 1.2 | +0.42 | +0.05 | 91 |
| 20 | `relevance` | tags and overlap | 1.1 | 2.3 | 2.3 | 0.7 | +0.57 | +0.02 | 10 |
| 21 | `paths_min` (pre-processed) | static graph | 0.9 | 2.6 | 4.5 | 0.6 | +0.17 | +0.04 | 91 |
| 22 | `interface_paths_median` (pre-processed) | static graph | 0.1 | 0.1 | 0.9 | 0.4 | -0.41 | +0.00 | 91 |
| 23 | `distance_max` (pre-processed) | static graph | 0.7 | 1.9 | 1.9 | 0.4 | +0.29 | +0.01 | 91 |
| 24 | `max_outdegree_max` (pre-processed) | static graph | 0.7 | 2.5 | 2.8 | 0.4 | -0.11 | +0.04 | 91 |
| 25 | `aspect_risk` | change (aspect risk, scope) | 0.5 | 0.9 | 1.0 | 0.3 | +0.50 | +0.02 | 0 |
| 26 | `failure_rate_last_20` | history | 0.2 | 0.7 | 1.8 | 0.2 | +0.25 | +0.01 | 0 |
| 27 | `static_path` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |

Never used in a split: `static_path`.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.

## rtdrive

Trained on commit `c706b2bb`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 27 columns. SHAP on 38550 rows of the last 300 stored rounds, 573 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 3.0e-14; max |margin - xgboost margin| = 3.72e-06.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| static graph | 16 | 49.0 | 66.0 | 60.0 | 71.3 | +1.80 |
| fixed score (cold start) | 1 | 21.5 | 5.6 | 4.1 | 13.5 | +0.62 |
| history | 5 | 23.4 | 18.4 | 24.2 | 11.5 | +2.75 |
| tags and overlap | 3 | 5.1 | 7.4 | 8.2 | 3.1 | +0.18 |
| change (aspect risk, scope) | 2 | 1.0 | 2.6 | 3.5 | 0.6 | +0.11 |

### All 27 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `paths_median` (pre-processed) | static graph | 3.1 | 4.2 | 2.9 | 12.9 | +0.10 | +0.10 | 78 |
| 2 | `fixed_score` | fixed score (cold start) | 21.5 | 5.6 | 4.1 | 12.1 | +0.82 | +0.62 | 0 |
| 3 | `max_outdegree_min` (pre-processed) | static graph | 15.7 | 7.9 | 6.2 | 10.3 | -0.76 | +0.55 | 78 |
| 4 | `distance_min` (pre-processed) | static graph | 4.5 | 4.2 | 3.8 | 9.5 | -0.61 | +0.17 | 78 |
| 5 | `max_outdegree_median` (pre-processed) | static graph | 1.2 | 4.7 | 3.6 | 8.1 | -0.40 | -0.04 | 78 |
| 6 | `interface_paths_max` (pre-processed) | static graph | 9.5 | 6.0 | 3.9 | 8.0 | +0.28 | +0.40 | 78 |
| 7 | `commits_since_failure` | history | 17.7 | 7.5 | 11.5 | 7.0 | -0.25 | +2.54 | 21 |
| 8 | `paths_max` (pre-processed) | static graph | 1.3 | 6.5 | 4.8 | 4.5 | +0.07 | +0.07 | 78 |
| 9 | `max_outdegree_max` (pre-processed) | static graph | 1.6 | 3.4 | 3.7 | 4.1 | +0.27 | +0.00 | 78 |
| 10 | `failure_rate_last_100` | history | 1.4 | 3.3 | 2.6 | 3.4 | +0.88 | +0.10 | 0 |
| 11 | `tree_size_max` (pre-processed) | static graph | 2.1 | 5.8 | 6.0 | 3.1 | +0.33 | +0.09 | 78 |
| 12 | `tag_change_count` | tags and overlap | 2.3 | 4.8 | 3.8 | 2.0 | -0.41 | +0.12 | 10 |
| 13 | `tree_size_min` (pre-processed) | static graph | 2.5 | 6.5 | 6.8 | 1.8 | -0.46 | +0.06 | 78 |
| 14 | `paths_min` (pre-processed) | static graph | 1.9 | 1.3 | 1.7 | 1.8 | -0.09 | +0.14 | 78 |
| 15 | `distance_median` (pre-processed) | static graph | 0.7 | 3.5 | 2.7 | 1.7 | +0.10 | +0.05 | 78 |
| 16 | `distance_max` (pre-processed) | static graph | 0.5 | 2.6 | 2.6 | 1.4 | +0.25 | +0.02 | 78 |
| 17 | `interface_paths_median` (pre-processed) | static graph | 1.9 | 3.8 | 3.2 | 1.4 | -0.33 | +0.11 | 78 |
| 18 | `interface_paths_min` (pre-processed) | static graph | 1.1 | 2.6 | 3.6 | 1.3 | -0.32 | +0.05 | 78 |
| 19 | `tree_size_median` (pre-processed) | static graph | 1.5 | 3.1 | 4.5 | 1.2 | -0.51 | +0.05 | 78 |
| 20 | `tag_test_count` | tags and overlap | 0.5 | 1.2 | 2.3 | 1.1 | +0.51 | +0.01 | 10 |
| 21 | `relevance` | tags and overlap | 2.3 | 1.4 | 2.1 | 0.9 | +0.84 | +0.05 | 10 |
| 22 | `runs_last_7_days` | history | 1.3 | 4.1 | 4.1 | 0.8 | +0.47 | +0.06 | 0 |
| 23 | `runs_last_28_days` | history | 2.7 | 3.3 | 5.2 | 0.7 | -0.09 | +0.05 | 0 |
| 24 | `aspect_risk` | change (aspect risk, scope) | 0.6 | 2.2 | 1.8 | 0.5 | -0.77 | +0.04 | 0 |
| 25 | `change_scope` | change (aspect risk, scope) | 0.4 | 0.4 | 1.7 | 0.2 | +0.32 | +0.07 | 0 |
| 26 | `failure_rate_last_20` | history | 0.2 | 0.3 | 0.8 | 0.1 | -0.76 | -0.00 | 0 |
| 27 | `static_path` | static graph | 0.0 | 0.0 | 0.1 | 0.0 | -0.33 | +0.00 | 0 |

Never used in a split: none.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.

## All input columns (from the code, 5 December 2026)

One row = one (change, test) pair. 27 columns from 5 December 2026. Read from `src/tsel/modules/features/`.

| # | column | group | meaning |
|---:|---|---|---|
| 1 | `failure_rate_last_20` | history | (failures + 1) / (runs + 2) over the last 20 runs of the test |
| 2 | `failure_rate_last_100` | history | the same over the last 100 runs |
| 3 | `runs_last_7_days` | history | runs of the test in the last 7 days |
| 4 | `runs_last_28_days` | history | runs of the test in the last 28 days |
| 5 | `commits_since_failure` | history | commits on main since the test last failed |
| 6 | `static_path` | static graph | 1 if any changed entity reaches the test |
| 7-9 | `distance_min`, `_median`, `_max` | static graph | shortest path from the changed entity to the test |
| 10-12 | `tree_size_min`, `_median`, `_max` | static graph | entities that depend on the changed entity |
| 13-15 | `max_outdegree_min`, `_median`, `_max` | static graph | largest number of entities used by an entity on a shortest path |
| 16-18 | `paths_min`, `_median`, `_max` | static graph | number of paths (capped at 1e15) |
| 19-21 | `interface_paths_min`, `_median`, `_max` | static graph | the same, 0 if the changed entity is static |
| 22 | `fixed_score` | fixed score | hand-set score from static analysis and tag overlap, 0-1 |
| 23 | `relevance` | tags | cosine overlap of the change's and the test's tags (area, object, platform as one set), 0-1 |
| 24 | `tag_change_count` | tags | number of tags on the change |
| 25 | `tag_test_count` | tags | number of tags on the test |
| 26 | `aspect_risk` | change (LLM) | per change: how many of the 7 risky general aspects it has (half-strength counts 0.5) |
| 27 | `change_scope` | change (computed) | 0 one function, 1 one module, 2 more |

The static graph columns (6 to 21) are empty when no changed entity reaches the test.
