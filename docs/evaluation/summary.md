# First evaluation of tsel (3 December 2026)

Measured with the input pre-processing off (`input_transform = "none"`). It is now on by default; see [preprocessing.md](preprocessing.md).

Full analysis with all comparisons, including the union with the statically reached tests and the proposed settings: [analysis.md](analysis.md). Fraction-of-tests tables: [fractions.md](fractions.md). The numbers below are from the first run. Full tables: `rtdrive.md`, `rtdrive_rolling.md`, `cjson_single.md`, `cjson_rolling.md` (and `.json`).

## How it was run

- `tsel evaluate`, language model off (so the relevance input is always missing). Budget 20 % of the median full-suite time unless a table says otherwise.
- Workspaces: copies of `ws_rtdrive` and `ws_cjson` with `tagger = "none"`; the rtdrive copy also has `isr_patterns = ["*_IRQHandler", "*_isr"]` and `register_block_forms = ["cast", "address"]`.
- Simulated failures are training rows only, made from training commits.
- **single**: train on the older commits, measure on the newest (rtdrive 20 %, cJSON 30 %). **rolling**: the last 80 % in consecutive blocks (rtdrive 8, cJSON 9), each trained only on the commits before it, results pooled.

```
tsel evaluate --ws <ws> --history examples/history/<p>.history.json --simulated examples/history/<p>.simulated.json --test-share 0.8 --blocks 8
```

## How much each number rests on

| Run | Failures held out | Newly failing | Failing commits |
|---|---|---|---|
| rtdrive single | 17 | 7 | 9 |
| rtdrive rolling | 62 | 23 | 35 |
| cJSON single | 1 | 1 | 1 |
| cJSON rolling | 20 | 6 | 8 (19 of the 20 failures fall into one block) |

cJSON single says nothing (one failure; its last 20 % has none). cJSON rolling rests on very few episodes. rtdrive rolling is the most informative. Nothing was repeated with other seeds for the model or the simulated sample, so small differences are noise.

## Main numbers (failures caught; newly failing in brackets; tests per change)

| Method | rtdrive single | rtdrive rolling | cJSON rolling |
|---|---|---|---|
| run all | 17 (7), 119 | 62 (23), 79 | 20 (6), 135 |
| model, xgboost | 14 (6), 6 | 49 (13), 4 | 0 (0), 0.5 |
| model, 25 % simulated, weight 0.5 | 14 (6), 5 | 57 (20), 4 | 6 (4), 6 |
| fixed score only | 8 (7), 7 | 29 (23), 7 | 7 (5), 8 |
| failure history only (failure rate) | 17 (7), 28 | 59 (22), 47 | 13 (4), 126 |
| random (mean of 10) | 9.2 (3.5), 49 | 47 (17), 53 | 7.5 (2.3), 104 |

## What was found

- **The tool leaves most of the budget unused.** `theta_lo = 0.01` cuts the campaign to a few tests, while the baselines fill the time. With `theta_lo = 0.0001` rtdrive rolling catches 60 of 62 with 30 tests, against 59 with 47 for the failure rate. On cJSON, even `theta_lo = 0` (9 of 20) stays behind the failure rate (13 of 20).
- **Newly failing tests**: the fixed score alone caught all of them on rtdrive (23 of 23, 7 of 7), the model fewer (13 of 23 without simulated failures). The fixed score misses most repeats.
- **Failure rate on rtdrive** gets new failures partly because a test with no runs starts at rate 0.5, and many rtdrive failures are in new tests.
- **Simulated failures help** where real failures are few: rtdrive rolling 49 to 57, cJSON rolling 0 to 6. On rtdrive single (many real failures in training) 25 % changes nothing. 25 % and 50 % give about the same; 10 % less; weight 0.5 or 1 matters little for xgboost.
- **min_failures**: 5 and 10 change nothing on rtdrive and help cJSON rolling (0 to 4 caught); 50 costs rtdrive rolling (49 to 35) and 20 a little (46). It was not combined with simulated failures.
- **Little history** (min_runs 20): on rtdrive rolling `bypass` catches fewer in total (29 of 62 against 49 to 51 for empty, median, mean) but all 23 newly failing (against 12 to 14). No difference worth reading on cJSON.
- **Exploration**: if only chosen tests run, rtdrive rolling drops from 49 to 29, and 20 % random tests bring it back only to 32. Chosen runs do not count as history (`usable()`), so the history stops growing. The model was not retrained inside this loop.
- **Inputs**: without history inputs rtdrive gets much worse (49 to 32). Without the static graph inputs it does not get worse (54).
- **Time and APFDc columns are not worth reading.** rtdrive tests take microseconds with a few slow system tests, cJSON failing tests can hit a 20 s timeout, and tests of risk 0.8 or more run even over the budget.

## Limits

- The settings were compared on the held-out commits, so a default picked from these numbers is tuned on test data. Pick on one project or on early blocks and report on the rest.
- One model per block, not updated after each commit as the real tool would be.
- Not built: language model in the evaluation, base model, history window variants, time of the tool itself. Simulated failures are in `tsel train` since then.
