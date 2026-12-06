# Missed failures: stretch, function coverage, graph gaps (6 December 2026)

Rolling evaluation as on 5 December (0.5 held-out in 5 blocks, stored tags, no language model, 27 columns,
`Setting` as `tsel evaluate` builds it, overhead 0). cJSON: 539 failures in 149 failing commits (425 changes);
rtdrive: 700 failures in 196 failing commits (400 changes). "Commits caught" = failing commits with at least one
failure caught; "all" = every failure of the commit caught. Time share = mean over changes of the time of the
chosen tests / time of all tests. Scripts: `missed_failures_scripts/`.

Reproduction check: the 5 December fixed 20 % run caught cJSON 419/539 and rtdrive 636/700. Rerun today with the
current code: cJSON 424, rtdrive 636 (the 5 cJSON failures more are a difference of the code, not of this work;
the comparisons below are all against today's rerun).

## 1. Budget stretch (tests longer than the budget)

| project | mode | stretch | caught | commits caught (all) | time share |
|---|---|---|--:|--:|--:|
| cJSON | average 5 % | none | 428 | 135 (98) | 4.76 % |
| cJSON | average 5 % | 0.5 from risk 0.3 | 428 | 135 (98) | 4.77 % |
| cJSON | average 5 % | 1.0 from risk 0.3 | 428 | 135 (98) | 4.78 % |
| cJSON | fixed 20 % | none | 424 | 132 (87) | 5.63 % |
| cJSON | fixed 20 % | 0.5 from risk 0.3 | 448 | 142 (110) | 7.29 % |
| cJSON | fixed 20 % | 1.0 from risk 0.3 | 449 | 142 (110) | 7.38 % |
| rtdrive | average 5 % | none / 0.5 / 1.0 | 603 | 190 (159) | 5.24 % |
| rtdrive | fixed 20 % | none | 636 | 191 (162) | 14.85 % |
| rtdrive | fixed 20 % | 0.5 from risk 0.3 | 636 | 191 (162) | 14.85 % |
| rtdrive | fixed 20 % | 1.0 from risk 0.3 | 640 | 193 (163) | 15.10 % |

Findings
- In the default average mode stretch does nothing, by construction: `ThresholdBudget.build` ignores the budget when
  `min_score` is set (the average mode's threshold), and stretch only widens the budget. The numbers are identical.
- A working equivalent for the average mode was tried with the existing `theta_hi` (always run risk >= x), on both
  projects: it **lowers** the catch, because the always-run tests take the share from cheaper likely ones.
  cJSON 5 %: 428 -> 425 (0.5) / 410 (0.3) / 296 (0.2); rtdrive 603 -> 597 / 555 / 550. Not recommended.
- With a fixed budget, stretch 1.0 from 0.3 helps: cJSON +25 failures (+1.75 points of time share), rtdrive +4
  (+0.25 points). 0.5 and 1.0 are nearly equal on cJSON; 0.5 gives nothing on rtdrive.
- Recommendation: keep the template as it is (average mode, stretch off); it has no effect there. For `select --budget`
  (fixed) the stretch 1.0 / risk 0.3 is a clear gain on cJSON and a small one on rtdrive; if wanted, mention it as an
  option of fixed mode, not as the default.

What stays missed in average mode (5 %; 111 cJSON, 97 rtdrive; same cause table as before, budget = 5 % of the suite):

| cause | cJSON | rtdrive |
|---|--:|--:|
| test longer than the budget | 53 | 70 |
| reached/rankable but below the cut | 51 | 27 |
| not reached by the graph | 7 | 0 |
| of these with risk >= 0.3 | 10 | 7 |

Only 10 / 7 of the misses have a risk of at least 0.3, which is why no stretch of risky tests can recover most of them.

## 2. Function-level coverage input `executes_changed_function`

Coverage was measured on the unmutated parent of every generated mutation commit: every function of `cJSON.c` and
`cJSON_Utils.c` is instrumented with an entry flag (new line-neutral hunks only in a scratch copy), every test of the
commit's suite is run by gcc/Unity, the flag set per test is recorded. For a mutation commit the input is 1 when the
test enters the function that contains the mutated line. 158 distinct base versions, 278 of 284 mutation commits
covered (6 have no function around the line). **Real commits and rtdrive have no coverage** (blank column).

First the check on the 14 generated commits that contain the 56 in-budget misses (the other 10 misses are real
commits, see 3):

| commit | changed function | tests | static path | executes it | failing | failing that execute it | model caught | in-budget misses | non-executing tests in model set |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 110c3074 | cJSON_Delete | 138 | 105 | 87 | 2 | 2 | 0 | 2 | 0/11 |
| 6155360e | print_string_ptr | 145 | 34 | 24 | 2 | 2 | 1 | 1 | 10/27 |
| 6bcff09d | parse_object | 155 | 70 | 39 | 28 | 28 | 22 | 5 | 28/61 |
| 4fe9bd84 | print_string_ptr | 159 | 35 | 25 | 2 | 2 | 1 | 1 | 9/24 |
| 7b23f1dd | print_string_ptr | 145 | 34 | 24 | 23 | 23 | 16 | 6 | 10/27 |
| d914d298 | print_object | 145 | 31 | 20 | 14 | 14 | 10 | 4 | 9/24 |
| e83615b7 | parse_string | 155 | 76 | 45 | 39 | 39 | 33 | 5 | 28/67 |
| ffe857a9 | parse_string | 162 | 79 | 48 | 38 | 38 | 31 | 6 | 30/71 |
| 4e0e7eda | print_object | 145 | 31 | 20 | 14 | 14 | 10 | 4 | 9/24 |
| 8b3176c9 | print_object | 151 | 32 | 21 | 14 | 14 | 9 | 5 | 10/25 |
| 46edd25f | print_array | 156 | 32 | 22 | 14 | 14 | 9 | 5 | 10/25 |
| e1049b9f | print_array | 145 | 31 | 21 | 21 | 21 | 14 | 6 | 10/24 |
| 3500f37f | print_string_ptr | 151 | 35 | 25 | 2 | 2 | 1 | 1 | 10/28 |
| 90eee822 | parse_value | 156 | 70 | 63 | 30 | 29 | 24 | 5 | 7/61 |
| total | | 2108 | 695 | 484 | 243 | 242 | 181 | 56 | 180/499 |

- 242 of 243 failing tests (and all 56 misses) execute the changed function: the flag has about 100 % recall.
- It is about 30 % more selective than the static path (484 against 695 tests), and 180 of the 499 tests the model
  chose (36 %) do not execute the changed function at all.
- As a hard priority (executing tests first, then the model's order) the same budget catches 189 instead of 181
  failures (+8) in these commits: not enough alone, because the executing set (20-87 tests) is still larger than the
  budget (about 11-70 tests). As a model input it does more, below.
- Not selective for a function nearly every test uses (cJSON_Delete: 87 of 138).

Prototype, opt-in: `executed` feature provider (`src/tsel/modules/features/executed.py`, one registry line, a unit
test). It reads `coverage.json` ({commit: {test: 0/1}}) from the workspace folder; a commit or test without an entry
gets a blank, so nothing changes unless "executed" is added to `[modules] features` and a coverage file exists.
Rolling cJSON evaluation with the column (a 28th column) against the same run with the column left out:

| setting | caught | commits caught (all) | time share |
|---|--:|--:|--:|
| fixed 20 %, 27 columns | 424 | 132 (87) | 5.63 % |
| fixed 20 %, + executes_changed_function | 437 | 137 (92) | 5.73 % |
| average 5 %, 27 columns | 428 | 135 (98) | 4.76 % |
| average 5 %, + executes_changed_function | 467 | 142 (110) | 5.23 % |

Misses with the column in average mode: longer than budget 39 (was 53), below the cut 26 (was 51), not reached 7.
Caveats: coverage exists only for generated mutation commits (278 of the 425 held-out and the training changes in
earlier folds; real commits are blank), so this shows that the model uses the input where it is given, not what a
production run with coverage everywhere would catch. Average mode also spends 0.5 points more time (5.23 % against
4.76 %), so part of the gain is spending; the fixed 20 % result (+13 at +0.1 points) is the cleaner one. The flag
is measured on the parent version, i.e. it is available before the change is run.

## 3. Why some tests have no static path

The 10 unreached cJSON misses (all repeat failures, none generated): print_number negative/positive_reals (2 + 2 in two commits), json_patch spec/cjson_utils tests, in three real commits:

| commit | what it changes |
|---|---|
| 5f79170 "revert R_CFLAGS" | `Makefile` only |
| d75ded5 "fix double comparison" | `tests/readme_examples.c` only |
| 9cc1e7c merge of the changelog PR | `CHANGELOG.md` only |

No source entity is changed in them, so nothing can reach a test: the graph is right and there is no parser gap.
The failures are build/platform effects (floating-point printing and file paths on the collecting machine) that
show up whenever the build or test files change. Outside these commits the print_number tests do have a path when
the code they use changes (14 of 425 commits; the others change code they do not call). A parser fix would not
add a path to any of the 10. What would help is a rule, not a parser change: a change to build files
(Makefile, CMake) or tests only reaches "everything that failed recently" via the history inputs; not implemented here.

## Files

New: `src/tsel/modules/features/executed.py`, `tests/features/test_executed.py`,
`docs/evaluation/2026-12-06/missed_failures.md`, `docs/evaluation/2026-12-06/missed_failures_scripts/*.py`.
Changed: `src/tsel/registry.py` (one line). Nothing committed; README/MANUAL untouched. Full test suite: 581 tests OK.
