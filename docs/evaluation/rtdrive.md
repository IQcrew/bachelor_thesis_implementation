96 training and 24 held-out commits, 17 failures held out (7 new), 9 failing commits, 100 simulated changes; budget 20 % = 8.18e-05 s

## methods

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 1 % | 0.01 | 118.6 | 100 % | 0.003 s | 0.0113 s | 0.87 |
| model (xgboost) | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| model (logreg) | 14 of 17 | 6 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.14 | 7.8 | 16 % | 0.00047 s | 0.00825 s | 0.95 |
| fixed score only | 8 of 17 | 7 of 7 | 1 of 10 | 6 of 9 | 5 % | 0.08 | 7.3 | 28 % | 0.000828 s | 0.00885 s | 0.90 |
| random | 9.2 of 17 | 3.5 of 7 | 5.7 of 10 | 5.4 of 9 | 1 % | 0.02 | 48.7 | 5 % | 0.000149 s | 0.00457 s | 0.48 |
| failure rate | 17 of 17 | 7 of 7 | 10 of 10 | 9 of 9 | 3 % | 0.05 | 27.5 | 16 % | 0.000494 s | 0.00825 s | 0.94 |
| most recent failure | 13 of 17 | 3 of 7 | 10 of 10 | 7 of 9 | 1 % | 0.03 | 36.4 | 2 % | 6.93e-05 s | 0.00016 s | 0.95 |
| shortest first | 11 of 17 | 5 of 7 | 6 of 10 | 7 of 9 | 1 % | 0.01 | 81.0 | 15 % | 0.000443 s | 0.0082 s | 0.93 |

## budget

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

## min_failures

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 5 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 10 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 20 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| min_failures = 50 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |

## theta_lo

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| theta_lo = 0.001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 8 % | 0.15 | 7.5 | 15 % | 0.000455 s | 0.00822 s | 0.95 |
| theta_lo = 0.0001 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 4 % | 0.08 | 15.4 | 16 % | 0.000473 s | 0.00825 s | 0.95 |
| theta_lo = 0 | 15 of 17 | 7 of 7 | 8 of 10 | 7 of 9 | 1 % | 0.03 | 41.8 | 16 % | 0.000474 s | 0.00825 s | 0.95 |

## little_history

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

## inputs

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| without history | 5 of 17 | 5 of 7 | 0 of 10 | 4 of 9 | 4 % | 0.07 | 5.7 | 15 % | 0.00044 s | 0.00822 s | 0.93 |
| without static graph | 15 of 17 | 6 of 7 | 9 of 10 | 7 of 9 | 14 % | 0.23 | 4.6 | 15 % | 0.000452 s | 0.00822 s | 0.95 |
| balanced class weight | 12 of 17 | 4 of 7 | 8 of 10 | 6 of 9 | 20 % | 0.32 | 2.5 | 14 % | 0.000428 s | 0.00818 s | 0.85 |

## simulated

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

## exploration

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| only chosen runs + 0% random | 10 of 17 | 7 of 7 | 3 of 10 | 7 of 9 | 8 % | 0.14 | 5.5 | 28 % | 0.000827 s | 0.00885 s | 0.80 |
| only chosen runs + 5% random | 10.3 of 17 | 6.7 of 7 | 3.7 of 10 | 7.3 of 9 | 4 % | 0.07 | 11.5 | 31 % | 0.000939 s | 0.00931 s | 0.87 |
| only chosen runs + 10% random | 10.7 of 17 | 7 of 7 | 3.7 of 10 | 7 of 9 | 2 % | 0.05 | 18.0 | 29 % | 0.000884 s | 0.00876 s | 0.91 |
| only chosen runs + 20% random | 11.7 of 17 | 7 of 7 | 4.7 of 10 | 7.3 of 9 | 2 % | 0.03 | 28.0 | 35 % | 0.00105 s | 0.00875 s | 0.90 |
