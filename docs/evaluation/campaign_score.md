# Campaign score: first results (4 December 2026)

**Status: partial.** Measured with `tools/campaign_study.py` (rolling, as in [summary.md](summary.md)), final model, language model off, **overhead 0** (the code default of the builder; the workspace default `overhead_s = 0.5` was added afterwards and is *not* in these numbers). The rtdrive numbers are from the **old rtdrive history (`rtdrive_v1`)**; they change when the rebuilt history lands. The rebuilt rtdrive has not been run (its simulated file is being regenerated).

## Which failing tests the current (linear) rule dropped

Budget 20 % of the full-suite time; rtdrive_v1 has 62 failures, cJSON 20.

| project | not chosen | with risk >= 0.2 | reasons |
|---|---|---|---|
| rtdrive_v1 (old) | 3 | 1 | no functional change 1, risk below theta_lo 1, ranked below the cut 1 |
| cJSON | 13 | 0 | no functional change 6, risk below theta_lo 4, longer than the whole budget 3 |

At 5 %: rtdrive_v1 5 dropped (2 with risk >= 0.2), cJSON 15 (none). The one clear high-risk drop, `test_biquad_second_order_impulse` (risk 0.98, commit d4b10c8e), was dropped by the "no functional change" gate, not by the score. At 5 % a test of 1.2 us did not fit a budget of 0.88 us.

## Failures caught at 5 / 10 / 20 / 50 % budget

| score | rtdrive_v1 (of 62) | cJSON (of 20) |
|---|---|---|
| linear | 57 / 57 / 59 / 60 | 5 / 7 / 7 / 10 |
| duration^0.5 | 57 / 57 / 58 / 60 | 5 / 7 / 7 / 10 |
| hazard, p = 1 | 57 / 57 / 59 / 60 | 5 / 7 / 7 / 10 |
| hazard, p = 0.5 | 57 / 57 / 58 / 60 | 5 / 7 / 7 / 10 |
| risk^2 / duration | 57 / 57 / 58 / 60 | 5 / 7 / 7 / 10 |
| linear, always run risk >= 0.3 | 58 / 58 / 59 / 60 | 4 / 6 / 6 / 10 |
| linear, always run risk >= 0.5 | 57 / 57 / 59 / 60 | 5 / 7 / 7 / 10 |
| duration^0.5 + stretch 50 % (risk >= 0.3) | 57 / 58 / 58 / 60 | 4 / 7 / 6 / 10 |

Time of the chosen tests at 20 %, as % of the full suite: linear 11.2 % (rtdrive_v1) and 1.34 % (cJSON); always run risk >= 0.3: 19.8 % and 2.46 %.

Reading: the score changes at most one caught failure in either direction; most misses are decided before the ranking (no functional change, risk below theta_lo, test longer than the budget). cJSON has 8 failing commits and 19 of its 20 failures in one block, so it cannot separate the scores. Ranking by risk alone is clearly worse by APFDc (0.92 against 0.97 on rtdrive_v1, 0.54 against 0.70 on cJSON).

## To do

Rerun `tools/campaign_study.py` on the rebuilt rtdrive (more failures) and, for all three, include the overhead rows (`campaign_score` now has 17 rows, four with `overhead_s` 0.5 or 1 s).

## Average mode (4 December 2026)

Target = average share of suite time over the changes, not a budget per change. Offline replay of the saved predictions (`campaign_study/average_mode/summary.md`), lambda tuned on the last 100 held-out changes, overhead 0. Failures caught (achieved average share in brackets):

| project | target | fixed budget | fixed + stretch 1.0 | average mode | average mode, cap 3 x | fixed budget, same time as average |
|---|---|---|---|---|---|---|
| cJSON new (657 failures) | 5 % | 442 (1.7 %) | 451 (2.0 %) | 525 (4.8 %) | 471 (2.7 %) | 505 (4.8 %) |
| | 10 % | 477 (3.5 %) | 490 (3.7 %) | 577 (9.5 %) | 556 (7.2 %) | 571 (9.5 %) |
| | 20 % | 518 (5.7 %) | 559 (7.9 %) | 633 (19.7 %) | 621 (15.5 %) | 628 (19.7 %) |
| rtdrive new (807 failures) | 5 % | 718 (4.5 %) | 718 (4.5 %) | 699 (6.2 %) | 688 (3.5 %) | 729 (6.2 %) |
| | 10 % | 727 (4.8 %) | 727 (4.9 %) | 738 (11.7 %) | 716 (5.5 %) | 735 (11.7 %) |
| | 20 % | 737 (14.6 %) | 742 (15.2 %) | 753 (23.1 %) | 741 (15.4 %) | 752 (23.1 %) |

The fixed budget leaves much of its allowance unused, so it ends far below the target; the average mode meets it on cJSON and overshoots by 15 to 23 % on rtdrive. The median change uses much less than the target and a few use most of the suite (maximum 72 to 100 %; 6 to 16 % of the changes above 3 x the target). The target holds over hundreds of changes, not over a stretch of 50. Overhead 0.5 s is much worse in the average mode on these examples (tests of milliseconds). Real cJSON commits alone (20 failures) cannot separate the modes.

## Score search for average targets of 1 to 5 % (5 December 2026)

Offline replay (`campaign_study/average_mode/scores.md`, `scores_full.md`), new cJSON (657 failures) and new rtdrive (807), average mode, window 100, overhead 0 unless said.

- Plain linear (risk / duration) is best or within a few failures of best at every target from 1 to 5 %. Linear with an overhead of about one median test duration has the highest mean, but its lead is too small to count; hazard is practically tied. duration^0.5 and risk^2 are clearly behind, duration^0.75 slightly.
- Failures caught by linear, overhead 1 x median, at an achieved share of 2 / 3 / 5 %: cJSON 73.6 / 76.8 / 80.2 %, rtdrive 68.9 / 75.0 / 85.3 %. rtdrive cannot reach 1 % (its smallest result at a 1 % target is 1.7 %).
- At a configured target of 5 %: cJSON 525 of 657 caught at an average share of 4.8 % (90th percentile 19.9 %, maximum 72 %), rtdrive 699 of 807 at 6.3 %.
- A fixed overhead of 0.5 s is far worse on these examples (cJSON 210 of 657, rtdrive 243 of 807 at 5 %), because their median test takes 0.3 to 3 microseconds. It says nothing about projects whose tests take seconds. An overhead given relative to test durations behaves well; the right value for a real project needs its real startup cost.
- `gate_risk` 0.5, 0.8 or off gives the same counts here. A cap of 3 x the target gives about the same catch for less time on rtdrive and fewer failures at equal share on cJSON.
