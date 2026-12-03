# Evaluation of tsel: analysis and comparisons (3 December 2026)

Measured with the input pre-processing off (`input_transform = "none"`). It is now on by default; see [preprocessing.md](preprocessing.md).

## How to read the tables

A cell is **newly failing caught + repeated failures caught / tests run per change**. "Newly failing" means the test did not fail the last time it ran; "repeated" means it did. The column header gives how many of each there were to catch, as (new + repeated). So "6 + 8 / 5.8" under (7 + 10) is 6 of 7 new and 8 of 10 repeated, with 5.8 tests per change.

- **single**: train on the older commits, measure on the newest (rtdrive 20 %, cJSON 30 %).
- **rolling**: the last 80 % in consecutive blocks (rtdrive 8, cJSON 9), each model trained only on the commits before its block, results pooled.
- Budget: 20 % of the median full-suite time unless the table says otherwise.
- The language model was off, so the relevance input is missing everywhere.
- "model" and the setting tables use the **old settings** (no simulated failures, `min_failures` 0, `theta_lo` 0.01).
- The **proposed settings** (25 % simulated failures at half weight, `min_failures` 10, `theta_lo` 0.001) are now in `tsel train` and the workspace template; the section "Union and settings together" measures them.
- Tables of what a fraction of the tests catches (precision, recall, accuracy): [fractions.md](fractions.md).

## What each result rests on

| Run | Failures measured | Failing commits | Real failures the model could learn from |
|---|---|---|---|
| rtdrive single | 17 (7 new) | 9 | 56 |
| rtdrive rolling | 62 (23 new) | 35 | 11 in the first block, growing with each block |
| cJSON single | 1 (1 new) | 1 | 19 |
| cJSON rolling | 20 (6 new) | 8 | **none for 19 of the 20 failures** |

- cJSON single shows nothing: one failure.
- cJSON's failures sit in a few commits (181 to 186, 192, 208 of 282). The model that met 19 of them had never seen a real failure. A block is also not retrained inside itself, which the real tool would do after every merge.
- One of cJSON's failing tests takes 9.3 ms, more than the 20 % budget. It accounts for 7 of the 20 failures, so no method with that budget can catch them. This is why the three simple baselines all stop at 13 of 20.
- rtdrive rolling is the only run with enough failures to compare settings. Even there, a difference of one or two failures is noise: nothing was repeated with other seeds, except the random baseline and exploration.

## Union and settings together

"+ static reach" runs the tests the dependency graph reaches in addition to the model's choice. "within the budget" takes the reached tests first, as far as they fit, and gives the model the rest of the time.

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| today | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| min_failures 10 and theta_lo 0.001, no simulated | 7 + 8 / 7.5 | 19 + 37 / 7.1 | 1 + 0 / 3.1 | 5 + 0 / 4.8 |
| simulated 25 % | 6 + 8 / 4.5 | 20 + 37 / 3.8 | 1 + 0 / 8.2 | 4 + 2 / 5.5 |
| simulated, min_failures 10 | 6 + 8 / 4.5 | 20 + 37 / 3.8 | 1 + 0 / 8.2 | 5 + 2 / 7.2 |
| simulated, theta_lo 0.001 | 7 + 8 / 5.7 | 22 + 37 / 5.6 | 1 + 0 / 8.9 | 4 + 2 / 7.7 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 7 + 8 / 5.7 | 22 + 37 / 5.6 | 1 + 0 / 8.9 | 5 + 2 / 8.1 |
| today + static reach | 7 + 9 / 8.6 | 23 + 38 / 7.7 | 1 + 0 / 9.9 | 6 + 4 / 9.3 |
| simulated 25 % + static reach | 7 + 9 / 8.6 | 23 + 38 / 7.7 | 1 + 0 / 9.9 | 6 + 4 / 9.3 |
| proposed + static reach | 7 + 9 / 8.8 | 23 + 38 / 8.7 | 1 + 0 / 9.9 | 6 + 4 / 9.3 |
| today + static reach, within the budget | 7 + 9 / 7.2 | 23 + 38 / 7.4 | 1 + 0 / 8.9 | 4 + 2 / 8.3 |
| proposed + static reach, within the budget | 7 + 9 / 7.5 | 23 + 38 / 8.4 | 1 + 0 / 8.9 | 5 + 2 / 8.4 |
| static analysis alone | 7 + 1 / 8.2 | 23 + 6 / 7.3 | 1 + 0 / 9.9 | 6 + 4 / 9.3 |

- **Reached tests within the budget** is the best result on rtdrive: 16 of 17 and 61 of 62 at about the time of the model alone.
- With the union in place the settings hardly matter on rtdrive.
- On cJSON the union within the budget gains nothing over the proposed settings. Without a budget it equals static analysis (10 of 20), at 70 % of full-suite time because of one failing run that timed out.
- Proposed settings without the union: rtdrive rolling 49 to 59, rtdrive single 14 to 15, cJSON rolling 0 to 7.

The same settings through the real tool (`tsel replay`, which retrains with `tsel train` as results arrive; every commit on rtdrive after a warm-up of 24, every 5th on cJSON after 56):

| | newly failing caught | repeats caught | tests per change |
|---|---|---|---|
| rtdrive, old settings | 15 of 23 | 37 of 39 | 3.2 |
| rtdrive, proposed | 22 of 23 | 38 of 39 | 6.5 |
| cJSON, old settings | 0 of 6 | 1 of 14 | 0.6 |
| cJSON, proposed | 5 of 6 | 2 of 14 | 8.2 |

The union is only measured; `tsel select` does not do it yet.

## Static analysis baseline against the model with simulated failures

The static analysis baseline runs every test that the dependency graph reaches from the change. It uses no history, no scores, no model and no budget.

It differs from "fixed score only" like this: the fixed score is 1 divided by the shortest distance in the same graph, so it picks from the same tests, but it ranks them and has to fit them into the budget. With the language model off, the graph is all the fixed score knows.

| | rtdrive single (17: 7 new) | rtdrive rolling (62: 23 new) | cJSON single (1: 1 new) | cJSON rolling (20: 6 new) |
|---|---|---|---|---|
| Static analysis: caught (new), tests | 8 (7), 8.2 | 29 (23), 7.3 | 1 (1), 9.9 | 10 (6), 9.3 |
| With 25 % simulated failures: caught (new), tests | 14 (6), 4.5 | 57 (20), 3.8 | 1 (1), 8.2 | 6 (4), 5.5 |
| Model, old settings | 14 (6), 5.8 | 49 (13), 3.6 | 0 (0), 1.1 | 0 (0), 0.5 |
| Fixed score only | 8 (7), 7.3 | 29 (23), 7.1 | 1 (1), 8.1 | 7 (5), 7.8 |
| Failing commits caught, static / simulated | 6 / 6 of 9 | 19 / 32 of 35 | 1 / 1 of 1 | 5 / 4 of 8 |

- Static analysis caught **every newly failing test in all four runs**. The model with simulated failures missed 1 of 7 and 3 of 23 on rtdrive, and 2 of 6 on cJSON rolling.
- Static analysis misses most repeated failures (1 of 10, 6 of 39). Once a test is broken, later commits often change other code, which the graph does not connect to it. History covers this.
- On rtdrive the model with simulated failures is clearly better overall (57 against 29) with about half as many tests.
- On cJSON rolling static analysis is better (10 against 6). Part of that is the missing budget: it is the only one of these that can run the 9.3 ms test, which is why it beats the fixed score (10 against 7). It also spends 70 % of full-suite time there, almost all of it on one failing run that hit a 20 s timeout, against 1 % for the model with simulated failures.

