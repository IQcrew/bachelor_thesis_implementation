# What the LLM part contributes: ablation (5 December 2026)

Setup as in [comparison.md](comparison.md): same histories, held-out commits, blocks, budgets and stored tags; no model server was asked. "full" gives the stored numbers again (68 of 68 checked cells equal in failures and failing commits caught).

| variant | model inputs | fixed score | "no functional change" gate |
|---|---:|---|---|
| full | 27 | static and relevance | static analysis and LLM flag |
| no LLM | 23: without `relevance`, `tag_change_count`, `tag_test_count`, `aspect_risk` | static only | static analysis only |
| no relevance | 26: without `relevance` | static only | static analysis and LLM flag |

- "X % time", "10 % tests": the first part of each change's order (model: without simulated changes; risk / duration for time, risk for count), no thresholds.
- "budget X %": the campaign builder with that time budget per change (template settings, overhead 0.5 s). 1 % was not in the earlier tables.

## Failures caught, by the order of the tests

{RANKED}

## Failures caught, time budget per change

{BUDGET}

## Failing commits caught (at least one of its failures)

{COMMITS}

## Training noise: 5 seeds, mean (min-max)

XGBoost as configured has no random part, so a seed alone changes nothing. These models use `subsample` and `colsample_bytree` 0.8; they are not the evaluated default.

{SEEDS_RANKED}

{SEEDS_BUDGET}

## Differences against noise (failures caught)

Cell: difference of the default model [95 % bootstrap interval over failing commits]; mean (range) of the five paired seed differences. **Bold** = above noise: the interval excludes 0 and, for the model, all five seeds agree in sign. Neighbouring commits are not independent, so the intervals are rather too narrow.

{DIFF_RANKED}

{DIFF_BUDGET}

Model, full against no LLM: no cell of the two tables above is above noise (0 of 36); the same for full against no relevance.

## Cold start: little history

History cut by training on the first 10 % or 20 % of the commits and measuring the 20 % of commits that follow. Model cells: default (range of 5 seeds).

{COLD}

## For the thesis

With a recorded failure history, the LLM tags did not measurably improve test selection on these two examples. Across the rolling and single splits of rtdrive and cJSON, no difference in failures caught between the full model and the model without any tag input was above training noise; in the first 1 to 20 % of suite time the two differ by at most 7 failures (of 700), and in failing commits caught by at most 2; under time budgets of 1 to 20 % the differences go both ways (-13 to +7 failures). The one recurring effect is in the order by test count: in the first 10 % of tests the full model caught 3 to 10 more failures (486 against 479, 363 against 355, 222 against 219, 150 against 140), with the same direction on average over the seeds, but never clearly enough over commits; on cJSON removing only the relevance score keeps this gain, so it comes from the other tag-derived inputs. With little history the picture is the same, apart from single cells (cJSON, 20 % cold start, by test count: 123 against 111). In the fixed score, which replaces the model before there are enough failures, the relevance part helped in a few cases (cJSON rolling, 10 % of tests: 324 against 298) but lowered the failures caught under several time budgets (rtdrive rolling, 20 %: 478 against 494). The LLM's "no functional change" flag kept 14 held-out cJSON commits (rolling) running that static analysis alone would have skipped; they hold 2 failures. The cost is a local model server, one LLM call per change (about 2 s on the GPU, see [pipeline_timing.md](../pipeline_timing.md)), one per new test and a tag set written once per project. On this evidence the LLM part should be presented as optional, not as a source of the tool's results.

## Limits

- Almost all failures are generated, in two small projects whose tests take microseconds to milliseconds. The result says nothing certain about real failures or other projects.
- The stored tags are those of 4 December (tagger before the later changes); better tags could give another result. Their quality: [llm_tag_audit.md](llm_tag_audit.md).
- Budget results at 1 and 10 % are unstable on cJSON single (seeds 155 to 197 of 259), so single cells there should not be read alone.
- The cold-start cells are many and one or two can pass the noise test by chance.

## Reproduce

`tools/ablation_llm.py <eval folder> <project>`, then `tools/ablation_report.py <eval folder>`. The eval folder holds the prepared samples and stored answers of the 5 December run (not in the repository) and workspaces with `default_model = ""`.
