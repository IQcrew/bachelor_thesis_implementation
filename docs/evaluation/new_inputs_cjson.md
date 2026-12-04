# New model inputs on the larger cJSON history (4 December 2026)

## Data

- cJSON history with 1279 commits; the evaluation sees the 850 on the first-parent line of `master` (292 with a failing test, 8 of them real, the rest generated).
- Rolling evaluation: the newer 425 commits in 5 blocks, each trained on all commits before it. 539 failures held out (525 newly failing) in 149 failing commits. 282 of the 425 held-out commits are generated.
- 241 simulated changes as extra training rows. The generated bugs use the same operators as the simulated ones, so results are probably better than on real failures.
- Ranking only (`min_failures` 0, `theta_lo` 0). Budget as a percent of the median full-suite time.
- Model: Qwen3.5-4B on the GPU, tag set `ws_cjson` (82 tags, four categories), two-step tagging. Tests tagged at the newest commit.
- Not part of `tsel evaluate`: run with a one-off script. One run, no repeated seeds.

## Failures caught (newly failing in brackets)

| Inputs | Model | 5 % | 10 % | 20 % | APFDc |
|---|---|---|---|---|---|
| old inputs, no model answers | xgboost | 338 (337) | 378 (376) | 426 (424) | 0.844 |
| | logreg | 334 (332) | 403 (398) | 431 (426) | 0.840 |
| + diff and parser columns | xgboost | 340 (337) | 382 (380) | 423 (421) | 0.853 |
| | logreg | 348 (346) | 401 (396) | 431 (426) | 0.838 |
| + test-side columns | xgboost | 352 (351) | 381 (379) | 427 (425) | 0.843 |
| | logreg | 359 (359) | 387 (385) | 430 (428) | 0.784 |
| + change kind, behaviour, scope | xgboost | 351 (348) | 371 (369) | 425 (423) | 0.848 |
| | logreg | 334 (332) | 404 (399) | 432 (427) | 0.841 |
| + overlap, one column | xgboost | 366 (363) | 380 (378) | 410 (408) | 0.848 |
| | logreg | 371 (369) | 374 (369) | 422 (417) | 0.841 |
| + overlap split into columns | xgboost | 352 (349) | 393 (391) | 427 (425) | 0.858 |
| | logreg | 352 (350) | 363 (361) | 417 (415) | 0.817 |
| everything | xgboost | 361 (360) | 384 (382) | 423 (420) | 0.852 |
| | logreg | 353 (353) | 377 (375) | 425 (423) | 0.777 |

Out of 539 failures (525 newly failing).

## Static analysis alone

All tests the dependency graph reaches: **529 of 539** caught, 15 tests per change. The model at 20 % catches 426 while running about 109 tests per change.

Time per change in seconds: static median 0.0103, mean 0.060; model at 20 % median 0.0091, mean 0.0083. The graph sometimes includes slow tests, which the model's budget leaves out. The comparison is therefore not at equal time on average.

## Tags

- Newly failing test and its change share a tag: 653 of 1278 (51 %); random other tests 6 %. Feature or object tags only: 43 % against 5 %. (All commits, not only held out.)
- 163 tests, 1 without a tag, 3.6 tags on average. 1033 changes answered, 95 without a tag, 1.5 tags on average.
- Old tag set not measured on this history.

## Reading

- Overlap helps at the tightest budget (5 %: +28 xgboost, +37 logreg) and loses a few at 20 %.
- The other new columns change little or give mixed results. Logreg's order gets worse with many columns.
- The largest gap is not in the new inputs: the model ranks far worse than the plain static reach on this history (inferred from the numbers above; the reason is not investigated).