## All methods

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| run all | 7 + 10 / 118.6 | 23 + 39 / 79.4 | 1 + 0 / 155.5 | 6 + 14 / 135.4 |
| model (xgboost) | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| model (logreg) | 6 + 8 / 7.8 | 15 + 31 / 5.9 | 1 + 0 / 1 | 1 + 0 / 0.7 |
| fixed score only | 7 + 1 / 7.3 | 23 + 6 / 7.1 | 1 + 0 / 8.1 | 5 + 2 / 7.8 |
| static analysis, all reached | 7 + 1 / 8.2 | 23 + 6 / 7.3 | 1 + 0 / 9.9 | 6 + 4 / 9.3 |
| random | 3.5 + 5.7 / 48.7 | 16.7 + 30.5 / 52.9 | 0.8 + 0 / 118.6 | 2.3 + 5.2 / 103.8 |
| failure rate | 7 + 10 / 27.5 | 22 + 37 / 47.1 | 1 + 0 / 146.4 | 4 + 9 / 126 |
| most recent failure | 3 + 10 / 36.4 | 18 + 39 / 51.3 | 1 + 0 / 146.4 | 4 + 9 / 126 |
| shortest first | 5 + 6 / 81 | 20 + 33 / 62.9 | 1 + 0 / 146.4 | 4 + 9 / 126 |

- Against **random**, the model is far ahead on rtdrive in failures per test run. On cJSON rolling it is behind.
- **Failure rate** (failure history only) catches the most on rtdrive (17 of 17, 59 of 62), but runs 6 to 12 times as many tests as the model with simulated failures. It fills the whole budget; the tool stops at the risk cut-off. It also catches many new failures because a test with no runs starts at rate 0.5, and many rtdrive failures are in new tests.
- **Shortest first** catching 53 of 62 on rtdrive rolling shows how easy the budget is there: most tests take microseconds.
- XGBoost and logistic regression are close. Neither is a clear winner.

## Budget sweep (percent of full-suite time)

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| 5 %: model | 6 + 8 / 3.2 | 12 + 36 / 2.8 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| 5 %: fixed score only | 6 + 1 / 6.6 | 22 + 5 / 6.5 | 1 + 0 / 7.6 | 5 + 0 / 7.3 |
| 5 %: random | 0.9 + 1.5 / 15.1 | 5.6 + 9.5 / 15.1 | 0.9 + 0 / 109.2 | 2.6 + 3.9 / 90.1 |
| 5 %: failure rate | 7 + 9 / 12 | 19 + 36 / 13.7 | 1 + 0 / 138.1 | 3 + 9 / 113.9 |
| 10 %: model | 6 + 8 / 3.8 | 12 + 36 / 3 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| 10 %: fixed score only | 6 + 1 / 6.9 | 22 + 6 / 7 | 1 + 0 / 7.9 | 5 + 2 / 7.6 |
| 10 %: random | 1.6 + 2.9 / 26.7 | 9.8 + 17 / 29.4 | 0.8 + 0 / 103.2 | 2.7 + 3.9 / 90.7 |
| 10 %: failure rate | 7 + 10 / 18.2 | 22 + 37 / 26.6 | 1 + 0 / 143.4 | 4 + 9 / 123.1 |
| 20 %: model | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| 20 %: fixed score only | 7 + 1 / 7.3 | 23 + 6 / 7.1 | 1 + 0 / 8.1 | 5 + 2 / 7.8 |
| 20 %: random | 3.5 + 5.7 / 48.7 | 16.7 + 30.5 / 52.9 | 0.8 + 0 / 118.6 | 2.3 + 5.2 / 103.8 |
| 20 %: failure rate | 7 + 10 / 27.5 | 22 + 37 / 47.1 | 1 + 0 / 146.4 | 4 + 9 / 126 |
| 50 %: model | 6 + 9 / 6.4 | 13 + 37 / 3.9 | 0 + 0 / 1.2 | 0 + 0 / 0.5 |
| 50 %: fixed score only | 7 + 1 / 7.8 | 23 + 6 / 7.2 | 1 + 0 / 9.2 | 6 + 4 / 8.8 |
| 50 %: random | 5.7 + 8.8 / 88.2 | 21.1 + 36 / 67.9 | 1 + 0 / 136.6 | 4.2 + 8.6 / 117.6 |
| 50 %: failure rate | 7 + 10 / 63.2 | 22 + 39 / 61.3 | 1 + 0 / 149.5 | 6 + 14 / 128.9 |

- The model hardly changes with the budget, because the cut-off `theta_lo` stops it long before the budget does. For this tool the budget is currently not the limit.

## Share and weight of simulated failures

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| xgboost, 0 %, weight 0.5 | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| logreg, 0 %, weight 0.5 | 6 + 8 / 7.8 | 15 + 31 / 5.9 | 1 + 0 / 1 | 1 + 0 / 0.7 |
| xgboost, 10 %, weight 0.5 | 5 + 8 / 4.3 | 15 + 38 / 3.5 | 1 + 0 / 2.5 | 3 + 0 / 2.9 |
| logreg, 10 %, weight 0.5 | 6 + 8 / 7.3 | 17 + 31 / 6.4 | 1 + 0 / 4.6 | 3 + 0 / 5.1 |
| xgboost, 25 %, weight 0.5 | 6 + 8 / 4.5 | 20 + 37 / 3.8 | 1 + 0 / 8.2 | 4 + 2 / 5.5 |
| logreg, 25 %, weight 0.5 | 6 + 9 / 8.2 | 18 + 34 / 6.7 | 1 + 0 / 8.1 | 3 + 1 / 6.7 |
| xgboost, 50 %, weight 0.5 | 7 + 9 / 5.2 | 20 + 37 / 3.9 | 1 + 0 / 8.6 | 4 + 2 / 7.6 |
| logreg, 50 %, weight 0.5 | 6 + 7 / 7.3 | 19 + 32 / 6.6 | 0 + 0 / 7.4 | 3 + 1 / 7.1 |
| xgboost, 25 %, weight 1 | 5 + 9 / 4.4 | 19 + 37 / 3.7 | 1 + 0 / 8.6 | 4 + 2 / 5.7 |
| logreg, 25 %, weight 1 | 6 + 9 / 8.3 | 20 + 36 / 6.8 | 0 + 0 / 7.4 | 3 + 1 / 6.7 |
| xgboost, 50 %, weight 1 | 7 + 9 / 5.4 | 20 + 37 / 4 | 1 + 0 / 8.3 | 4 + 2 / 7.8 |
| logreg, 50 %, weight 1 | 6 + 7 / 7 | 19 + 32 / 6.4 | 0 + 0 / 7.4 | 3 + 1 / 6.8 |

- rtdrive rolling: new failures caught rise from 13 (0 %) to 15 (10 %) and 20 (25 % and 50 %); repeats stay at 36 to 38.
- cJSON rolling: from nothing to 4 + 2 at 25 %. A model with no real failure learns something from simulated ones.
- rtdrive single, with 56 real failures to learn from: no clear gain or cost.
- 25 % and 50 % are about equal. Weight 0.5 or 1 makes no clear difference.

## theta_lo (a test below this risk is not run)

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| theta_lo = 0.01 | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| theta_lo = 0.001 | 7 + 8 / 7.5 | 19 + 37 / 7.1 | 1 + 0 / 3.1 | 1 + 0 / 1 |
| theta_lo = 0.0001 | 7 + 8 / 15.4 | 23 + 37 / 30.4 | 1 + 0 / 5.6 | 1 + 0 / 19 |
| theta_lo = 0 | 7 + 8 / 41.8 | 23 + 37 / 52.7 | 1 + 0 / 96.5 | 4 + 5 / 69.3 |

- Lowering it catches more new failures: rtdrive rolling goes from 13 to 19 (0.001) and 23 (0.0001) of 23, at 7 and 30 tests per change.
- This was not measured together with simulated failures.

## min_failures (below this many real failures, use the fixed score instead of the model)

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| min_failures = 0 | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| min_failures = 5 | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 4 + 0 / 4.3 |
| min_failures = 10 | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 4 + 0 / 4.3 |
| min_failures = 20 | 6 + 8 / 5.8 | 15 + 31 / 3.7 | 1 + 0 / 3.8 | 5 + 2 / 6 |
| min_failures = 50 | 6 + 8 / 5.8 | 20 + 15 / 6.7 | 1 + 0 / 8.1 | 5 + 2 / 7.8 |

