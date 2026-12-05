# Feature importance of the risk models

**Note (4 December 2026):** models trained on the rebuilt histories up to the newest commit (default setup, tags on, no simulated changes), in temporary workspaces `time_cjson` and `time_rtdrive` that are not kept. The script's own check against xgboost does **not** match here (`max |margin - xgboost margin|` about 2); the cause was not looked into, so treat the shares as unverified.

Made by `python tools/feature_importance.py time_cjson time_rtdrive`. gain = how much the splits on a column cut the training loss, cover = how many (hessian-weighted) rows pass through them, weight = number of splits; all as a share of the model total. SHAP % = mean absolute contribution of the column to the log-odds, as a share of the total. corr > 0 means a higher value raises the risk. Failing rows are few: treat small differences as noise, and columns that carry the same information (e.g. `distance_*`, `paths_*`) share their importance among themselves.

Caveats: (1) few failing rows, so the order of columns with small shares is unstable; retraining on the same data with another pre-processing already reorders them. (2) Correlated columns split their importance arbitrarily; read the group totals first. (3) The rows are in the model's own training range. (4) A column that is missing on most rows (`missing %`) matters only for the few rows that have it. (5) Rerun after every `tsel train`; compare models only if they were trained on the same inputs and the same pre-processing.

Rerun from the repository root: `python tools/feature_importance.py ws_cjson ws_rtdrive --out docs/evaluation/feature_importance.md` (`ws_x:0014` picks another model, `--share 0.25` only the last quarter of the stored rounds). New columns are picked up from the model; give them a group in GROUP_RULES at the top of the script, otherwise they appear under "other".

## time_cjson, model 0002

Trained on commit `9f3f7ff0`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 46 columns. SHAP on 46220 rows of the last 301 stored rounds, 377 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 2.7e-14; max |margin - xgboost margin| = 1.93e+00.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| static graph | 16 | 64.5 | 32.8 | 32.6 | 73.8 | +2.79 |
| history | 5 | 24.2 | 43.2 | 43.7 | 11.1 | +0.90 |
| fixed score (cold start) | 1 | 2.7 | 4.4 | 3.3 | 10.8 | +0.07 |
| tags and overlap | 24 | 8.6 | 19.5 | 20.4 | 4.3 | +0.34 |

### Top 15 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `paths_median` (pre-processed) | static graph | 9.2 | 4.2 | 1.9 | 14.5 | -0.71 | +0.42 | 91 |
| 2 | `fixed_score` | fixed score (cold start) | 2.7 | 4.4 | 3.3 | 9.8 | +0.81 | +0.07 | 0 |
| 3 | `tree_size_max` (pre-processed) | static graph | 11.3 | 2.4 | 0.7 | 9.7 | -0.25 | +0.53 | 91 |
| 4 | `tree_size_min` (pre-processed) | static graph | 4.6 | 2.3 | 0.7 | 9.2 | +0.11 | +0.22 | 91 |
| 5 | `interface_paths_median` (pre-processed) | static graph | 0.7 | 3.2 | 2.1 | 8.3 | -0.05 | +0.02 | 91 |
| 6 | `paths_max` (pre-processed) | static graph | 2.1 | 2.6 | 2.8 | 5.7 | -0.45 | +0.04 | 91 |
| 7 | `tree_size_median` (pre-processed) | static graph | 24.8 | 1.8 | 0.6 | 5.5 | -0.12 | +1.13 | 91 |
| 8 | `runs_last_7_days` | history | 5.3 | 15.1 | 11.8 | 4.7 | +0.32 | +0.26 | 0 |
| 9 | `distance_min` (pre-processed) | static graph | 1.3 | 2.6 | 4.4 | 4.6 | -0.20 | +0.02 | 91 |
| 10 | `interface_paths_max` (pre-processed) | static graph | 2.4 | 1.8 | 1.0 | 4.5 | +0.29 | +0.12 | 91 |
| 11 | `runs_last_28_days` | history | 4.6 | 10.1 | 10.9 | 3.6 | +0.12 | +0.29 | 0 |
| 12 | `commits_since_failure` | history | 12.8 | 14.5 | 15.3 | 3.5 | -0.42 | +0.36 | 28 |
| 13 | `tag_test_count` | tags and overlap | 1.9 | 3.7 | 3.8 | 2.6 | +0.55 | +0.07 | 1 |
| 14 | `distance_median` (pre-processed) | static graph | 0.9 | 2.5 | 1.8 | 2.5 | +0.10 | +0.02 | 91 |
| 15 | `failure_rate_last_100` | history | 1.2 | 3.2 | 4.3 | 2.3 | +0.80 | -0.02 | 0 |

