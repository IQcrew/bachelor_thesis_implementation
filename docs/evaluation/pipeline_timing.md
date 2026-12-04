# Pipeline timing: one `tsel select` per project

Measured on 2026-12-03 with the CPU model server. Seconds of wall-clock time. **Since then** the model server runs on the GPU by default (`scripts/start_llm.ps1`) and `import xgboost` hides scikit-learn; neither is in the numbers below, which are to be measured again.

## Result

| Step | rtdrive cold | rtdrive warm | cJSON cold | cJSON warm |
| --- | ---: | ---: | ---: | ---: |
| Python start and imports | 6.97 | 5.27 | 5.72 | 5.30 |
| Setting up the modules | 0.25 | 0.15 | 0.15 | 0.17 |
| Change detection (commit, diff, changed functions) | 0.40 | 0.35 | 0.52 | 0.48 |
| Reading source files at base and head (git) | 0.48 | 0.29 | 0.33 | 0.33 |
| Parsing and test discovery | 0.80 | 0.11 | 0.49 | 0.12 |
| Dependency graph build | 0.02 | 0.01 | 0.01 | 0.01 |
| Loading test catalog and tag list | 0.15 | 0.08 | 0.11 | 0.11 |
| Tagging call: new test (language model) | 78.12 | <0.01 | <0.01 | <0.01 |
| Tagging call: the change (language model) | 72.45 | 0.01 | 59.22 | 0.01 |
| Loading past runs and commit list | 0.53 | 0.23 | 0.87 | 0.83 |
| History features | 0.02 | 0.01 | 0.05 | 0.06 |
| Graph features | 0.01 | <0.01 | <0.01 | <0.01 |
| Relevance | <0.01 | <0.01 | <0.01 | <0.01 |
| Fixed score | <0.01 | <0.01 | <0.01 | <0.01 |
| Input pre-processing (z-score) | <0.01 | <0.01 | <0.01 | <0.01 |
| Model loading and scoring | 0.30 | 0.14 | 0.19 | 0.15 |
| Durations, change gate, campaign builder | <0.01 | <0.01 | 0.01 | 0.01 |
| Saving the round | 0.01 | 0.01 | 0.01 | 0.01 |
| Snapshot writing | 0.27 | 0.16 | 0.26 | 0.23 |
| Other | 0.01 | 0.01 | 0.01 | 0.01 |
| **Total** | **160.8** | **6.8** | **68.0** | **7.8** |

Rounded rows may not add up exactly to the total.

- **The language model dominates a cold run:** 150.6 of 160.8 s on rtdrive (94 %) and 59.2 of 68.0 s on cJSON (87 %). One call takes 59 to 78 s here. The llama.cpp build is CPU only, so the laptop's GPU is not used. Almost all of a call is reading the prompt (3000 to 3900 tokens at about 50 tokens per second, much of it the tag list); writing the answer takes 5 to 11 s.
- **rtdrive makes two calls** because its pull request adds one test that is not in the catalog (that test is tagged) and the change itself is tagged. cJSON needs only the change call. A test added by a pull request is not stored in the catalog by `select`; it is answered from the cache next time.
- **Imports dominate a warm run:** 5.3 of 6.8 s on rtdrive and 5.3 of 7.8 s on cJSON. A separate check showed `import xgboost` taking 4.6 s, of which 3.2 s is scikit-learn (which pulls in pandas), loaded by xgboost on its own.
- **Everything the tool computes itself is small:** 1.5 to 2.5 s when warm, mostly git calls, loading past runs (cJSON: 33 000 runs, 0.7 s), snapshot writing and the first model prediction. Feature computation, graph build, fixed score and campaign builder are each well under 0.1 s.

A second rtdrive run as a typical new pull request (base files and tags cached, changed files and the change unseen) took 170.1 s, with the same two model calls (88 and 74 s).

## What was run

| | rtdrive | cJSON |
| --- | --- | --- |
| Pull request (commit against its parent) | `c879438565` motor: add software over-current trip (3 files) | `5cc0e39f42` add depth check in cJSON_Print (`cJSON.c`) |
| Tests at head | 128 | 162 |
| Past runs / rounds in the workspace | 7367 / 115 | 33016 / 277 |
| Budget (20 % of the base suite time) | 0.002 s | 0.012 s |
| Selected | 7 tests | 0 tests |
| Cold runs / warm runs | 1 / 2 (mean) | 1 / 2 (mean) |
| Run folder, cold | `ws_timing_rtdrive/intermediates/20261203T211653.247080Z-select` | `ws_timing_cjson/intermediates/20261203T212304.975455Z-select` |
| Run folder, warm | `.../20261203T212229.926843Z-select` | `.../20261203T212412.613024Z-select` |

- **Cold:** empty cache of parsed files and of tag answers, freshly started model server. The test catalog and the model already exist. Operating system file caches were not cleared.
- **Warm:** the same command again, so parsed files and tag answers come from the cache.
- **Setting:** `input_transform = "commit_log_zscore"` (the new default), with a model retrained under it. A run with `"none"` was not made; the pre-processing step itself is below 0.01 s.
- **Machine:** i5-13500H, 16 GB RAM (under 1 GB free), model Qwen3.5-4B Q4_K_M on llama.cpp b12774, 12 threads. Working tree of that evening, with uncommitted changes.
- **Method:** a script outside the repository wrapped the module methods with timers and called the real command line. No tool code was changed. Server start (3 to 4 s) is not in the totals.

## Limits

- One pull request per project and one cold run each, so treat the figures as indicative, not as averages.
- The timing workspaces were prepared by replaying the history up to the base commit with the tagger off. The catalog tests were then given three placeholder tags. Relevance values and the selected tests are therefore **not** meaningful; only the times are.
- **Not in the table:** tagging the whole catalog once (`add-tests` on a new project). At about 80 s per test this would be roughly 3 hours for rtdrive and 3.5 hours for cJSON. This is an estimate, not a measurement.