- 5 and 10 change nothing on rtdrive (it always has more failures) and help cJSON (rolling: 0 to 4 new). 20 and 50 start to cost rtdrive rolling repeats (36 to 31 and 15).
- This corrects what I said earlier, that the two projects point in opposite directions. That holds only for 20 and above.
- Simulated failures do not count towards `min_failures`, so the two have to be measured together before choosing both.

## Little history (tests with fewer than 20 runs)

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| xgboost, bypass | 7 + 1 / 5.6 | 23 + 6 / 5.7 | 0 + 0 / 1.5 | 0 + 0 / 1 |
| xgboost, empty | 3 + 8 / 3.3 | 12 + 37 / 2.3 | 0 + 0 / 0.2 | 0 + 0 / 0.1 |
| xgboost, median | 6 + 8 / 4.7 | 14 + 36 / 2.5 | 0 + 0 / 1 | 0 + 0 / 0 |
| xgboost, mean | 6 + 8 / 5.5 | 14 + 37 / 2.7 | 0 + 0 / 1 | 0 + 0 / 0 |
| logreg, bypass | 7 + 1 / 5.6 | 23 + 6 / 5.7 | 1 + 0 / 1.3 | 1 + 0 / 1.2 |
| logreg, median | 6 + 9 / 8.5 | 12 + 32 / 5.1 | 1 + 0 / 0.7 | 1 + 0 / 0.2 |
| logreg, mean | 6 + 9 / 8.2 | 12 + 32 / 4.9 | 1 + 0 / 0.6 | 1 + 0 / 0.2 |

- `bypass` (give such a test the fixed score) catches all 23 new failures on rtdrive rolling but only 6 of 39 repeats. `empty`, `median` and `mean` do the reverse trade: 12 to 14 new, 36 to 37 repeats, with fewer tests.
- This corrects my earlier "bypass is clearly worse": it is worse in total (29 against 49 to 51) and better for new failures.
- The "model" rows elsewhere use `bypass` with a limit of 1 run, not 20.

## Inputs left out

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| all inputs | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| without history | 5 + 0 / 5.7 | 18 + 14 / 16.6 | 0 + 0 / 0.7 | 0 + 0 / 0.5 |
| without static graph | 6 + 9 / 4.6 | 16 + 38 / 3.8 | 1 + 0 / 0.7 | 1 + 0 / 0.6 |
| balanced class weight | 4 + 8 / 2.5 | 8 + 32 / 1.9 | 0 + 0 / 0.3 | 0 + 0 / 0.5 |

- Without history inputs, repeats collapse (36 to 14 on rtdrive rolling) and new failures improve a little (13 to 18).
- Without the static graph inputs the model is as good or better. The graph's value shows in the baseline and the fixed score, not inside the trained model on this data.
- Balanced class weights do not help.

## Exploration (only chosen tests run, plus a random share of all)

| | rtdrive single (7 + 10) | rtdrive rolling (23 + 39) | cJSON single (1 + 0) | cJSON rolling (6 + 14) |
|---|---|---|---|---|
| all tests recorded | 6 + 8 / 5.8 | 13 + 36 / 3.6 | 0 + 0 / 1.1 | 0 + 0 / 0.5 |
| only chosen runs + 0% random | 7 + 3 / 5.5 | 23 + 6 / 7.1 | 0 + 0 / 1.3 | 2 + 2 / 4.5 |
| only chosen runs + 5% random | 6.7 + 3.7 / 11.5 | 20.3 + 7 / 9 | 0 + 0 / 8.7 | 0 + 0.7 / 7.9 |
| only chosen runs + 10% random | 7 + 3.7 / 18 | 18 + 9 / 12.1 | 0 + 0 / 16.4 | 1 + 1 / 14.3 |
| only chosen runs + 20% random | 7 + 4.7 / 28 | 17.7 + 14 / 19.1 | 0 + 0 / 31.6 | 1.3 + 3 / 27.7 |

- If only chosen tests run, repeats collapse (36 to 6 on rtdrive rolling). Runs the tool chose do not count as history, so the history stops growing.
- 20 % random tests win back only part (14 of 39 repeats).
- The model was not retrained inside this loop, and cJSON's numbers here are too small to read.

## Warm-up size

The measured commits stay the same; only the number of commits before them, used as history and training, changes.

### rtdrive, last 24 commits

Measured failures: 7 + 10.

| commits before (real failures in them) | 12 (14) | 24 (17) | 48 (32) | 72 (45) | 96 (56) |
|---|---|---|---|---|---|
| model (xgboost) | 5 + 9 / 5.5 | 6 + 9 / 5.5 | 6 + 9 / 5.6 | 5 + 8 / 4.2 | 6 + 8 / 5.8 |
| model (logreg) | 4 + 9 / 3.1 | 4 + 7 / 3.3 | 5 + 7 / 5.2 | 6 + 9 / 7.1 | 6 + 8 / 7.8 |
| xgboost, 25 % simulated | 6 + 9 / 6.2 | 7 + 9 / 7.1 | 6 + 9 / 5.2 | 6 + 9 / 4.9 | 6 + 8 / 4.5 |
| fixed score only | 7 + 1 / 7.4 | 7 + 1 / 7.4 | 7 + 1 / 7.4 | 7 + 1 / 7.3 | 7 + 1 / 7.3 |
| failure rate | 6 + 10 / 34.5 | 6 + 10 / 30.7 | 7 + 10 / 29.9 | 7 + 10 / 28.7 | 7 + 10 / 27.5 |

### cJSON, last 102 commits

Measured failures: 6 + 14.

| commits before (real failures in them) | 30 (0) | 60 (0) | 120 (0) | 180 (0) |
|---|---|---|---|---|
| model (xgboost) | 0 + 0 / 0.2 | 0 + 0 / 0.2 | 0 + 0 / 0.2 | 0 + 0 / 0.2 |
| model (logreg) | 0 + 0 / 0.2 | 0 + 0 / 0.2 | 0 + 0 / 0.2 | 0 + 0 / 0.2 |
| xgboost, 25 % simulated | 4 + 2 / 6.8 | 4 + 2 / 8.1 | 3 + 2 / 6.6 | 4 + 2 / 6.7 |
| fixed score only | 5 + 2 / 8.3 | 5 + 2 / 8.3 | 5 + 2 / 8.3 | 5 + 2 / 8.3 |
| failure rate | 4 + 9 / 144.6 | 4 + 9 / 144.6 | 4 + 9 / 144.6 | 4 + 9 / 144.6 |

- rtdrive: 12 commits of history already give almost the result of 96. Differences are one or two failures. This project reaches 14 real failures within 12 commits, so it says little about a project with rare failures.
- cJSON: no warm-up length helps the model, because none of those commits contains a real failure. With simulated failures the length also hardly matters.

## What these numbers do not show

- Nothing about the language model: tags and relevance were off.
- No real time saving. rtdrive tests take microseconds and cJSON failing tests can hit a 20 s timeout, so the time and APFDc columns in the appendix are not worth reading.
- No clean test of the chosen settings: all were compared on the commits used to measure them. A value picked from these tables is tuned on test data.
- Little about projects in general: two small examples, one of them with very few failing commits, and simulated failures made by our own generator.
- Not built: base model, history window variants, retraining after every commit, time of the tool itself.

## What I would change next

1. **Add the union within the budget to `tsel select`.** It is the clearest gain measured.
2. **Check why "most recent failure" beats the model at very small fractions** (see [fractions.md](fractions.md)), and whether the history inputs can carry it.
3. **Keep periodic full runs** in CI, so the history keeps growing.
4. **Choose settings on early blocks of one project and report on the later ones or the other project**, so the reported result is not tuned on itself.
5. For the thesis, **find or build a project with more failing commits and tests that take real time**. Without that, neither the time budget nor cJSON can show anything.

