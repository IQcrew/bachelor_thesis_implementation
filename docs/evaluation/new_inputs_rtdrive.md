# New model inputs on the new rtdrive history (4 December 2026)

## Data

- rtdrive history: 801 commits on `main`. Rolling evaluation: the newer 400 commits in 5 blocks, each trained on all commits before it. 700 failures held out (504 newly failing) in 196 failing commits.
- 268 simulated changes as extra training rows (the 25 % pick of the main evaluation).
- Tags and the history, graph and relevance inputs are the ones the main evaluation computed (tag set of 87 tags). Change shape, test side and change labels were added for this comparison.
- Ranking only (`min_failures` 0, `theta_lo` 0). 128 tests per change on average.
- Not part of `tsel evaluate`: run with a one-off script. One run, no repeated seeds, so differences of a few tests are probably noise.

## Newly failing tests caught, of 504

| Inputs | Model | 5 % of tests | 10 % | 20 % |
|---|---|---|---|---|
| old inputs | xgboost | 200 | 324 | 428 |
| | logreg | 177 | 305 | 434 |
| + diff and parser columns | xgboost | 197 | 318 | 434 |
| | logreg | 185 | 313 | 438 |
| + test-side columns | xgboost | 204 | 323 | 434 |
| | logreg | 210 | 338 | 459 |
| + change kind, behaviour, scope | xgboost | 182 | 310 | 434 |
| | logreg | 181 | 303 | 434 |
| + overlap, one column | xgboost | 214 | 338 | 437 |
| | logreg | 184 | 305 | 440 |
| + overlap split into columns | xgboost | 217 | 333 | 433 |
| | logreg | 199 | 313 | 432 |
| everything | xgboost | 201 | 322 | 432 |
| | logreg | 225 | 340 | 451 |
| graph distance order, no model | - | 180 | 272 | 388 |

## All failures caught, of 700

| Inputs | Model | 5 % of tests | 10 % | 20 % |
|---|---|---|---|---|
| old inputs | xgboost | 324 | 486 | 622 |
| | logreg | 220 | 388 | 566 |
| + test-side columns | xgboost | 328 | 485 | 628 |
| | logreg | 314 | 492 | 650 |
| everything | xgboost | 325 | 484 | 626 |
| | logreg | 327 | 492 | 639 |
| graph distance order, no model | - | 185 | 289 | 435 |

## By time

At 5, 10 and 20 % of the suite time the orders hardly differ: newly failing caught 419 to 430, 446 and 453 to 454. Time does not separate the inputs on this history. "Static analysis, all reached" catches all 504 with 27.9 tests per change, without a budget.

## Reading

- At the same number of tests the model finds more new failures than the graph distance order.
- Overlap helps xgboost at 5 and 10 % of the tests (about +15). Splitting it into columns adds nothing over one column.
- Test-side columns help logreg most, mainly on repeated failures.
- Diff columns and change labels show no clear gain. The model marked 57 % of changes as "comment or format only" among their kinds, often next to a logic fix; the cause was not checked.
- APFDc is about 0.55 to 0.59 for logreg against 0.82 to 0.85 for xgboost with every input set; not investigated.
