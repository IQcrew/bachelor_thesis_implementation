96 training and 24 held-out commits, 17 failures held out (7 new), 9 failing commits, 100 simulated changes; budget 20 % = 8.18e-05 s

## methods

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

## together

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

## fractions by count

24 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 24 | 1 % | 8 % | 2 | 22 | 15 | 2808 | 8.3 % | 11.8 % | 98.7 % | 2 of 9 |
| 1 %: final output, reached tests first | 24 | 1 % | 8 % | 2 | 22 | 15 | 2808 | 8.3 % | 11.8 % | 98.7 % | 2 of 9 |
| 1 %: model without simulated | 24 | 1 % | 8 % | 2 | 22 | 15 | 2808 | 8.3 % | 11.8 % | 98.7 % | 2 of 9 |
| 1 %: fixed score only | 24 | 1 % | 8 % | 0 | 24 | 17 | 2806 | 0.0 % | 0.0 % | 98.6 % | 0 of 9 |
| 1 %: static analysis | 24 | 1 % | 8 % | 0 | 21 | 17 | 2809 | 0.0 % | 0.0 % | 98.7 % | 0 of 9 |
| 1 %: random | 24 | 1 % | 0 % | 0.2 | 23.8 | 16.8 | 2806.2 | 0.8 % | 1.2 % | 98.6 % | 0.2 of 9 |
| 1 %: failure rate | 24 | 1 % | 7 % | 5 | 19 | 12 | 2811 | 20.8 % | 29.4 % | 98.9 % | 5 of 9 |
| 1 %: most recent failure | 24 | 1 % | 0 % | 6 | 18 | 11 | 2812 | 25.0 % | 35.3 % | 99.0 % | 6 of 9 |
| 1 %: shortest first | 24 | 1 % | 0 % | 0 | 24 | 17 | 2806 | 0.0 % | 0.0 % | 98.6 % | 0 of 9 |
| 2 %: final output | 24 | 2 % | 14 % | 4 | 50 | 13 | 2780 | 7.4 % | 23.5 % | 97.8 % | 3 of 9 |
| 2 %: final output, reached tests first | 24 | 2 % | 14 % | 5 | 49 | 12 | 2781 | 9.3 % | 29.4 % | 97.9 % | 3 of 9 |
| 2 %: model without simulated | 24 | 2 % | 14 % | 4 | 50 | 13 | 2780 | 7.4 % | 23.5 % | 97.8 % | 3 of 9 |
| 2 %: fixed score only | 24 | 2 % | 14 % | 1 | 53 | 16 | 2777 | 1.9 % | 5.9 % | 97.6 % | 1 of 9 |
| 2 %: static analysis | 24 | 2 % | 14 % | 1 | 46 | 16 | 2784 | 2.1 % | 5.9 % | 97.8 % | 1 of 9 |
| 2 %: random | 24 | 2 % | 1 % | 0.6 | 53.4 | 16.4 | 2776.6 | 1.1 % | 3.5 % | 97.5 % | 0.6 of 9 |
| 2 %: failure rate | 24 | 2 % | 53 % | 6 | 48 | 11 | 2782 | 11.1 % | 35.3 % | 97.9 % | 5 of 9 |
| 2 %: most recent failure | 24 | 2 % | 0 % | 9 | 45 | 8 | 2785 | 16.7 % | 52.9 % | 98.1 % | 6 of 9 |
| 2 %: shortest first | 24 | 2 % | 0 % | 0 | 54 | 17 | 2776 | 0.0 % | 0.0 % | 97.5 % | 0 of 9 |
| 3 %: final output | 24 | 3 % | 15 % | 7 | 79 | 10 | 2751 | 8.1 % | 41.2 % | 96.9 % | 5 of 9 |
| 3 %: final output, reached tests first | 24 | 3 % | 15 % | 8 | 78 | 9 | 2752 | 9.3 % | 47.1 % | 96.9 % | 6 of 9 |
| 3 %: model without simulated | 24 | 3 % | 15 % | 7 | 79 | 10 | 2751 | 8.1 % | 41.2 % | 96.9 % | 5 of 9 |
| 3 %: fixed score only | 24 | 3 % | 14 % | 4 | 82 | 13 | 2748 | 4.7 % | 23.5 % | 96.7 % | 4 of 9 |
| 3 %: static analysis | 24 | 2 % | 14 % | 4 | 66 | 13 | 2764 | 5.7 % | 23.5 % | 97.2 % | 4 of 9 |
| 3 %: random | 24 | 3 % | 2 % | 0.7 | 85.3 | 16.3 | 2744.7 | 0.8 % | 4.1 % | 96.4 % | 0.7 of 9 |
| 3 %: failure rate | 24 | 3 % | 59 % | 6 | 80 | 11 | 2750 | 7.0 % | 35.3 % | 96.8 % | 5 of 9 |
| 3 %: most recent failure | 24 | 3 % | 0 % | 10 | 76 | 7 | 2754 | 11.6 % | 58.8 % | 97.1 % | 6 of 9 |
| 3 %: shortest first | 24 | 3 % | 0 % | 0 | 86 | 17 | 2744 | 0.0 % | 0.0 % | 96.4 % | 0 of 9 |
| 5 %: final output | 24 | 5 % | 17 % | 14 | 126 | 3 | 2704 | 10.0 % | 82.4 % | 95.5 % | 7 of 9 |
| 5 %: final output, reached tests first | 24 | 5 % | 16 % | 15 | 125 | 2 | 2705 | 10.7 % | 88.2 % | 95.5 % | 7 of 9 |
| 5 %: model without simulated | 24 | 5 % | 29 % | 14 | 126 | 3 | 2704 | 10.0 % | 82.4 % | 95.5 % | 7 of 9 |
| 5 %: fixed score only | 24 | 5 % | 15 % | 7 | 133 | 10 | 2697 | 5.0 % | 41.2 % | 95.0 % | 5 of 9 |
| 5 %: static analysis | 24 | 4 % | 15 % | 7 | 93 | 10 | 2737 | 7.0 % | 41.2 % | 96.4 % | 5 of 9 |
| 5 %: random | 24 | 5 % | 4 % | 1.1 | 138.9 | 15.9 | 2691.1 | 0.8 % | 6.5 % | 94.6 % | 1 of 9 |
| 5 %: failure rate | 24 | 5 % | 80 % | 9 | 131 | 8 | 2699 | 6.4 % | 52.9 % | 95.1 % | 6 of 9 |
| 5 %: most recent failure | 24 | 5 % | 2 % | 10 | 130 | 7 | 2700 | 7.1 % | 58.8 % | 95.2 % | 6 of 9 |
| 5 %: shortest first | 24 | 5 % | 0 % | 0 | 140 | 17 | 2690 | 0.0 % | 0.0 % | 94.5 % | 0 of 9 |
| 10 %: final output | 24 | 10 % | 76 % | 15 | 268 | 2 | 2562 | 5.3 % | 88.2 % | 90.5 % | 7 of 9 |
| 10 %: final output, reached tests first | 24 | 10 % | 49 % | 17 | 266 | 0 | 2564 | 6.0 % | 100.0 % | 90.7 % | 9 of 9 |
| 10 %: model without simulated | 24 | 10 % | 68 % | 16 | 267 | 1 | 2563 | 5.7 % | 94.1 % | 90.6 % | 8 of 9 |
| 10 %: fixed score only | 24 | 10 % | 17 % | 8 | 275 | 9 | 2555 | 2.8 % | 47.1 % | 90.0 % | 6 of 9 |
| 10 %: static analysis | 24 | 5 % | 17 % | 8 | 140 | 9 | 2690 | 5.4 % | 47.1 % | 94.8 % | 6 of 9 |
| 10 %: random | 24 | 10 % | 9 % | 1.8 | 281.2 | 15.2 | 2548.8 | 0.6 % | 10.6 % | 89.6 % | 1.7 of 9 |
| 10 %: failure rate | 24 | 10 % | 82 % | 15 | 268 | 2 | 2562 | 5.3 % | 88.2 % | 90.5 % | 8 of 9 |
| 10 %: most recent failure | 24 | 10 % | 2 % | 10 | 273 | 7 | 2557 | 3.5 % | 58.8 % | 90.2 % | 6 of 9 |
| 10 %: shortest first | 24 | 10 % | 0 % | 0 | 283 | 17 | 2547 | 0.0 % | 0.0 % | 89.5 % | 0 of 9 |
| 20 %: final output | 24 | 20 % | 84 % | 17 | 554 | 0 | 2276 | 3.0 % | 100.0 % | 80.5 % | 9 of 9 |
| 20 %: final output, reached tests first | 24 | 20 % | 84 % | 17 | 554 | 0 | 2276 | 3.0 % | 100.0 % | 80.5 % | 9 of 9 |
| 20 %: model without simulated | 24 | 20 % | 84 % | 17 | 554 | 0 | 2276 | 3.0 % | 100.0 % | 80.5 % | 9 of 9 |
| 20 %: fixed score only | 24 | 20 % | 68 % | 8 | 563 | 9 | 2267 | 1.4 % | 47.1 % | 79.9 % | 6 of 9 |
| 20 %: static analysis | 24 | 6 % | 68 % | 8 | 162 | 9 | 2668 | 4.7 % | 47.1 % | 94.0 % | 6 of 9 |
| 20 %: random | 24 | 20 % | 15 % | 3.3 | 567.7 | 13.7 | 2262.3 | 0.6 % | 19.4 % | 79.6 % | 2.8 of 9 |
| 20 %: failure rate | 24 | 20 % | 84 % | 17 | 554 | 0 | 2276 | 3.0 % | 100.0 % | 80.5 % | 9 of 9 |
| 20 %: most recent failure | 24 | 20 % | 2 % | 10 | 561 | 7 | 2269 | 1.8 % | 58.8 % | 80.0 % | 6 of 9 |
| 20 %: shortest first | 24 | 20 % | 0 % | 0 | 571 | 17 | 2259 | 0.0 % | 0.0 % | 79.3 % | 0 of 9 |
| 30 %: final output | 24 | 30 % | 84 % | 17 | 838 | 0 | 1992 | 2.0 % | 100.0 % | 70.6 % | 9 of 9 |
| 30 %: final output, reached tests first | 24 | 30 % | 84 % | 17 | 838 | 0 | 1992 | 2.0 % | 100.0 % | 70.6 % | 9 of 9 |
| 30 %: model without simulated | 24 | 30 % | 84 % | 17 | 838 | 0 | 1992 | 2.0 % | 100.0 % | 70.6 % | 9 of 9 |
| 30 %: fixed score only | 24 | 30 % | 68 % | 8 | 847 | 9 | 1983 | 0.9 % | 47.1 % | 69.9 % | 6 of 9 |
| 30 %: static analysis | 24 | 6 % | 68 % | 8 | 173 | 9 | 2657 | 4.4 % | 47.1 % | 93.6 % | 6 of 9 |
| 30 %: random | 24 | 30 % | 25 % | 4.8 | 850.2 | 12.2 | 1979.8 | 0.6 % | 28.2 % | 69.7 % | 3.6 of 9 |
| 30 %: failure rate | 24 | 30 % | 85 % | 17 | 838 | 0 | 1992 | 2.0 % | 100.0 % | 70.6 % | 9 of 9 |
| 30 %: most recent failure | 24 | 30 % | 3 % | 10 | 845 | 7 | 1985 | 1.2 % | 58.8 % | 70.1 % | 6 of 9 |
| 30 %: shortest first | 24 | 30 % | 0 % | 0 | 855 | 17 | 1975 | 0.0 % | 0.0 % | 69.4 % | 0 of 9 |
| 40 %: final output | 24 | 40 % | 84 % | 17 | 1122 | 0 | 1708 | 1.5 % | 100.0 % | 60.6 % | 9 of 9 |
| 40 %: final output, reached tests first | 24 | 40 % | 84 % | 17 | 1122 | 0 | 1708 | 1.5 % | 100.0 % | 60.6 % | 9 of 9 |
| 40 %: model without simulated | 24 | 40 % | 84 % | 17 | 1122 | 0 | 1708 | 1.5 % | 100.0 % | 60.6 % | 9 of 9 |
| 40 %: fixed score only | 24 | 40 % | 68 % | 12 | 1127 | 5 | 1703 | 1.1 % | 70.6 % | 60.2 % | 8 of 9 |
| 40 %: static analysis | 24 | 7 % | 68 % | 8 | 185 | 9 | 2645 | 4.1 % | 47.1 % | 93.2 % | 6 of 9 |
| 40 %: random | 24 | 40 % | 38 % | 6.3 | 1132.7 | 10.7 | 1697.3 | 0.6 % | 37.1 % | 59.8 % | 4.5 of 9 |
| 40 %: failure rate | 24 | 40 % | 85 % | 17 | 1122 | 0 | 1708 | 1.5 % | 100.0 % | 60.6 % | 9 of 9 |
| 40 %: most recent failure | 24 | 40 % | 3 % | 10 | 1129 | 7 | 1701 | 0.9 % | 58.8 % | 60.1 % | 6 of 9 |
| 40 %: shortest first | 24 | 40 % | 14 % | 5 | 1134 | 12 | 1696 | 0.4 % | 29.4 % | 59.7 % | 3 of 9 |
| 50 %: final output | 24 | 50 % | 84 % | 17 | 1403 | 0 | 1427 | 1.2 % | 100.0 % | 50.7 % | 9 of 9 |
| 50 %: final output, reached tests first | 24 | 50 % | 84 % | 17 | 1403 | 0 | 1427 | 1.2 % | 100.0 % | 50.7 % | 9 of 9 |
| 50 %: model without simulated | 24 | 50 % | 84 % | 17 | 1403 | 0 | 1427 | 1.2 % | 100.0 % | 50.7 % | 9 of 9 |
| 50 %: fixed score only | 24 | 50 % | 69 % | 14 | 1406 | 3 | 1424 | 1.0 % | 82.4 % | 50.5 % | 9 of 9 |
| 50 %: static analysis | 24 | 7 % | 68 % | 8 | 190 | 9 | 2640 | 4.0 % | 47.1 % | 93.0 % | 6 of 9 |
| 50 %: random | 24 | 50 % | 52 % | 7.9 | 1412.1 | 9.1 | 1417.9 | 0.6 % | 46.5 % | 50.1 % | 5.5 of 9 |
| 50 %: failure rate | 24 | 50 % | 85 % | 17 | 1403 | 0 | 1427 | 1.2 % | 100.0 % | 50.7 % | 9 of 9 |
| 50 %: most recent failure | 24 | 50 % | 16 % | 11 | 1409 | 6 | 1421 | 0.8 % | 64.7 % | 50.3 % | 6 of 9 |
| 50 %: shortest first | 24 | 50 % | 15 % | 10 | 1410 | 7 | 1420 | 0.7 % | 58.8 % | 50.2 % | 6 of 9 |
| 100 %: final output | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: final output, reached tests first | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: model without simulated | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: fixed score only | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: static analysis | 24 | 7 % | 68 % | 8 | 190 | 9 | 2640 | 4.0 % | 47.1 % | 93.0 % | 6 of 9 |
| 100 %: random | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: failure rate | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: most recent failure | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: shortest first | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |

## fractions by time

24 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 24 | 9 % | 15 % | 14 | 233 | 3 | 2597 | 5.7 % | 82.4 % | 91.7 % | 9 of 9 |
| 1 %: final output, reached tests first | 24 | 9 % | 15 % | 14 | 241 | 3 | 2589 | 5.5 % | 82.4 % | 91.4 % | 9 of 9 |
| 1 %: model without simulated | 24 | 9 % | 15 % | 14 | 248 | 3 | 2582 | 5.3 % | 82.4 % | 91.2 % | 9 of 9 |
| 1 %: fixed score only | 24 | 11 % | 15 % | 7 | 300 | 10 | 2530 | 2.3 % | 41.2 % | 89.1 % | 6 of 9 |
| 1 %: static analysis | 24 | 3 % | 14 % | 7 | 91 | 10 | 2739 | 7.1 % | 41.2 % | 96.5 % | 6 of 9 |
| 1 %: random | 24 | 10 % | 2 % | 1.6 | 282.2 | 15.4 | 2547.8 | 0.6 % | 9.4 % | 89.5 % | 1.5 of 9 |
| 1 %: failure rate | 24 | 6 % | 15 % | 8 | 171 | 9 | 2659 | 4.5 % | 47.1 % | 93.7 % | 6 of 9 |
| 1 %: most recent failure | 24 | 7 % | 1 % | 9 | 196 | 8 | 2634 | 4.4 % | 52.9 % | 92.8 % | 6 of 9 |
| 1 %: shortest first | 24 | 21 % | 2 % | 1 | 589 | 16 | 2241 | 0.2 % | 5.9 % | 78.7 % | 1 of 9 |
| 2 %: final output | 24 | 14 % | 15 % | 16 | 392 | 1 | 2438 | 3.9 % | 94.1 % | 86.2 % | 8 of 9 |
| 2 %: final output, reached tests first | 24 | 14 % | 16 % | 17 | 382 | 0 | 2448 | 4.3 % | 100.0 % | 86.6 % | 9 of 9 |
| 2 %: model without simulated | 24 | 16 % | 15 % | 16 | 441 | 1 | 2389 | 3.5 % | 94.1 % | 84.5 % | 8 of 9 |
| 2 %: fixed score only | 24 | 16 % | 15 % | 8 | 449 | 9 | 2381 | 1.8 % | 47.1 % | 83.9 % | 6 of 9 |
| 2 %: static analysis | 24 | 4 % | 15 % | 8 | 111 | 9 | 2719 | 6.7 % | 47.1 % | 95.8 % | 6 of 9 |
| 2 %: random | 24 | 17 % | 4 % | 3.2 | 488.6 | 13.8 | 2341.4 | 0.7 % | 18.8 % | 82.4 % | 2.7 of 9 |
| 2 %: failure rate | 24 | 9 % | 16 % | 14 | 241 | 3 | 2589 | 5.5 % | 82.4 % | 91.4 % | 8 of 9 |
| 2 %: most recent failure | 24 | 22 % | 3 % | 11 | 626 | 6 | 2204 | 1.7 % | 64.7 % | 77.8 % | 6 of 9 |
| 2 %: shortest first | 24 | 29 % | 3 % | 2 | 816 | 15 | 2014 | 0.2 % | 11.8 % | 70.8 % | 2 of 9 |
| 3 %: final output | 24 | 24 % | 16 % | 17 | 673 | 0 | 2157 | 2.5 % | 100.0 % | 76.4 % | 9 of 9 |
| 3 %: final output, reached tests first | 24 | 24 % | 16 % | 17 | 668 | 0 | 2162 | 2.5 % | 100.0 % | 76.5 % | 9 of 9 |
| 3 %: model without simulated | 24 | 25 % | 16 % | 16 | 685 | 1 | 2145 | 2.3 % | 94.1 % | 75.9 % | 8 of 9 |
| 3 %: fixed score only | 24 | 27 % | 16 % | 9 | 766 | 8 | 2064 | 1.2 % | 52.9 % | 72.8 % | 6 of 9 |
| 3 %: static analysis | 24 | 5 % | 15 % | 8 | 122 | 9 | 2708 | 6.2 % | 47.1 % | 95.4 % | 6 of 9 |
| 3 %: random | 24 | 23 % | 5 % | 4.2 | 648.3 | 12.8 | 2181.7 | 0.6 % | 24.7 % | 76.8 % | 3.6 of 9 |
| 3 %: failure rate | 24 | 11 % | 17 % | 15 | 310 | 2 | 2520 | 4.6 % | 88.2 % | 89.0 % | 8 of 9 |
| 3 %: most recent failure | 24 | 31 % | 4 % | 12 | 874 | 5 | 1956 | 1.4 % | 70.6 % | 69.1 % | 7 of 9 |
| 3 %: shortest first | 24 | 34 % | 4 % | 4 | 957 | 13 | 1873 | 0.4 % | 23.5 % | 65.9 % | 3 of 9 |
| 5 %: final output | 24 | 33 % | 18 % | 17 | 929 | 0 | 1901 | 1.8 % | 100.0 % | 67.4 % | 9 of 9 |
| 5 %: final output, reached tests first | 24 | 33 % | 18 % | 17 | 929 | 0 | 1901 | 1.8 % | 100.0 % | 67.4 % | 9 of 9 |
| 5 %: model without simulated | 24 | 34 % | 18 % | 17 | 958 | 0 | 1872 | 1.7 % | 100.0 % | 66.4 % | 9 of 9 |
| 5 %: fixed score only | 24 | 39 % | 18 % | 9 | 1091 | 8 | 1739 | 0.8 % | 52.9 % | 61.4 % | 6 of 9 |
| 5 %: static analysis | 24 | 5 % | 16 % | 8 | 143 | 9 | 2687 | 5.3 % | 47.1 % | 94.7 % | 6 of 9 |
| 5 %: random | 24 | 31 % | 6 % | 5.7 | 883 | 11.3 | 1947 | 0.6 % | 33.5 % | 68.6 % | 4.5 of 9 |
| 5 %: failure rate | 24 | 22 % | 18 % | 16 | 620 | 1 | 2210 | 2.5 % | 94.1 % | 78.2 % | 8 of 9 |
| 5 %: most recent failure | 24 | 40 % | 5 % | 12 | 1141 | 5 | 1689 | 1.0 % | 70.6 % | 59.7 % | 7 of 9 |
| 5 %: shortest first | 24 | 43 % | 5 % | 4 | 1214 | 13 | 1616 | 0.3 % | 23.5 % | 56.9 % | 3 of 9 |
| 10 %: final output | 24 | 45 % | 22 % | 17 | 1272 | 0 | 1558 | 1.3 % | 100.0 % | 55.3 % | 9 of 9 |
| 10 %: final output, reached tests first | 24 | 45 % | 22 % | 17 | 1272 | 0 | 1558 | 1.3 % | 100.0 % | 55.3 % | 9 of 9 |
| 10 %: model without simulated | 24 | 47 % | 22 % | 17 | 1322 | 0 | 1508 | 1.3 % | 100.0 % | 53.6 % | 9 of 9 |
| 10 %: fixed score only | 24 | 54 % | 21 % | 15 | 1513 | 2 | 1317 | 1.0 % | 88.2 % | 46.8 % | 9 of 9 |
| 10 %: static analysis | 24 | 6 % | 17 % | 8 | 170 | 9 | 2660 | 4.5 % | 47.1 % | 93.7 % | 6 of 9 |
| 10 %: random | 24 | 49 % | 12 % | 9.1 | 1395.8 | 7.9 | 1434.2 | 0.6 % | 53.5 % | 50.7 % | 6.6 of 9 |
| 10 %: failure rate | 24 | 38 % | 22 % | 16 | 1080 | 1 | 1750 | 1.5 % | 94.1 % | 62.0 % | 8 of 9 |
| 10 %: most recent failure | 24 | 48 % | 10 % | 12 | 1360 | 5 | 1470 | 0.9 % | 70.6 % | 52.1 % | 7 of 9 |
| 10 %: shortest first | 24 | 64 % | 21 % | 14 | 1820 | 3 | 1010 | 0.8 % | 82.4 % | 36.0 % | 9 of 9 |
| 20 %: final output | 24 | 72 % | 24 % | 17 | 2043 | 0 | 787 | 0.8 % | 100.0 % | 28.2 % | 9 of 9 |
| 20 %: final output, reached tests first | 24 | 72 % | 24 % | 17 | 2043 | 0 | 787 | 0.8 % | 100.0 % | 28.2 % | 9 of 9 |
| 20 %: model without simulated | 24 | 77 % | 24 % | 17 | 2169 | 0 | 661 | 0.8 % | 100.0 % | 23.8 % | 9 of 9 |
| 20 %: fixed score only | 24 | 80 % | 24 % | 15 | 2253 | 2 | 577 | 0.7 % | 88.2 % | 20.8 % | 9 of 9 |
| 20 %: static analysis | 24 | 7 % | 19 % | 8 | 180 | 9 | 2650 | 4.3 % | 47.1 % | 93.4 % | 6 of 9 |
| 20 %: random | 24 | 70 % | 16 % | 14 | 1972.9 | 3 | 857.1 | 0.7 % | 82.4 % | 30.6 % | 8.1 of 9 |
| 20 %: failure rate | 24 | 49 % | 25 % | 17 | 1385 | 0 | 1445 | 1.2 % | 100.0 % | 51.4 % | 9 of 9 |
| 20 %: most recent failure | 24 | 76 % | 23 % | 15 | 2137 | 2 | 693 | 0.7 % | 88.2 % | 24.9 % | 8 of 9 |
| 20 %: shortest first | 24 | 94 % | 22 % | 14 | 2663 | 3 | 167 | 0.5 % | 82.4 % | 6.4 % | 9 of 9 |
| 30 %: final output | 24 | 91 % | 26 % | 17 | 2566 | 0 | 264 | 0.7 % | 100.0 % | 9.9 % | 9 of 9 |
| 30 %: final output, reached tests first | 24 | 91 % | 26 % | 17 | 2566 | 0 | 264 | 0.7 % | 100.0 % | 9.9 % | 9 of 9 |
| 30 %: model without simulated | 24 | 90 % | 26 % | 17 | 2559 | 0 | 271 | 0.7 % | 100.0 % | 10.1 % | 9 of 9 |
| 30 %: fixed score only | 24 | 92 % | 26 % | 17 | 2602 | 0 | 228 | 0.6 % | 100.0 % | 8.6 % | 9 of 9 |
| 30 %: static analysis | 24 | 7 % | 19 % | 8 | 182 | 9 | 2648 | 4.2 % | 47.1 % | 93.3 % | 6 of 9 |
| 30 %: random | 24 | 85 % | 20 % | 16.5 | 2401.3 | 0.5 | 428.7 | 0.7 % | 97.1 % | 15.6 % | 8.5 of 9 |
| 30 %: failure rate | 24 | 69 % | 26 % | 17 | 1935 | 0 | 895 | 0.9 % | 100.0 % | 32.0 % | 9 of 9 |
| 30 %: most recent failure | 24 | 96 % | 26 % | 17 | 2726 | 0 | 104 | 0.6 % | 100.0 % | 4.3 % | 9 of 9 |
| 30 %: shortest first | 24 | 98 % | 25 % | 17 | 2772 | 0 | 58 | 0.6 % | 100.0 % | 2.6 % | 9 of 9 |
| 40 %: final output | 24 | 98 % | 27 % | 17 | 2773 | 0 | 57 | 0.6 % | 100.0 % | 2.6 % | 9 of 9 |
| 40 %: final output, reached tests first | 24 | 98 % | 27 % | 17 | 2773 | 0 | 57 | 0.6 % | 100.0 % | 2.6 % | 9 of 9 |
| 40 %: model without simulated | 24 | 98 % | 27 % | 17 | 2779 | 0 | 51 | 0.6 % | 100.0 % | 2.4 % | 9 of 9 |
| 40 %: fixed score only | 24 | 98 % | 27 % | 17 | 2785 | 0 | 45 | 0.6 % | 100.0 % | 2.2 % | 9 of 9 |
| 40 %: static analysis | 24 | 7 % | 19 % | 8 | 182 | 9 | 2648 | 4.2 % | 47.1 % | 93.3 % | 6 of 9 |
| 40 %: random | 24 | 95 % | 26 % | 17 | 2697.3 | 0 | 132.7 | 0.6 % | 100.0 % | 5.3 % | 9 of 9 |
| 40 %: failure rate | 24 | 89 % | 27 % | 17 | 2530 | 0 | 300 | 0.7 % | 100.0 % | 11.1 % | 9 of 9 |
| 40 %: most recent failure | 24 | 99 % | 27 % | 17 | 2789 | 0 | 41 | 0.6 % | 100.0 % | 2.0 % | 9 of 9 |
| 40 %: shortest first | 24 | 99 % | 27 % | 17 | 2792 | 0 | 38 | 0.6 % | 100.0 % | 1.9 % | 9 of 9 |
| 50 %: final output | 24 | 99 % | 48 % | 17 | 2799 | 0 | 31 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 50 %: final output, reached tests first | 24 | 99 % | 48 % | 17 | 2799 | 0 | 31 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 50 %: model without simulated | 24 | 99 % | 48 % | 17 | 2799 | 0 | 31 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 50 %: fixed score only | 24 | 99 % | 43 % | 17 | 2799 | 0 | 31 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 50 %: static analysis | 24 | 7 % | 36 % | 8 | 185 | 9 | 2645 | 4.1 % | 47.1 % | 93.2 % | 6 of 9 |
| 50 %: random | 24 | 96 % | 50 % | 16.9 | 2706.1 | 0.1 | 123.9 | 0.6 % | 99.4 % | 4.9 % | 9 of 9 |
| 50 %: failure rate | 24 | 92 % | 53 % | 17 | 2595 | 0 | 235 | 0.7 % | 100.0 % | 8.9 % | 9 of 9 |
| 50 %: most recent failure | 24 | 99 % | 33 % | 17 | 2800 | 0 | 30 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 50 %: shortest first | 24 | 99 % | 33 % | 17 | 2800 | 0 | 30 | 0.6 % | 100.0 % | 1.7 % | 9 of 9 |
| 100 %: final output | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: final output, reached tests first | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: model without simulated | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: fixed score only | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: static analysis | 24 | 7 % | 68 % | 8 | 190 | 9 | 2640 | 4.0 % | 47.1 % | 93.0 % | 6 of 9 |
| 100 %: random | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: failure rate | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: most recent failure | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |
| 100 %: shortest first | 24 | 100 % | 100 % | 17 | 2830 | 0 | 0 | 0.6 % | 100.0 % | 0.6 % | 9 of 9 |

## exploration

24 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 14 of 17 | 6 of 7 | 8 of 10 | 6 of 9 | 10 % | 0.18 | 5.8 | 15 % | 0.000444 s | 0.00818 s | 0.95 |
| only chosen runs + 0% random | 10 of 17 | 7 of 7 | 3 of 10 | 7 of 9 | 8 % | 0.14 | 5.5 | 28 % | 0.000827 s | 0.00885 s | 0.80 |
| only chosen runs + 5% random | 10.3 of 17 | 6.7 of 7 | 3.7 of 10 | 7.3 of 9 | 4 % | 0.07 | 11.5 | 31 % | 0.000939 s | 0.00931 s | 0.87 |
| only chosen runs + 10% random | 10.7 of 17 | 7 of 7 | 3.7 of 10 | 7 of 9 | 2 % | 0.05 | 18.0 | 29 % | 0.000884 s | 0.00876 s | 0.91 |
| only chosen runs + 20% random | 11.7 of 17 | 7 of 7 | 4.7 of 10 | 7.3 of 9 | 2 % | 0.03 | 28.0 | 35 % | 0.00105 s | 0.00875 s | 0.90 |