## Appendix: full tables of each run

### rtdrive single

96 training and 24 held-out commits, 17 failures held out (7 new), 9 failing commits, 100 simulated changes; budget 20 % = 8.18e-05 s

#### methods

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 1 % | 0.01 | 118.6 | 100 % | 0.003 s | 0.0113 s | 0.87 |
| model (xgboost) | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| model (logreg) | 14 of 17 | 6 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.14 | 7.8 | 16 % | 0.00047 s | 0.00825 s | 0.95 |
| fixed score only | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 5 % | 0.08 | 7.3 | 28 % | 0.000828 s | 0.00885 s | 0.90 |
| static analysis, all reached | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 4 % | 0.07 | 8.2 | 68 % | 0.00204 s | 0.0106 s | 0.88 |
| random | 9.2 of 17 | 3.5 of 7 | 5.7 of 10 | 5.4 of 9 | 1 % | 0.02 | 48.7 | 5 % | 0.000149 s | 0.00457 s | 0.48 |
| failure rate | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 3 % | 0.05 | 27.5 | 16 % | 0.000494 s | 0.00825 s | 0.94 |
| most recent failure | 13 of 17 | 3 of 7 | 10 of 10 | 7 of 9 | 1 % | 0.03 | 36.4 | 2 % | 6.93e-05 s | 0.00016 s | 0.95 |
| shortest first | 11 of 17 | 5 of 7 | 6 of 10 | 7 of 9 | 1 % | 0.01 | 81.0 | 15 % | 0.000443 s | 0.0082 s | 0.93 |

#### budget

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 18 % | 0.29 | 3.2 | 14 % | 0.000427 s | 0.00818 s | 0.95 |
| 5 %: fixed score only | 7 of 17 | 6 of 7 | 1 of 10 | 5 of 9 | 4 % | 0.08 | 6.6 | 27 % | 0.000816 s | 0.00885 s | 0.90 |
| 5 %: random | 2.4 of 17 | 0.9 of 7 | 1.5 of 10 | 2.1 of 9 | 1 % | 0.01 | 15.1 | 1 % | 4.12e-05 s | 0.00369 s | 0.48 |
| 5 %: failure rate | 16 of 17 | 7 of 7 | 9 of 10 | 9 of 9 | 6 % | 0.11 | 12.0 | 15 % | 0.000436 s | 0.00819 s | 0.94 |
| 10 %: model | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 15 % | 0.26 | 3.8 | 14 % | 0.000435 s | 0.00818 s | 0.95 |
| 10 %: fixed score only | 7 of 17 | 6 of 7 | 1 of 10 | 5 of 9 | 4 % | 0.08 | 6.9 | 27 % | 0.000821 s | 0.00885 s | 0.90 |
| 10 %: random | 4.5 of 17 | 1.6 of 7 | 2.9 of 10 | 3.3 of 9 | 1 % | 0.01 | 26.7 | 2 % | 5.92e-05 s | 0.0037 s | 0.48 |
| 10 %: failure rate | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 4 % | 0.07 | 18.2 | 15 % | 0.000454 s | 0.00821 s | 0.94 |
| 20 %: model | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| 20 %: fixed score only | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 5 % | 0.08 | 7.3 | 28 % | 0.000828 s | 0.00885 s | 0.90 |
| 20 %: random | 9.2 of 17 | 3.5 of 7 | 5.7 of 10 | 5.4 of 9 | 1 % | 0.02 | 48.7 | 5 % | 0.000149 s | 0.00457 s | 0.48 |
| 20 %: failure rate | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 3 % | 0.05 | 27.5 | 16 % | 0.000494 s | 0.00825 s | 0.94 |
| 50 %: model | 15 of 17 | 6 of 7 | 9 of 10 | 7 of 9 | 10 % | 0.18 | 6.4 | 16 % | 0.000466 s | 0.00818 s | 0.95 |
| 50 %: fixed score only | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 4 % | 0.08 | 7.8 | 28 % | 0.000847 s | 0.00885 s | 0.90 |
| 50 %: random | 14.5 of 17 | 5.7 of 7 | 8.8 of 10 | 7.2 of 9 | 1 % | 0.01 | 88.2 | 13 % | 0.000401 s | 0.00834 s | 0.48 |
| 50 %: failure rate | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 1 % | 0.02 | 63.2 | 19 % | 0.000583 s | 0.00836 s | 0.94 |

#### min_failures

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 5 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 10 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 20 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 50 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |

#### theta_lo

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| theta_lo = 0.001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.15 | 7.5 | 15 % | 0.000455 s | 0.00822 s | 0.95 |
| theta_lo = 0.0001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 4 % | 0.08 | 15.4 | 16 % | 0.000473 s | 0.00825 s | 0.95 |
| theta_lo = 0 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 1 % | 0.03 | 41.8 | 16 % | 0.000474 s | 0.00825 s | 0.95 |

#### little_history

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 6 % | 0.11 | 5.6 | 28 % | 0.000827 s | 0.00885 s | 0.57 |
| xgboost, empty | 11 of 17 | 3 of 7 | 8 of 10 | 6 of 9 | 14 % | 0.23 | 3.3 | 1 % | 2.93e-05 s | 0.000112 s | 0.97 |
| xgboost, median | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 12 % | 0.22 | 4.7 | 15 % | 0.000447 s | 0.00822 s | 0.97 |
| xgboost, mean | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 11 % | 0.19 | 5.5 | 4 % | 0.000106 s | 0.00143 s | 0.97 |
| logreg, bypass | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 6 % | 0.11 | 5.6 | 28 % | 0.000827 s | 0.00885 s | 0.57 |
| logreg, median | 15 of 17 | 6 of 7 | 9 of 10 | 8 of 9 | 7 % | 0.14 | 8.5 | 16 % | 0.000471 s | 0.00824 s | 0.97 |
| logreg, mean | 15 of 17 | 6 of 7 | 9 of 10 | 8 of 9 | 8 % | 0.14 | 8.2 | 16 % | 0.000466 s | 0.00824 s | 0.97 |

#### inputs

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| without history | 5 of 17 | 5 of 7 | 0 of 10 | 4 of 9 | 4 % | 0.07 | 5.7 | 15 % | 0.00044 s | 0.00822 s | 0.93 |
| without static graph | 15 of 17 | 6 of 7 | 9 of 10 | 7 of 9 | 14 % | 0.23 | 4.6 | 15 % | 0.000452 s | 0.00822 s | 0.95 |
| balanced class weight | 12 of 17 | 4 of 7 | 8 of 10 | 6 of 9 | 20 % | 0.32 | 2.5 | 14 % | 0.000428 s | 0.00818 s | 0.85 |

#### together

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures 10 and theta_lo 0.001, no simulated | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.15 | 7.5 | 15 % | 0.000455 s | 0.00822 s | 0.95 |
| simulated 25 % | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 13 % | 0.22 | 4.5 | 15 % | 0.000446 s | 0.00822 s | 0.95 |
| simulated, min_failures 10 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 13 % | 0.22 | 4.5 | 15 % | 0.000446 s | 0.00822 s | 0.95 |
| simulated, theta_lo 0.001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 11 % | 0.19 | 5.7 | 15 % | 0.000454 s | 0.00822 s | 0.95 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 11 % | 0.19 | 5.7 | 15 % | 0.000454 s | 0.00822 s | 0.95 |
| today + static reach | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 8 % | 0.14 | 8.6 | 68 % | 0.00205 s | 0.0106 s | 0.95 |
| simulated 25 % + static reach | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 8 % | 0.14 | 8.6 | 68 % | 0.00205 s | 0.0106 s | 0.95 |
| proposed + static reach | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 8 % | 0.14 | 8.8 | 68 % | 0.00205 s | 0.0106 s | 0.95 |
| today + static reach, within the budget | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 9 % | 0.17 | 7.2 | 15 % | 0.000456 s | 0.00822 s | 0.95 |
| proposed + static reach, within the budget | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 9 % | 0.16 | 7.5 | 15 % | 0.000456 s | 0.00822 s | 0.95 |
| static analysis alone | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 4 % | 0.07 | 8.2 | 68 % | 0.00204 s | 0.0106 s | 0.88 |

