# Evaluation of tsel on the rebuilt histories (4 December 2026)

## Setup

- Histories: rtdrive 801 commits (all generated), cJSON 850 commits on the first-parent line of `master` (of 1279 in the history file; side-branch commits are not evaluated).
- Default setup of `workspace_template`: XGBoost, `min_failures` 10, `theta_lo` 0.001, Google pre-processing, tags by the local model on the GPU. Simulated changes are off by default; they are shown as a second row.
- Time split in commit order. Training sees only commits before the cut; in every block all training commits are older by date than all measured ones (checked). Single: newest 20 % measured (rtdrive from `79980fcb`, cJSON from `d6296762`). Rolling: newer half in 5 blocks (rtdrive from `c95eded9`, cJSON from `c44605e7`).
- Simulated changes are training rows only, made from training commits; never measured.
- Budget: 20 % of the median full-suite time of the training commits.
- Code: the working tree of 4 December before the changes made after 22:15 (average mode, budget stretch). Run with a one-off script that reuses the modules of `tsel evaluate`, one run, one seed.
- Left out on purpose: logistic regression, `min_failures`, share and weight of simulated changes, exploration, campaign scores ([campaign_score.md](campaign_score.md)), input groups on rolling.

## At a time budget of 20 %

Each cell: failures caught (newly failing caught), tests per change, time as a share of the full suite.

| method | rtdrive single | rtdrive rolling | cJSON single | cJSON rolling |
|---|---|---|---|---|
| *failures there are* | 344 (220) in 81 commits | 700 (504) in 196 commits | 259 (259) in 55 commits | 539 (525) in 149 commits |
| model (default setup) | 307 (193), 26 t, 15% | 636 (454), 26 t, 14% | 212 (212), 10 t, 6% | 423 (421), 11 t, 3% |
| model + simulated 25 % | 307 (193), 27 t, 15% | 636 (454), 27 t, 14% | 208 (208), 11 t, 6% | 426 (424), 12 t, 3% |
| fixed score only | 205 (193), 35 t, 15% | 481 (454), 35 t, 15% | 205 (205), 17 t, 9% | 396 (394), 16 t, 4% |
| static analysis, all reached (no budget) | 238 (220), 28 t, 74% | 540 (504), 28 t, 79% | 259 (259), 15 t, 27% | 529 (525), 15 t, 63% |
| failure rate | 298 (192), 123 t, 21% | 618 (445), 109 t, 20% | 212 (212), 118 t, 20% | 392 (383), 101 t, 10% |
| most recent failure | 298 (192), 122 t, 21% | 623 (449), 113 t, 19% | 210 (210), 135 t, 21% | 410 (401), 116 t, 10% |
| shortest first | 292 (189), 127 t, 16% | 617 (446), 125 t, 10% | 206 (206), 148 t, 19% | 417 (408), 141 t, 10% |
| random (10 seeds) | 295 (190), 126 t, 21% | 603 (436), 122 t, 19% | 153 (153), 119 t, 20% | 318 (314), 115 t, 10% |

## When only the first 10 % of the tests run (by count)

Each cell: failures caught (newly failing caught).

| method | rtdrive single | rtdrive rolling | cJSON single | cJSON rolling |
|---|---|---|---|---|
| model (default setup) | 218 (128) | 484 (325) | 155 (155) | 373 (366) |
| model + simulated 25 % | 228 (136) | 495 (333) | 152 (152) | 374 (370) |
| fixed score only | 104 (91) | 288 (270) | 118 (118) | 326 (322) |
| static analysis | 99 (95) | 285 (276) | 122 (122) | 331 (327) |
| failure rate | 122 (82) | 261 (191) | 109 (109) | 244 (234) |
| most recent failure | 149 (57) | 277 (115) | 68 (68) | 175 (161) |
| random | 36 (23) | 72 (51) | 24 (24) | 51 (50) |

## Real and generated failures

rtdrive has generated failures only. cJSON single has no real failure in its measured part. cJSON rolling has 20 real failures (6 new) in 8 commits, too few to rank the methods.

### cJSON rolling, real commits only

| method | real |
|---|---|
| *failures there are* | 20 (6) in 8 commits |
| model (default setup) | 5 (3), 6 t, 1% |
| model + simulated 25 % | 6 (4), 7 t, 1% |
| fixed score only | 6 (4), 12 t, 1% |
| static analysis, all reached (no budget) | 10 (6), 9 t, 78% |
| failure rate | 13 (4), 103 t, 5% |
| most recent failure | 11 (2), 115 t, 5% |
| shortest first | 13 (4), 142 t, 5% |
| random (10 seeds) | 7 (3), 116 t, 5% |

### cJSON rolling, generated commits only

| method | generated |
|---|---|
| *failures there are* | 519 (519) in 141 commits |
| model (default setup) | 418 (418), 13 t, 8% |
| model + simulated 25 % | 420 (420), 14 t, 8% |
| fixed score only | 390 (390), 18 t, 9% |
| static analysis, all reached (no budget) | 519 (519), 19 t, 35% |
| failure rate | 379 (379), 100 t, 20% |
| most recent failure | 399 (399), 117 t, 20% |
| shortest first | 404 (404), 141 t, 19% |
| random (10 seeds) | 311 (311), 115 t, 20% |

## What was found

Measured:

- At 20 % of the time the model catches 91 % of the failures on rtdrive rolling and 78 % on cJSON rolling, using 14 % and 3 % of the suite time on average.
- On newly failing tests at the time budget it is not ahead of the fixed score on rtdrive (454 of 504 both) and somewhat ahead on cJSON rolling (421 against 394).
- Static analysis reaches every newly failing test on rtdrive and on cJSON, but takes far more time (27 to 79 % of the full suite) than the budget allows.
- With a count limit the model is clearly ahead: rtdrive rolling 495 of 700 at 10 % of the tests, fixed score 288, failure rate 261.
- Simulated changes make almost no difference now (rtdrive 636 and 636 caught, cJSON rolling 423 and 426).
- Missed commits are mostly caused by one test longer than the whole budget ([misses.md](misses.md)).

Inferred, not tested:

- The time budget does not separate methods well on these examples: a few slow tests hold most of the suite time, so nearly every ordering can run all the short tests. This is why even random catches a lot.
- Simulated changes likely add little because there are now hundreds of failing commits. On rtdrive 288 of the 300 simulated changes are `undone_fix` and mostly repeat bugs the history already holds.

## Limits

- All rtdrive failures and 284 of cJSON's 300 failing commits are generated. The cJSON generator uses the same operators as the simulated changes. Results on real failures are likely worse; the few real cJSON ones are.
- One run, no repeated seeds; differences of a few failures are noise.
- The settings shown in [analysis.md](analysis.md) were compared on the measured commits.
- Test tags were taken at the newest commit. 10 cJSON and 12 rtdrive changes got no readable tag answer.
- Durations are microseconds to milliseconds, measured on this PC.

Full tables: [rtdrive](rtdrive.md), [rtdrive rolling](rtdrive_rolling.md), [cJSON single](cjson_single.md), [cJSON rolling](cjson_rolling.md), [fractions](fractions.md).
