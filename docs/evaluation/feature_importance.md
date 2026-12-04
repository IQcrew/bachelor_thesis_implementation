# Feature importance of the risk models

Made by `python tools/feature_importance.py ws_cjson ws_rtdrive ws_timing_cjson:0014 ws_timing_cjson:0015 ws_timing_rtdrive:0006 ws_timing_rtdrive:0007`. gain = how much the splits on a column cut the training loss, cover = how many (hessian-weighted) rows pass through them, weight = number of splits; all as a share of the model total. SHAP % = mean absolute contribution of the column to the log-odds, as a share of the total. corr > 0 means a higher value raises the risk. Failing rows are few: treat small differences as noise, and columns that carry the same information (e.g. `distance_*`, `paths_*`) share their importance among themselves.

Caveats: (1) few failing rows, so the order of columns with small shares is unstable; retraining on the same data with another pre-processing already reorders them. (2) Correlated columns split their importance arbitrarily; read the group totals first. (3) The rows are in the model's own training range. (4) A column that is missing on most rows (`missing %`) matters only for the few rows that have it. (5) Rerun after every `tsel train`; compare models only if they were trained on the same inputs and the same pre-processing.

Rerun from the repository root: `python tools/feature_importance.py ws_cjson ws_rtdrive --out docs/evaluation/feature_importance.md` (`ws_x:0014` picks another model, `--share 0.25` only the last quarter of the stored rounds). New columns are picked up from the model; give them a group in GROUP_RULES at the top of the script, otherwise they appear under "other".

## ws_cjson

No model to analyse: no trained model (state.json current_model is empty): run `tsel train` first.

## ws_rtdrive

No model to analyse: no trained model (state.json current_model is empty): run `tsel train` first.

## ws_timing_cjson, model 0014

Trained on commit `a29814f2`, pre-processing `none`, 100 trees in 1 stage(s), 23 columns. SHAP on 33178 rows of the last 278 stored rounds, 20 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 1.1e-14; xgboost not installed here, margins not cross-checked.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| history | 5 | 77.5 | 42.9 | 38.6 | 50.5 | +7.43 |
| static graph | 16 | 22.5 | 57.1 | 61.4 | 49.5 | +1.74 |
| tags and overlap | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |
| fixed score (cold start) | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |

### All 23 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `commits_since_failure` | history | 43.8 | 19.8 | 16.8 | 33.2 | -0.53 | +4.65 | 99 |
| 2 | `runs_last_7_days` | history | 4.0 | 7.9 | 6.6 | 8.7 | +0.75 | +0.55 | 0 |
| 3 | `distance_min` | static graph | 5.9 | 7.7 | 6.6 | 7.7 | -0.83 | +0.30 | 92 |
| 4 | `interface_paths_median` | static graph | 1.2 | 3.7 | 3.6 | 6.6 | -0.29 | +0.09 | 92 |
| 5 | `failure_rate_last_20` | history | 17.2 | 4.8 | 2.0 | 6.5 | +0.83 | +1.42 | 1 |
| 6 | `distance_max` | static graph | 2.7 | 5.7 | 4.1 | 5.3 | +0.82 | +0.28 | 92 |
| 7 | `max_outdegree_max` | static graph | 1.2 | 6.1 | 7.6 | 5.0 | -0.40 | +0.05 | 92 |
| 8 | `tree_size_max` | static graph | 3.9 | 8.6 | 9.6 | 4.7 | +0.63 | +0.29 | 92 |
| 9 | `failure_rate_last_100` | history | 9.5 | 6.3 | 8.1 | 4.3 | -0.76 | +0.58 | 1 |
| 10 | `max_outdegree_min` | static graph | 4.9 | 14.3 | 14.2 | 4.0 | +0.83 | +0.66 | 92 |
| 11 | `runs_last_28_days` | history | 3.0 | 4.1 | 5.1 | 3.6 | +0.13 | +0.24 | 0 |
| 12 | `tree_size_median` | static graph | 1.4 | 3.6 | 3.8 | 2.5 | +0.37 | +0.11 | 92 |
| 13 | `max_outdegree_median` | static graph | 0.2 | 1.8 | 3.8 | 2.1 | -0.82 | -0.05 | 92 |
| 14 | `tree_size_min` | static graph | 0.3 | 1.7 | 2.3 | 1.8 | +0.43 | +0.01 | 92 |
| 15 | `distance_median` | static graph | 0.1 | 1.2 | 1.8 | 1.6 | -0.88 | -0.02 | 92 |
| 16 | `paths_max` | static graph | 0.2 | 1.0 | 1.5 | 1.2 | +0.21 | +0.02 | 92 |
| 17 | `interface_paths_max` | static graph | 0.0 | 0.8 | 1.3 | 0.7 | -0.37 | -0.01 | 92 |
| 18 | `static_path` | static graph | 0.4 | 0.6 | 1.3 | 0.5 | -0.99 | +0.02 | 0 |
| 19 | `paths_min` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 92 |
| 20 | `paths_median` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 92 |
| 21 | `interface_paths_min` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 92 |
| 22 | `relevance` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 100 |
| 23 | `fixed_score` | fixed score (cold start) | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |

Never used in a split: `paths_min`, `paths_median`, `interface_paths_min`, `relevance`, `fixed_score`.
Constant on the evaluation rows: `relevance`.
Always missing on the evaluation rows: none.

## ws_timing_cjson, model 0015

Trained on commit `a29814f2`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 23 columns. SHAP on 33178 rows of the last 278 stored rounds, 20 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 1.8e-14; xgboost not installed here, margins not cross-checked.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| history | 5 | 74.8 | 47.4 | 43.5 | 55.0 | +7.41 |
| static graph | 16 | 25.2 | 52.6 | 56.5 | 45.0 | +1.52 |
| tags and overlap | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |
| fixed score (cold start) | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |

### All 23 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `commits_since_failure` | history | 43.6 | 23.4 | 22.7 | 36.3 | -0.55 | +4.64 | 99 |
| 2 | `runs_last_7_days` | history | 3.9 | 11.1 | 8.4 | 10.6 | +0.75 | +0.61 | 0 |
| 3 | `failure_rate_last_20` | history | 17.2 | 5.3 | 2.7 | 6.9 | +0.83 | +1.49 | 1 |
| 4 | `distance_min` (pre-processed) | static graph | 6.9 | 9.8 | 7.8 | 6.0 | -0.85 | +0.49 | 92 |
| 5 | `interface_paths_median` (pre-processed) | static graph | 5.7 | 8.4 | 7.0 | 5.7 | -0.56 | +0.38 | 92 |
| 6 | `max_outdegree_max` (pre-processed) | static graph | 1.3 | 7.6 | 9.2 | 5.2 | +0.50 | +0.00 | 92 |
| 7 | `paths_min` (pre-processed) | static graph | 3.6 | 5.0 | 4.9 | 4.8 | +0.44 | +0.24 | 92 |
| 8 | `max_outdegree_min` (pre-processed) | static graph | 1.4 | 3.2 | 3.8 | 4.3 | -0.61 | +0.03 | 92 |
| 9 | `max_outdegree_median` (pre-processed) | static graph | 0.9 | 6.4 | 8.6 | 4.2 | -0.22 | +0.05 | 92 |
| 10 | `paths_max` (pre-processed) | static graph | 0.6 | 4.1 | 4.3 | 3.5 | +0.67 | +0.12 | 92 |
| 11 | `failure_rate_last_100` | history | 7.3 | 3.7 | 4.3 | 3.2 | -0.86 | +0.46 | 1 |
| 12 | `runs_last_28_days` | history | 2.8 | 4.0 | 5.4 | 2.8 | +0.16 | +0.21 | 0 |
| 13 | `tree_size_min` (pre-processed) | static graph | 0.6 | 2.0 | 3.0 | 2.0 | +0.51 | -0.01 | 92 |
| 14 | `interface_paths_max` (pre-processed) | static graph | 0.4 | 1.9 | 3.2 | 1.4 | -0.47 | -0.02 | 92 |
| 15 | `tree_size_max` (pre-processed) | static graph | 1.3 | 0.7 | 0.8 | 1.1 | -0.43 | +0.07 | 92 |
| 16 | `paths_median` (pre-processed) | static graph | 1.1 | 1.3 | 0.8 | 0.8 | -0.44 | +0.08 | 92 |
| 17 | `distance_median` (pre-processed) | static graph | 1.0 | 0.8 | 0.3 | 0.5 | -0.74 | +0.09 | 92 |
| 18 | `distance_max` (pre-processed) | static graph | 0.0 | 0.4 | 0.8 | 0.4 | -0.69 | -0.00 | 92 |
| 19 | `tree_size_median` (pre-processed) | static graph | 0.0 | 0.6 | 1.4 | 0.3 | +0.29 | +0.00 | 92 |
| 20 | `static_path` | static graph | 0.2 | 0.3 | 0.5 | 0.2 | -0.98 | +0.01 | 0 |
| 21 | `interface_paths_min` (pre-processed) | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 92 |
| 22 | `relevance` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 100 |
| 23 | `fixed_score` | fixed score (cold start) | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |

Never used in a split: `interface_paths_min`, `relevance`, `fixed_score`.
Constant on the evaluation rows: `relevance`.
Always missing on the evaluation rows: none.

## ws_timing_rtdrive, model 0006

Trained on commit `e6f5a20a`, pre-processing `none (stored before the setting existed)`, 100 trees in 1 stage(s), 23 columns. SHAP on 7495 rows of the last 116 stored rounds, 69 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 1.9e-14; xgboost not installed here, margins not cross-checked.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| history | 5 | 66.3 | 49.6 | 41.7 | 62.3 | +6.10 |
| static graph | 16 | 33.7 | 50.4 | 58.3 | 37.7 | +1.35 |
| tags and overlap | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |
| fixed score (cold start) | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |

### All 23 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `runs_last_28_days` | history | 13.1 | 16.5 | 9.6 | 28.1 | -0.88 | +1.15 | 0 |
| 2 | `commits_since_failure` | history | 47.9 | 14.9 | 8.8 | 15.3 | -0.29 | +4.65 | 83 |
| 3 | `failure_rate_last_20` | history | 4.3 | 13.3 | 13.8 | 12.4 | +0.64 | +0.23 | 2 |
| 4 | `max_outdegree_max` | static graph | 2.6 | 10.0 | 10.9 | 8.1 | -0.44 | +0.18 | 91 |
| 5 | `tree_size_max` | static graph | 16.3 | 10.3 | 11.6 | 6.9 | -0.16 | +0.61 | 91 |
| 6 | `tree_size_median` | static graph | 9.6 | 9.8 | 9.8 | 5.9 | -0.70 | +0.48 | 91 |
| 7 | `interface_paths_max` | static graph | 0.6 | 3.5 | 2.6 | 3.5 | -0.49 | -0.04 | 91 |
| 8 | `max_outdegree_median` | static graph | 0.8 | 2.7 | 4.2 | 3.1 | +0.05 | -0.06 | 91 |
| 9 | `runs_last_7_days` | history | 0.7 | 3.4 | 6.4 | 3.0 | +0.53 | +0.03 | 0 |
| 10 | `failure_rate_last_100` | history | 0.4 | 1.6 | 3.0 | 2.2 | +0.62 | +0.04 | 2 |
| 11 | `paths_median` | static graph | 0.5 | 2.9 | 2.1 | 1.9 | +0.47 | +0.10 | 91 |
| 12 | `tree_size_min` | static graph | 1.2 | 3.7 | 4.7 | 1.7 | -0.05 | -0.02 | 91 |
| 13 | `distance_median` | static graph | 0.4 | 2.3 | 2.6 | 1.6 | -0.51 | +0.10 | 91 |
| 14 | `max_outdegree_min` | static graph | 0.1 | 0.5 | 1.6 | 1.4 | -0.15 | -0.02 | 91 |
| 15 | `interface_paths_min` | static graph | 0.3 | 0.7 | 0.6 | 1.3 | -0.25 | -0.01 | 91 |
| 16 | `interface_paths_median` | static graph | 0.7 | 1.6 | 3.5 | 1.2 | -0.16 | +0.02 | 91 |
| 17 | `paths_max` | static graph | 0.3 | 1.4 | 1.9 | 1.1 | -0.47 | -0.03 | 91 |
| 18 | `distance_max` | static graph | 0.2 | 0.3 | 1.1 | 0.6 | +0.80 | +0.02 | 91 |
| 19 | `distance_min` | static graph | 0.2 | 0.7 | 1.0 | 0.3 | -0.54 | +0.02 | 91 |
| 20 | `paths_min` | static graph | 0.1 | 0.1 | 0.2 | 0.1 | +0.42 | +0.00 | 91 |
| 21 | `static_path` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |
| 22 | `relevance` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 98 |
| 23 | `fixed_score` | fixed score (cold start) | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |

Never used in a split: `static_path`, `relevance`, `fixed_score`.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.

## ws_timing_rtdrive, model 0007

Trained on commit `e6f5a20a`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 23 columns. SHAP on 7495 rows of the last 116 stored rounds, 69 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 9.8e-15; xgboost not installed here, margins not cross-checked.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| history | 5 | 66.0 | 38.8 | 33.8 | 52.7 | +5.84 |
| static graph | 16 | 33.6 | 57.7 | 62.1 | 40.5 | +1.07 |
| fixed score (cold start) | 1 | 0.3 | 3.4 | 4.2 | 6.8 | +0.21 |
| tags and overlap | 1 | 0.0 | 0.0 | 0.0 | 0.0 | +0.00 |

### All 23 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `runs_last_28_days` | history | 13.0 | 15.3 | 10.8 | 22.6 | -0.86 | +1.06 | 0 |
| 2 | `commits_since_failure` | history | 49.0 | 15.3 | 11.0 | 18.4 | -0.29 | +4.55 | 83 |
| 3 | `failure_rate_last_20` | history | 2.9 | 7.6 | 10.5 | 11.9 | +0.70 | +0.18 | 2 |
| 4 | `paths_max` (pre-processed) | static graph | 7.5 | 10.7 | 8.5 | 10.7 | +0.11 | +0.21 | 91 |
| 5 | `distance_median` (pre-processed) | static graph | 0.9 | 5.0 | 6.5 | 7.5 | -0.22 | -0.09 | 91 |
| 6 | `fixed_score` | fixed score (cold start) | 0.3 | 3.4 | 4.2 | 6.2 | -0.89 | +0.21 | 0 |
| 7 | `max_outdegree_min` (pre-processed) | static graph | 10.8 | 7.7 | 8.1 | 6.1 | -0.29 | +0.42 | 91 |
| 8 | `tree_size_median` (pre-processed) | static graph | 2.8 | 6.1 | 6.1 | 5.8 | +0.72 | -0.02 | 91 |
| 9 | `max_outdegree_median` (pre-processed) | static graph | 1.0 | 8.1 | 8.3 | 4.2 | +0.20 | +0.12 | 91 |
| 10 | `distance_min` (pre-processed) | static graph | 1.7 | 7.0 | 7.8 | 2.7 | -0.33 | +0.05 | 91 |
| 11 | `max_outdegree_max` (pre-processed) | static graph | 0.2 | 1.5 | 2.5 | 1.2 | -0.30 | -0.02 | 91 |
| 12 | `tree_size_min` (pre-processed) | static graph | 6.8 | 5.1 | 5.6 | 0.5 | -0.36 | +0.22 | 91 |
| 13 | `distance_max` (pre-processed) | static graph | 0.3 | 2.5 | 2.3 | 0.5 | +0.36 | +0.04 | 91 |
| 14 | `interface_paths_median` (pre-processed) | static graph | 0.7 | 2.6 | 2.9 | 0.4 | -0.58 | +0.09 | 91 |
| 15 | `failure_rate_last_100` | history | 1.0 | 0.1 | 0.4 | 0.3 | -0.00 | +0.04 | 2 |
| 16 | `runs_last_7_days` | history | 0.1 | 0.7 | 1.1 | 0.3 | +0.65 | +0.01 | 0 |
| 17 | `paths_min` (pre-processed) | static graph | 0.6 | 0.6 | 2.2 | 0.2 | -0.24 | +0.02 | 91 |
| 18 | `static_path` | static graph | 0.0 | 0.1 | 0.4 | 0.2 | +0.94 | +0.00 | 0 |
| 19 | `interface_paths_max` (pre-processed) | static graph | 0.3 | 0.7 | 0.2 | 0.2 | +0.48 | +0.04 | 91 |
| 20 | `interface_paths_min` (pre-processed) | static graph | 0.1 | 0.2 | 0.7 | 0.1 | +0.53 | +0.00 | 91 |
| 21 | `tree_size_max` (pre-processed) | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 91 |
| 22 | `paths_median` (pre-processed) | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 91 |
| 23 | `relevance` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 98 |

Never used in a split: `tree_size_max`, `paths_median`, `relevance`.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.