#### simulated

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0), weight 0.5 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| logreg, 0% asked, 0% used (0), weight 0.5 | 14 of 17 | 6 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.14 | 7.8 | 16 % | 0.00047 s | 0.00825 s | 0.95 |
| xgboost, 10% asked, 10% used (11), weight 0.5 | 13 of 17 | 5 of 7 | 8 of 10 | 6 of 9 | 12 % | 0.21 | 4.3 | 15 % | 0.000445 s | 0.00822 s | 0.95 |
| logreg, 10% asked, 10% used (11), weight 0.5 | 14 of 17 | 6 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.15 | 7.3 | 16 % | 0.000469 s | 0.00825 s | 0.95 |
| xgboost, 25% asked, 25% used (32), weight 0.5 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 13 % | 0.22 | 4.5 | 15 % | 0.000446 s | 0.00822 s | 0.95 |
| logreg, 25% asked, 25% used (32), weight 0.5 | 15 of 17 | 6 of 7 | 9 of 10 | 7 of 9 | 8 % | 0.14 | 8.2 | 16 % | 0.000471 s | 0.00825 s | 0.95 |
| xgboost, 50% asked, 50% used (96), weight 0.5 | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 13 % | 0.23 | 5.2 | 15 % | 0.000453 s | 0.00822 s | 0.95 |
| logreg, 50% asked, 50% used (96), weight 0.5 | 13 of 17 | 6 of 7 | 7 of 10 | 7 of 9 | 7 % | 0.13 | 7.3 | 16 % | 0.000467 s | 0.00825 s | 0.95 |
| xgboost, 25% asked, 25% used (32), weight 1 | 14 of 17 | 5 of 7 | 9 of 10 | 7 of 9 | 13 % | 0.23 | 4.4 | 15 % | 0.000446 s | 0.00822 s | 0.95 |
| logreg, 25% asked, 25% used (32), weight 1 | 15 of 17 | 6 of 7 | 9 of 10 | 7 of 9 | 8 % | 0.14 | 8.3 | 16 % | 0.00047 s | 0.00825 s | 0.95 |
| xgboost, 50% asked, 50% used (96), weight 1 | 16 of 17 | 7 of 7 | 9 of 10 | 8 of 9 | 12 % | 0.22 | 5.4 | 15 % | 0.000453 s | 0.00822 s | 0.95 |
| logreg, 50% asked, 50% used (96), weight 1 | 13 of 17 | 6 of 7 | 7 of 10 | 7 of 9 | 8 % | 0.14 | 7.0 | 16 % | 0.000466 s | 0.00825 s | 0.95 |

#### exploration

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| only chosen runs + 0% random | 10 of 17 | 7 of 7 | 3 of 10 | 7 of 9 | 8 % | 0.14 | 5.5 | 28 % | 0.000827 s | 0.00885 s | 0.80 |
| only chosen runs + 5% random | 10.3 of 17 | 6.7 of 7 | 3.7 of 10 | 7.3 of 9 | 4 % | 0.07 | 11.5 | 31 % | 0.000939 s | 0.00931 s | 0.87 |
| only chosen runs + 10% random | 10.7 of 17 | 7 of 7 | 3.7 of 10 | 7 of 9 | 2 % | 0.05 | 18.0 | 29 % | 0.000884 s | 0.00876 s | 0.91 |
| only chosen runs + 20% random | 11.7 of 17 | 7 of 7 | 4.7 of 10 | 7.3 of 9 | 2 % | 0.03 | 28.0 | 35 % | 0.00105 s | 0.00875 s | 0.90 |

### rtdrive rolling

8 blocks over the last 96 commits (first one trained on 24), failures per block 3 10 3 12 3 14 13 4, 62 failures held out (23 new), 35 failing commits, 237 simulated changes; budget 20 % = 3.52e-06 to 8.26e-05 s

#### methods

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 62 of 62 | 23 of 23 | 39 of 39 | 35 of 35 | 1 % | 0.02 | 79.4 | 100 % | 0.00108 s | 0.0113 s | 0.94 |
| model (xgboost) | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| model (logreg) | 46 of 62 | 15 of 23 | 31 of 39 | 26 of 35 | 8 % | 0.15 | 5.9 | 11 % | 0.000121 s | 0.00825 s | 0.97 |
| fixed score only | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.95 |
| static analysis, all reached | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.3 | 48 % | 0.000517 s | 0.0106 s | 0.94 |
| random | 47.2 of 62 | 16.7 of 23 | 30.5 of 39 | 28.2 of 35 | 1 % | 0.02 | 52.9 | 5 % | 5.83e-05 s | 0.00457 s | 0.49 |
| failure rate | 59 of 62 | 22 of 23 | 37 of 39 | 32 of 35 | 1 % | 0.03 | 47.1 | 14 % | 0.000147 s | 0.00825 s | 0.97 |
| most recent failure | 57 of 62 | 18 of 23 | 39 of 39 | 32 of 35 | 1 % | 0.02 | 51.3 | 3 % | 3.77e-05 s | 0.00016 s | 0.97 |
| shortest first | 53 of 62 | 20 of 23 | 33 of 39 | 30 of 35 | 1 % | 0.02 | 62.9 | 12 % | 0.00013 s | 0.0082 s | 0.96 |

#### budget

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 48 of 62 | 12 of 23 | 36 of 39 | 28 of 35 | 18 % | 0.29 | 2.8 | 10 % | 0.000112 s | 0.00818 s | 0.97 |
| 5 %: fixed score only | 27 of 62 | 22 of 23 | 5 of 39 | 17 of 35 | 4 % | 0.08 | 6.5 | 19 % | 0.00021 s | 0.00885 s | 0.95 |
| 5 %: random | 15.1 of 62 | 5.6 of 23 | 9.5 of 39 | 13.4 of 35 | 1 % | 0.02 | 15.1 | 1 % | 1.6e-05 s | 0.00369 s | 0.49 |
| 5 %: failure rate | 55 of 62 | 19 of 23 | 36 of 39 | 32 of 35 | 4 % | 0.08 | 13.7 | 11 % | 0.000117 s | 0.00819 s | 0.97 |
| 10 %: model | 48 of 62 | 12 of 23 | 36 of 39 | 28 of 35 | 17 % | 0.28 | 3.0 | 11 % | 0.000113 s | 0.00818 s | 0.97 |
| 10 %: fixed score only | 28 of 62 | 22 of 23 | 6 of 39 | 18 of 35 | 4 % | 0.08 | 7.0 | 20 % | 0.000211 s | 0.00885 s | 0.95 |
| 10 %: random | 26.8 of 62 | 9.8 of 23 | 17 of 39 | 20.3 of 35 | 1 % | 0.02 | 29.4 | 2 % | 2.64e-05 s | 0.0037 s | 0.49 |
| 10 %: failure rate | 59 of 62 | 22 of 23 | 37 of 39 | 32 of 35 | 2 % | 0.05 | 26.6 | 12 % | 0.000128 s | 0.00821 s | 0.97 |
| 20 %: model | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| 20 %: fixed score only | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.95 |
| 20 %: random | 47.2 of 62 | 16.7 of 23 | 30.5 of 39 | 28.2 of 35 | 1 % | 0.02 | 52.9 | 5 % | 5.83e-05 s | 0.00457 s | 0.49 |
| 20 %: failure rate | 59 of 62 | 22 of 23 | 37 of 39 | 32 of 35 | 1 % | 0.03 | 47.1 | 14 % | 0.000147 s | 0.00825 s | 0.97 |
| 50 %: model | 50 of 62 | 13 of 23 | 37 of 39 | 30 of 35 | 13 % | 0.23 | 3.9 | 11 % | 0.000122 s | 0.00828 s | 0.97 |
| 50 %: fixed score only | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.2 | 20 % | 0.000218 s | 0.00885 s | 0.95 |
| 50 %: random | 57.1 of 62 | 21.1 of 23 | 36 of 39 | 30.8 of 35 | 1 % | 0.02 | 67.9 | 11 % | 0.000117 s | 0.00834 s | 0.49 |
| 50 %: failure rate | 61 of 62 | 22 of 23 | 39 of 39 | 34 of 35 | 1 % | 0.02 | 61.3 | 16 % | 0.000171 s | 0.00836 s | 0.97 |