### Bottom 15 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 32 | `tag_matches` | tags and overlap | 0.1 | 0.3 | 0.5 | 0.1 | +0.31 | +0.00 | 1 |
| 33 | `tag_change_covered` | tags and overlap | 0.0 | 0.0 | 0.4 | 0.0 | +0.14 | -0.00 | 1 |
| 34 | `tag_main_matches` | tags and overlap | 0.0 | 0.2 | 0.2 | 0.0 | -0.55 | +0.00 | 1 |
| 35 | `tag_group_item_values` | tags and overlap | 0.0 | 0.4 | 0.2 | 0.0 | +0.61 | +0.00 | 1 |
| 36 | `tag_group_copy_and_compare` | tags and overlap | 0.0 | 0.0 | 0.1 | 0.0 | -0.85 | +0.00 | 1 |
| 37 | `tag_group_merge_patch_and_sort` | tags and overlap | 0.0 | 0.2 | 0.1 | 0.0 | +0.98 | +0.00 | 1 |
| 38 | `static_path` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |
| 39 | `tag_group_access_and_change` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 40 | `tag_group_creating_items` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 41 | `tag_group_json_patch` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 42 | `tag_group_json_pointer` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 43 | `tag_group_minify_and_memory` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 44 | `tag_category_general` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 45 | `tag_category_object` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 46 | `tag_category_platform` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |

Never used in a split: `static_path`, `tag_group_access_and_change`, `tag_group_creating_items`, `tag_group_json_patch`, `tag_group_json_pointer`, `tag_group_minify_and_memory`, `tag_category_general`, `tag_category_object`, `tag_category_platform`.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.

## time_rtdrive, model 0002

