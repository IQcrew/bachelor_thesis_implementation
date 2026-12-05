# Evaluation with the 27 input columns and the new campaign builder (5 December 2026)

Compared with [the 4 December run](../summary.md): same histories, held-out commits, blocks, budgets, stored tags and baselines, one run, one seed. The baselines that do not use the changed code give identical numbers, so the setups match. Score as the template sets it (risk / (duration + 0.5 s)) unless said.

Files: [comparison.md](comparison.md) (all old vs new tables), [average_mode.md](average_mode.md), full tables [rtdrive](rtdrive.md), [rtdrive rolling](rtdrive_rolling.md), [cJSON single](cjson_single.md), [cJSON rolling](cjson_rolling.md), [feature importance](../feature_importance.md).

## Rolling, failures caught (rtdrive of 700, cJSON of 539)

| limit | method | rtdrive old → new | cJSON old → new |
|---|---|---|---|
| time budget 20 % per change | model | 636 → 636 | 423 → 419 |
| time budget 20 % | fixed score only | 481 → 478 | 396 → 407 |
| time budget 10 % | model | 627 → 627 | 398 → 377 |
| time budget 10 %, score overhead 0 | model | - → 627 | - → 397 |
| time budget 5 % | model | 604 → 611 | 356 → 357 |
| first 1 % of suite time | model | 525 → 526 | 335 → 333 |
| first 1 % of suite time | fixed score only | 413 → 420 | 333 → 334 |
| first 10 % of suite time | model | 617 → 617 | 402 → 401 |
| first 10 % of tests by count | model | 484 → 486 | 373 → 363 |
| first 10 % of tests by count | fixed score only | 288 → 280 | 326 → 324 |

## Single split, failures caught (rtdrive of 344, cJSON of 259)

| limit | method | rtdrive old → new | cJSON old → new |
|---|---|---|---|
| time budget 20 % per change | model | 307 → 307 | 212 → 211 |
| time budget 10 % | model | 300 → 300 | 200 → 168 |
| first 10 % of suite time | model | 290 → 290 | 199 → 200 |
| first 10 % of tests by count | model | 218 → 222 | 155 → 150 |

## Average mode, target 5 % of suite time, rolling (new only)

Failures caught (achieved mean share per change).

| mode | rtdrive (700) | cJSON (539) |
|---|---|---|
| fixed budget per change, overhead 0 | 617 (4.7 %) | 367 (1.8 %) |
| average mode, overhead 0 | 596 (4.8 %) | 432 (5.5 %) |
| average mode, overhead 0.5 s | 237 (4.1 %) | 200 (5.0 %) |
| average mode, cap 3 x target | 596 (4.2 %) | 389 (2.7 %) |

## What the campaign score study recommends

[campaign_score.md](../campaign_score.md): plain linear score (risk / duration), overhead 0; an overhead of about one median test duration had the highest mean, by too little to count. A fixed 0.5 s is far worse on these examples (tests take microseconds). This run agrees. The workspace template still sets `overhead_s = 0.5`. The study says nothing about projects whose tests take seconds.

## Reading

- The new inputs and builder change little. rtdrive is the same within a few failures.
- cJSON is slightly lower by test count (373 → 363) and at the 20 % budget (423 → 419). One run; the cause was not isolated.
- The larger cJSON drop at the 10 % budget (398 → 377, single 200 → 168) disappears with score overhead 0 (397, single 200). So it appears with the 0.5 s overhead; why the new model is more sensitive to it was not looked into.
- Switching `gate_risk` off changes no number in the 20 % table: the high-risk override has no measured effect on these histories.
- Average mode helps on cJSON (the fixed budget leaves most of its allowance unused) and not on rtdrive (596 against 617 at about the same share).

## Limits

- Those of the 4 December run: generated failures, microsecond to millisecond tests, one seed.
- Tags are the stored ones of 4 December. Fresh GPU answers matched them on 39 of 40 cJSON changes and 33 of 40 rtdrive changes (mean tag overlap 0.90 on a second rtdrive pass of the same 40 changes); tests: 27 of 30 and 20 of 30.
- The campaign score study used another split (newer 80 %, 8 blocks), so its counts are not comparable with these.
- Run with one-off scripts that reuse the modules of `tsel evaluate`.