#### min_failures

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 5 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 10 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 20 | 46 of 62 | 15 of 23 | 31 of 39 | 26 of 35 | 13 % | 0.22 | 3.7 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 50 | 35 of 62 | 20 of 23 | 15 of 39 | 19 of 35 | 5 % | 0.10 | 6.7 | 11 % | 0.000117 s | 0.00822 s | 0.97 |

#### theta_lo

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| theta_lo = 0.001 | 56 of 62 | 19 of 23 | 37 of 39 | 32 of 35 | 8 % | 0.15 | 7.1 | 11 % | 0.00012 s | 0.00822 s | 0.97 |
| theta_lo = 0.0001 | 60 of 62 | 23 of 23 | 37 of 39 | 33 of 35 | 2 % | 0.04 | 30.4 | 12 % | 0.000134 s | 0.00825 s | 0.97 |
| theta_lo = 0 | 60 of 62 | 23 of 23 | 37 of 39 | 33 of 35 | 1 % | 0.02 | 52.7 | 13 % | 0.000138 s | 0.00823 s | 0.97 |

#### little_history

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 5 % | 0.09 | 5.7 | 20 % | 0.000212 s | 0.00885 s | 0.55 |
| xgboost, empty | 49 of 62 | 12 of 23 | 37 of 39 | 30 of 35 | 22 % | 0.34 | 2.3 | 11 % | 0.000114 s | 0.00822 s | 0.98 |
| xgboost, median | 50 of 62 | 14 of 23 | 36 of 39 | 30 of 35 | 21 % | 0.33 | 2.5 | 11 % | 0.000115 s | 0.00822 s | 0.98 |
| xgboost, mean | 51 of 62 | 14 of 23 | 37 of 39 | 29 of 35 | 20 % | 0.32 | 2.7 | 11 % | 0.000116 s | 0.00822 s | 0.98 |
| logreg, bypass | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 5 % | 0.09 | 5.7 | 20 % | 0.000212 s | 0.00885 s | 0.55 |
| logreg, median | 44 of 62 | 12 of 23 | 32 of 39 | 25 of 35 | 9 % | 0.16 | 5.1 | 11 % | 0.000121 s | 0.00825 s | 0.98 |
| logreg, mean | 44 of 62 | 12 of 23 | 32 of 39 | 25 of 35 | 9 % | 0.16 | 4.9 | 11 % | 0.000121 s | 0.00824 s | 0.95 |

#### inputs

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| without history | 32 of 62 | 18 of 23 | 14 of 39 | 22 of 35 | 2 % | 0.04 | 16.6 | 11 % | 0.000118 s | 0.00822 s | 0.96 |
| without static graph | 54 of 62 | 16 of 23 | 38 of 39 | 31 of 35 | 15 % | 0.25 | 3.8 | 11 % | 0.000118 s | 0.00822 s | 0.97 |
| balanced class weight | 40 of 62 | 8 of 23 | 32 of 39 | 23 of 35 | 22 % | 0.32 | 1.9 | 10 % | 0.00011 s | 0.00818 s | 0.95 |

#### together

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures 10 and theta_lo 0.001, no simulated | 56 of 62 | 19 of 23 | 37 of 39 | 32 of 35 | 8 % | 0.15 | 7.1 | 11 % | 0.00012 s | 0.00822 s | 0.97 |
| simulated 25 % | 57 of 62 | 20 of 23 | 37 of 39 | 32 of 35 | 16 % | 0.27 | 3.8 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| simulated, min_failures 10 | 57 of 62 | 20 of 23 | 37 of 39 | 32 of 35 | 16 % | 0.27 | 3.8 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| simulated, theta_lo 0.001 | 59 of 62 | 22 of 23 | 37 of 39 | 33 of 35 | 11 % | 0.20 | 5.6 | 11 % | 0.000122 s | 0.00824 s | 0.97 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 59 of 62 | 22 of 23 | 37 of 39 | 33 of 35 | 11 % | 0.20 | 5.6 | 11 % | 0.000122 s | 0.00824 s | 0.97 |
| today + static reach | 61 of 62 | 23 of 23 | 38 of 39 | 34 of 35 | 8 % | 0.15 | 7.7 | 48 % | 0.00052 s | 0.0106 s | 0.97 |
| simulated 25 % + static reach | 61 of 62 | 23 of 23 | 38 of 39 | 34 of 35 | 8 % | 0.15 | 7.7 | 48 % | 0.00052 s | 0.0106 s | 0.97 |
| proposed + static reach | 61 of 62 | 23 of 23 | 38 of 39 | 34 of 35 | 7 % | 0.14 | 8.7 | 48 % | 0.000522 s | 0.0106 s | 0.97 |
| today + static reach, within the budget | 61 of 62 | 23 of 23 | 38 of 39 | 34 of 35 | 9 % | 0.16 | 7.4 | 11 % | 0.000122 s | 0.00822 s | 0.97 |
| proposed + static reach, within the budget | 61 of 62 | 23 of 23 | 38 of 39 | 34 of 35 | 8 % | 0.14 | 8.4 | 12 % | 0.000124 s | 0.00824 s | 0.97 |
| static analysis alone | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.3 | 48 % | 0.000517 s | 0.0106 s | 0.94 |

#### simulated

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| logreg, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 46 of 62 | 15 of 23 | 31 of 39 | 26 of 35 | 8 % | 0.15 | 5.9 | 11 % | 0.000121 s | 0.00825 s | 0.97 |
| xgboost, 10% asked, 10% used (3 to 12 per block), weight 0.5 | 53 of 62 | 15 of 23 | 38 of 39 | 31 of 35 | 16 % | 0.27 | 3.5 | 11 % | 0.000117 s | 0.00822 s | 0.97 |
| logreg, 10% asked, 10% used (3 to 12 per block), weight 0.5 | 48 of 62 | 17 of 23 | 31 of 39 | 28 of 35 | 8 % | 0.14 | 6.4 | 11 % | 0.000124 s | 0.00825 s | 0.97 |
| xgboost, 25% asked, 25% used (8 to 36 per block), weight 0.5 | 57 of 62 | 20 of 23 | 37 of 39 | 32 of 35 | 16 % | 0.27 | 3.8 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| logreg, 25% asked, 25% used (8 to 36 per block), weight 0.5 | 52 of 62 | 18 of 23 | 34 of 39 | 31 of 35 | 8 % | 0.15 | 6.7 | 12 % | 0.000124 s | 0.00825 s | 0.97 |
| xgboost, 50% asked, 50% used (24 to 108 per block), weight 0.5 | 57 of 62 | 20 of 23 | 37 of 39 | 33 of 35 | 15 % | 0.26 | 3.9 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| logreg, 50% asked, 50% used (24 to 108 per block), weight 0.5 | 51 of 62 | 19 of 23 | 32 of 39 | 30 of 35 | 8 % | 0.15 | 6.6 | 11 % | 0.000124 s | 0.00825 s | 0.97 |
| xgboost, 25% asked, 25% used (8 to 36 per block), weight 1 | 56 of 62 | 19 of 23 | 37 of 39 | 32 of 35 | 16 % | 0.27 | 3.7 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| logreg, 25% asked, 25% used (8 to 36 per block), weight 1 | 56 of 62 | 20 of 23 | 36 of 39 | 32 of 35 | 9 % | 0.16 | 6.8 | 12 % | 0.000125 s | 0.00825 s | 0.97 |
| xgboost, 50% asked, 50% used (24 to 108 per block), weight 1 | 57 of 62 | 20 of 23 | 37 of 39 | 33 of 35 | 15 % | 0.25 | 4.0 | 11 % | 0.000119 s | 0.00822 s | 0.97 |
| logreg, 50% asked, 50% used (24 to 108 per block), weight 1 | 51 of 62 | 19 of 23 | 32 of 39 | 30 of 35 | 8 % | 0.15 | 6.4 | 11 % | 0.000124 s | 0.00825 s | 0.97 |