Trained on commit `c706b2bb`, pre-processing `commit_log_zscore`, 100 trees in 1 stage(s), 48 columns. SHAP on 38680 rows of the last 301 stored rounds, 573 of them failing (rows are in the model's training range, so this describes the model, not unseen data).
Checks: SHAP + expected value equals the margin within 1.6e-14; max |margin - xgboost margin| = 2.05e+00.

### By input group (share of the total, %)

| group | columns | gain | cover | weight (splits) | mean abs SHAP | mean SHAP on failing rows |
|---|---:|---:|---:|---:|---:|---:|
| static graph | 16 | 69.1 | 59.7 | 56.4 | 81.9 | +2.19 |
| history | 5 | 23.6 | 21.2 | 24.6 | 12.2 | +2.48 |
| fixed score (cold start) | 1 | 1.5 | 2.5 | 3.1 | 3.1 | +0.06 |
| tags and overlap | 26 | 5.7 | 16.6 | 15.8 | 2.8 | +0.31 |

### Top 15 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `max_outdegree_min` (pre-processed) | static graph | 15.9 | 7.8 | 6.3 | 15.7 | -0.75 | +0.49 | 78 |
| 2 | `distance_min` (pre-processed) | static graph | 8.6 | 5.3 | 3.4 | 13.3 | -0.56 | +0.35 | 78 |
| 3 | `interface_paths_max` (pre-processed) | static graph | 7.6 | 7.4 | 4.0 | 13.2 | +0.18 | +0.27 | 78 |
| 4 | `paths_median` (pre-processed) | static graph | 2.0 | 3.9 | 2.7 | 12.4 | -0.09 | +0.04 | 78 |
| 5 | `max_outdegree_median` (pre-processed) | static graph | 1.4 | 5.0 | 4.0 | 9.3 | -0.17 | -0.02 | 78 |
| 6 | `commits_since_failure` | history | 17.5 | 6.3 | 10.0 | 6.8 | -0.24 | +2.29 | 21 |
| 7 | `interface_paths_min` (pre-processed) | static graph | 1.3 | 2.3 | 3.9 | 4.2 | -0.66 | +0.00 | 78 |
| 8 | `failure_rate_last_100` | history | 1.3 | 3.1 | 2.6 | 3.4 | +0.86 | +0.07 | 0 |
| 9 | `fixed_score` | fixed score (cold start) | 1.5 | 2.5 | 3.1 | 2.8 | +0.67 | +0.06 | 0 |
| 10 | `tag_change_count` | tags and overlap | 1.5 | 6.0 | 5.3 | 1.9 | -0.68 | +0.14 | 1 |
| 11 | `paths_min` (pre-processed) | static graph | 1.6 | 3.1 | 2.1 | 1.9 | +0.21 | +0.13 | 78 |
| 12 | `interface_paths_median` (pre-processed) | static graph | 1.5 | 1.9 | 2.1 | 1.8 | -0.10 | +0.07 | 78 |
| 13 | `tree_size_median` (pre-processed) | static graph | 1.3 | 3.0 | 4.2 | 1.6 | -0.48 | +0.02 | 78 |
| 14 | `distance_median` (pre-processed) | static graph | 20.1 | 0.7 | 2.2 | 1.6 | -0.03 | +0.56 | 78 |
| 15 | `max_outdegree_max` (pre-processed) | static graph | 2.0 | 3.5 | 4.2 | 1.4 | +0.26 | +0.03 | 78 |

### Bottom 15 columns, by SHAP

| # | column | group | gain % | cover % | weight % | SHAP % | corr(value, SHAP) | mean SHAP on failing rows | missing % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 34 | `tag_group_gpio` | tags and overlap | 0.0 | 0.5 | 0.2 | 0.0 | +0.89 | -0.00 | 1 |
| 35 | `tag_group_pit_timer` | tags and overlap | 0.0 | 0.5 | 0.2 | 0.0 | +0.90 | +0.00 | 1 |
| 36 | `tag_matches` | tags and overlap | 0.0 | 0.0 | 0.1 | 0.0 | +0.15 | +0.00 | 1 |
| 37 | `tag_main_matches` | tags and overlap | 0.0 | 0.0 | 0.2 | 0.0 | +0.19 | -0.00 | 1 |
| 38 | `static_path` | static graph | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 0 |
| 39 | `tag_group_adc` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 40 | `tag_group_aspects` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 41 | `tag_group_audio_processing` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 42 | `tag_group_dma` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 43 | `tag_group_interrupts_and_registers` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 44 | `tag_group_motor_control` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 45 | `tag_group_pwm` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 46 | `tag_category_general` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 47 | `tag_category_object` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |
| 48 | `tag_category_platform` | tags and overlap | 0.0 | 0.0 | 0.0 | 0.0 | n/a | +0.00 | 1 |

Never used in a split: `static_path`, `tag_group_adc`, `tag_group_aspects`, `tag_group_audio_processing`, `tag_group_dma`, `tag_group_interrupts_and_registers`, `tag_group_motor_control`, `tag_group_pwm`, `tag_category_general`, `tag_category_object`, `tag_category_platform`.
Constant on the evaluation rows: none.
Always missing on the evaluation rows: none.

## All input columns (from the code, 5 December 2026)

One row = one (change, test) pair. 27 columns from 5 December 2026 (the importance tables above are of the earlier models with 46 on cJSON and 48 on rtdrive, which had 8 overlap-part, group and category tag columns instead of 23 to 27). Read from `src/tsel/modules/features/`.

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