#### exploration

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| only chosen runs + 0% random | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.56 |
| only chosen runs + 5% random | 27.3 of 62 | 20.3 of 23 | 7 of 39 | 21 of 35 | 3 % | 0.06 | 9.0 | 20 % | 0.000221 s | 0.00892 s | 0.68 |
| only chosen runs + 10% random | 27 of 62 | 18 of 23 | 9 of 39 | 22.3 of 35 | 2 % | 0.04 | 12.1 | 22 % | 0.000242 s | 0.00887 s | 0.78 |
| only chosen runs + 20% random | 31.7 of 62 | 17.7 of 23 | 14 of 39 | 24.7 of 35 | 2 % | 0.03 | 19.1 | 26 % | 0.000284 s | 0.00842 s | 0.88 |

### cJSON single

197 training and 85 held-out commits, 1 failures held out (1 new), 1 failing commits, 169 simulated changes; budget 20 % = 0.00878 s

#### methods

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 155.5 | 100 % | 0.047 s | 0.0712 s | 0.75 |
| model (xgboost) | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| model (logreg) | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.0 | 0 % | 0.000157 s | 0.00975 s | 1.00 |
| fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |
| static analysis, all reached | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 0.75 |
| random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 118.6 | 20 % | 0.00935 s | 0.0276 s | 0.53 |
| failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.74 |
| most recent failure | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.77 |
| shortest first | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.99 |

#### budget

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 9.16e-05 s | 0.00149 s | 1.00 |
| 5 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 7.6 | 3 % | 0.00141 s | 0.0433 s | 1.00 |
| 5 %: random | 0.9 of 1 | 0.9 of 1 | 0 of 0 | 0.9 of 1 | 0 % | 0.00 | 109.2 | 5 % | 0.00234 s | 0.00765 s | 0.53 |
| 5 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 138.1 | 5 % | 0.00223 s | 0.00337 s | 0.74 |
| 10 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| 10 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 7.9 | 4 % | 0.00171 s | 0.0433 s | 1.00 |
| 10 %: random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 103.2 | 10 % | 0.00473 s | 0.0183 s | 0.53 |
| 10 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 143.4 | 9 % | 0.00434 s | 0.00688 s | 0.74 |
| 20 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| 20 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |
| 20 %: random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 118.6 | 20 % | 0.00935 s | 0.0276 s | 0.53 |
| 20 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.74 |
| 50 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.2 | 2 % | 0.00072 s | 0.0152 s | 1.00 |
| 50 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.2 | 8 % | 0.00381 s | 0.0433 s | 1.00 |
| 50 %: random | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 136.6 | 49 % | 0.023 s | 0.0475 s | 0.53 |
| 50 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 149.5 | 47 % | 0.0219 s | 0.0324 s | 0.74 |

#### min_failures

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 10 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 20 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.8 | 1 % | 0.000413 s | 0.00874 s | 1.00 |
| min_failures = 50 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |

#### theta_lo

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| theta_lo = 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.1 | 1 % | 0.000274 s | 0.00874 s | 1.00 |
| theta_lo = 0.0001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 5.6 | 2 % | 0.000776 s | 0.0109 s | 1.00 |
| theta_lo = 0 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 96.5 | 13 % | 0.00607 s | 0.0155 s | 1.00 |

#### little_history

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.5 | 0 % | 0.000154 s | 0.00332 s | 1.00 |
| xgboost, empty | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.2 | 0 % | 0.000124 s | 0.00307 s | 1.00 |
| xgboost, median | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.0 | 0 % | 0.000212 s | 0.00822 s | 1.00 |
| xgboost, mean | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.0 | 0 % | 0.000212 s | 0.00822 s | 1.00 |
| logreg, bypass | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.3 | 0 % | 0.000158 s | 0.00976 s | 1.00 |
| logreg, median | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.03 | 0.7 | 1 % | 0.000498 s | 0.0318 s | 1.00 |
| logreg, mean | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.04 | 0.6 | 1 % | 0.000402 s | 0.0318 s | 1.00 |

#### inputs

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| without history | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.7 | 0 % | 0.00021 s | 0.00307 s | 0.99 |
| without static graph | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.03 | 0.7 | 0 % | 4.32e-05 s | 0.00126 s | 1.00 |
| balanced class weight | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.3 | 0 % | 2.49e-05 s | 0.00101 s | 1.00 |

#### together

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures 10 and theta_lo 0.001, no simulated | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.1 | 1 % | 0.000274 s | 0.00874 s | 1.00 |
| simulated 25 % | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| simulated, min_failures 10 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| simulated, theta_lo 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.0013 s | 0.0109 s | 1.00 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.0013 s | 0.0109 s | 1.00 |
| today + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| simulated 25 % + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| proposed + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| today + static reach, within the budget | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.00129 s | 0.0104 s | 1.00 |
| proposed + static reach, within the budget | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.00129 s | 0.0104 s | 1.00 |
| static analysis alone | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 0.75 |

#### simulated

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0), weight 0.5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| logreg, 0% asked, 0% used (0), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.0 | 0 % | 0.000157 s | 0.00975 s | 1.00 |
| xgboost, 10% asked, 10% used (22), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 2.5 | 1 % | 0.000399 s | 0.00837 s | 1.00 |
| logreg, 10% asked, 10% used (22), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 4.6 | 2 % | 0.000863 s | 0.0107 s | 0.99 |
| xgboost, 25% asked, 25% used (66), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| logreg, 25% asked, 25% used (66), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 2 % | 0.00113 s | 0.0109 s | 0.99 |
| xgboost, 50% asked, 46% used (169), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.6 | 3 % | 0.00127 s | 0.0104 s | 1.00 |
| logreg, 50% asked, 46% used (169), weight 0.5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 3 % | 0.00118 s | 0.0109 s | 1.00 |
| xgboost, 25% asked, 25% used (66), weight 1 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.6 | 3 % | 0.00125 s | 0.0109 s | 1.00 |
| logreg, 25% asked, 25% used (66), weight 1 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 2 % | 0.00113 s | 0.0109 s | 0.99 |
| xgboost, 50% asked, 46% used (169), weight 1 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.3 | 3 % | 0.00128 s | 0.0104 s | 1.00 |
| logreg, 50% asked, 46% used (169), weight 1 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 3 % | 0.00118 s | 0.0109 s | 0.99 |

#### exploration

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| only chosen runs + 0% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.3 | 0 % | 8.66e-05 s | 0.00207 s | 1.00 |
| only chosen runs + 5% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 8.7 | 5 % | 0.00257 s | 0.0198 s | 0.99 |
| only chosen runs + 10% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 16.4 | 10 % | 0.00467 s | 0.0276 s | 0.99 |
| only chosen runs + 20% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 31.6 | 21 % | 0.01 s | 0.0309 s | 0.98 |

### cJSON rolling

9 blocks over the last 226 commits (first one trained on 56), failures per block 0 0 0 0 0 19 1 0 0, 20 failures held out (6 new), 8 failing commits, 244 simulated changes; budget 20 % = 0.00645 to 0.00893 s

#### methods

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 20 of 20 | 6 of 6 | 14 of 14 | 8 of 8 | 0 % | 0.00 | 135.4 | 100 % | 0.135 s | 20 s | 0.66 |
| model (xgboost) | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| model (logreg) | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.7 | 0 % | 0.000113 s | 0.0131 s | 0.67 |
| fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |
| static analysis, all reached | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.63 |
| random | 7.5 of 20 | 2.3 of 6 | 5.2 of 14 | 4.7 of 8 | 0 % | 0.00 | 103.8 | 6 % | 0.00866 s | 0.0276 s | 0.50 |
| failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.81 |
| most recent failure | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.84 |
| shortest first | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.67 |

#### budget

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 5 %: fixed score only | 5 of 20 | 5 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 7.3 | 1 % | 0.00142 s | 0.0517 s | 0.75 |
| 5 %: random | 6.5 of 20 | 2.6 of 6 | 3.9 of 14 | 4 of 8 | 0 % | 0.00 | 90.1 | 2 % | 0.00221 s | 0.0147 s | 0.50 |
| 5 %: failure rate | 12 of 20 | 3 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 113.9 | 2 % | 0.00209 s | 0.0147 s | 0.81 |
| 10 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 10 %: fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.6 | 1 % | 0.00171 s | 0.0517 s | 0.75 |
| 10 %: random | 6.6 of 20 | 2.7 of 6 | 3.9 of 14 | 4.5 of 8 | 0 % | 0.00 | 90.7 | 3 % | 0.00438 s | 0.0183 s | 0.50 |
| 10 %: failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 123.1 | 3 % | 0.00396 s | 0.0172 s | 0.81 |
| 20 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 20 %: fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |
| 20 %: random | 7.5 of 20 | 2.3 of 6 | 5.2 of 14 | 4.7 of 8 | 0 % | 0.00 | 103.8 | 6 % | 0.00866 s | 0.0276 s | 0.50 |
| 20 %: failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.81 |
| 50 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 0.000179 s | 0.015 s | 0.67 |
| 50 %: fixed score only | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 1 % | 0.01 | 8.8 | 69 % | 0.0924 s | 20 s | 0.75 |
| 50 %: random | 12.8 of 20 | 4.2 of 6 | 8.6 of 14 | 6.7 of 8 | 0 % | 0.00 | 117.6 | 42 % | 0.0567 s | 20 s | 0.50 |
| 50 %: failure rate | 20 of 20 | 6 of 6 | 14 of 14 | 8 of 8 | 0 % | 0.00 | 128.9 | 81 % | 0.109 s | 20 s | 0.81 |

#### min_failures

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| min_failures = 5 | 4 of 20 | 4 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 4.3 | 1 % | 0.00123 s | 0.0517 s | 0.64 |
| min_failures = 10 | 4 of 20 | 4 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 4.3 | 1 % | 0.00123 s | 0.0517 s | 0.60 |
| min_failures = 20 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 1 % | 0.01 | 6.0 | 1 % | 0.00147 s | 0.0517 s | 0.75 |
| min_failures = 50 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |

#### theta_lo

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| theta_lo = 0.001 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 1.0 | 0 % | 0.000134 s | 0.0131 s | 0.67 |
| theta_lo = 0.0001 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.00 | 19.0 | 1 % | 0.00158 s | 0.0214 s | 0.67 |
| theta_lo = 0 | 9 of 20 | 4 of 6 | 5 of 14 | 5 of 8 | 0 % | 0.00 | 69.3 | 3 % | 0.00456 s | 0.0214 s | 0.67 |

#### little_history

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 1.0 | 0 % | 0.000156 s | 0.0131 s | 0.67 |
| xgboost, empty | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.1 | 0 % | 2.21e-05 s | 0.00307 s | 0.67 |
| xgboost, median | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.0 | 0 % | 1.8e-05 s | 0.00307 s | 0.67 |
| xgboost, mean | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.0 | 0 % | 1.8e-05 s | 0.00307 s | 0.67 |
| logreg, bypass | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 1.2 | 0 % | 0.000183 s | 0.0131 s | 0.67 |
| logreg, median | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 2 % | 0.03 | 0.2 | 0 % | 5.23e-05 s | 0.0103 s | 0.67 |
| logreg, mean | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 2 % | 0.03 | 0.2 | 0 % | 5.23e-05 s | 0.0103 s | 0.67 |

#### inputs

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| without history | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.98e-05 s | 0.0131 s | 0.67 |
| without static graph | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.6 | 0 % | 7.43e-05 s | 0.0131 s | 0.67 |
| balanced class weight | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 6.77e-05 s | 0.0131 s | 0.67 |

#### together

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| min_failures 10 and theta_lo 0.001, no simulated | 5 of 20 | 5 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 4.8 | 1 % | 0.00128 s | 0.0517 s | 0.60 |
| simulated 25 % | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.5 | 1 % | 0.00113 s | 0.0219 s | 0.81 |
| simulated, min_failures 10 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.2 | 1 % | 0.00174 s | 0.0517 s | 0.73 |
| simulated, theta_lo 0.001 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.7 | 1 % | 0.00132 s | 0.0221 s | 0.81 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.1 | 1 % | 0.00181 s | 0.0517 s | 0.73 |
| today + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.77 |
| simulated 25 % + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.81 |
| proposed + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.73 |
| today + static reach, within the budget | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.3 | 1 % | 0.00134 s | 0.0213 s | 0.67 |
| proposed + static reach, within the budget | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.4 | 1 % | 0.00184 s | 0.0517 s | 0.73 |
| static analysis alone | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.63 |

#### simulated

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| logreg, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.7 | 0 % | 0.000113 s | 0.0131 s | 0.67 |
| xgboost, 10% asked, 10% used (6 to 28 per block), weight 0.5 | 3 of 20 | 3 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 2.9 | 0 % | 0.000577 s | 0.0219 s | 0.76 |
| logreg, 10% asked, 10% used (6 to 28 per block), weight 0.5 | 3 of 20 | 3 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 5.1 | 1 % | 0.00106 s | 0.022 s | 0.70 |
| xgboost, 25% asked, 25% used (19 to 85 per block), weight 0.5 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.5 | 1 % | 0.00113 s | 0.0219 s | 0.81 |
| logreg, 25% asked, 25% used (19 to 85 per block), weight 0.5 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.7 | 1 % | 0.00145 s | 0.0373 s | 0.72 |
| xgboost, 50% asked, 47% used (47 to 244 per block), weight 0.5 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.6 | 1 % | 0.00127 s | 0.0221 s | 0.78 |
| logreg, 50% asked, 47% used (47 to 244 per block), weight 0.5 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.00 | 7.1 | 1 % | 0.00136 s | 0.0221 s | 0.72 |
| xgboost, 25% asked, 25% used (19 to 85 per block), weight 1 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.7 | 1 % | 0.00113 s | 0.0219 s | 0.82 |
| logreg, 25% asked, 25% used (19 to 85 per block), weight 1 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.7 | 1 % | 0.00148 s | 0.0373 s | 0.72 |
| xgboost, 50% asked, 47% used (47 to 244 per block), weight 1 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 1 % | 0.0013 s | 0.0221 s | 0.81 |
| logreg, 50% asked, 47% used (47 to 244 per block), weight 1 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.8 | 1 % | 0.00146 s | 0.0271 s | 0.72 |

#### exploration

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| only chosen runs + 0% random | 4 of 20 | 2 of 6 | 2 of 14 | 3 of 8 | 0 % | 0.01 | 4.5 | 1 % | 0.00116 s | 0.015 s | 0.66 |
| only chosen runs + 5% random | 0.7 of 20 | 0 of 6 | 0.7 of 14 | 0.7 of 8 | 0 % | 0.00 | 7.9 | 2 % | 0.00263 s | 0.0203 s | 0.67 |
| only chosen runs + 10% random | 2 of 20 | 1 of 6 | 1 of 14 | 1.3 of 8 | 0 % | 0.00 | 14.3 | 4 % | 0.00476 s | 0.0242 s | 0.67 |
| only chosen runs + 20% random | 4.3 of 20 | 1.3 of 6 | 3 of 14 | 3.3 of 8 | 0 % | 0.00 | 27.7 | 7 % | 0.00925 s | 0.0312 s | 0.67 |

