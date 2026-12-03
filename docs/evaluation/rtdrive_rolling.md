8 blocks over the last 96 commits (first one trained on 24), failures per block 3 10 3 12 3 14 13 4, 62 failures held out (23 new), 35 failing commits, 237 simulated changes; budget 20 % = 3.52e-06 to 8.26e-05 s

## methods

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

## budget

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

## min_failures

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 5 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 10 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 20 | 46 of 62 | 15 of 23 | 31 of 39 | 26 of 35 | 13 % | 0.22 | 3.7 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| min_failures = 50 | 35 of 62 | 20 of 23 | 15 of 39 | 19 of 35 | 5 % | 0.10 | 6.7 | 11 % | 0.000117 s | 0.00822 s | 0.97 |

## theta_lo

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| theta_lo = 0.001 | 56 of 62 | 19 of 23 | 37 of 39 | 32 of 35 | 8 % | 0.15 | 7.1 | 11 % | 0.00012 s | 0.00822 s | 0.97 |
| theta_lo = 0.0001 | 60 of 62 | 23 of 23 | 37 of 39 | 33 of 35 | 2 % | 0.04 | 30.4 | 12 % | 0.000134 s | 0.00825 s | 0.97 |
| theta_lo = 0 | 60 of 62 | 23 of 23 | 37 of 39 | 33 of 35 | 1 % | 0.02 | 52.7 | 13 % | 0.000138 s | 0.00823 s | 0.97 |

## little_history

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

## inputs

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| without history | 32 of 62 | 18 of 23 | 14 of 39 | 22 of 35 | 2 % | 0.04 | 16.6 | 11 % | 0.000118 s | 0.00822 s | 0.96 |
| without static graph | 54 of 62 | 16 of 23 | 38 of 39 | 31 of 35 | 15 % | 0.25 | 3.8 | 11 % | 0.000118 s | 0.00822 s | 0.97 |
| balanced class weight | 40 of 62 | 8 of 23 | 32 of 39 | 23 of 35 | 22 % | 0.32 | 1.9 | 10 % | 0.00011 s | 0.00818 s | 0.95 |

## together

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

## simulated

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

## fractions by count

96 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 96 | 1 % | 6 % | 10 | 86 | 52 | 7479 | 10.4 % | 16.1 % | 98.2 % | 10 of 35 |
| 1 %: final output, reached tests first | 96 | 1 % | 6 % | 10 | 86 | 52 | 7479 | 10.4 % | 16.1 % | 98.2 % | 10 of 35 |
| 1 %: model without simulated | 96 | 1 % | 6 % | 8 | 88 | 54 | 7477 | 8.3 % | 12.9 % | 98.1 % | 8 of 35 |
| 1 %: fixed score only | 96 | 1 % | 6 % | 6 | 90 | 56 | 7475 | 6.2 % | 9.7 % | 98.1 % | 6 of 35 |
| 1 %: static analysis | 96 | 1 % | 6 % | 6 | 84 | 56 | 7481 | 6.7 % | 9.7 % | 98.2 % | 6 of 35 |
| 1 %: random | 96 | 1 % | 1 % | 0.9 | 95.1 | 61.1 | 7469.9 | 0.9 % | 1.5 % | 98.0 % | 0.9 of 35 |
| 1 %: failure rate | 96 | 1 % | 5 % | 9 | 87 | 53 | 7478 | 9.4 % | 14.5 % | 98.2 % | 9 of 35 |
| 1 %: most recent failure | 96 | 1 % | 0 % | 23 | 73 | 39 | 7492 | 24.0 % | 37.1 % | 98.5 % | 23 of 35 |
| 1 %: shortest first | 96 | 1 % | 0 % | 0 | 96 | 62 | 7469 | 0.0 % | 0.0 % | 97.9 % | 0 of 35 |
| 2 %: final output | 96 | 2 % | 19 % | 19 | 133 | 43 | 7432 | 12.5 % | 30.6 % | 97.7 % | 16 of 35 |
| 2 %: final output, reached tests first | 96 | 2 % | 10 % | 17 | 135 | 45 | 7430 | 11.2 % | 27.4 % | 97.6 % | 14 of 35 |
| 2 %: model without simulated | 96 | 2 % | 10 % | 16 | 136 | 46 | 7429 | 10.5 % | 25.8 % | 97.6 % | 14 of 35 |
| 2 %: fixed score only | 96 | 2 % | 10 % | 10 | 142 | 52 | 7423 | 6.6 % | 16.1 % | 97.5 % | 8 of 35 |
| 2 %: static analysis | 96 | 2 % | 10 % | 10 | 128 | 52 | 7437 | 7.2 % | 16.1 % | 97.6 % | 8 of 35 |
| 2 %: random | 96 | 2 % | 2 % | 1.5 | 150.5 | 60.5 | 7414.5 | 1.0 % | 2.4 % | 97.2 % | 1.5 of 35 |
| 2 %: failure rate | 96 | 2 % | 37 % | 12 | 140 | 50 | 7425 | 7.9 % | 19.4 % | 97.5 % | 11 of 35 |
| 2 %: most recent failure | 96 | 2 % | 0 % | 29 | 123 | 33 | 7442 | 19.1 % | 46.8 % | 98.0 % | 23 of 35 |
| 2 %: shortest first | 96 | 2 % | 0 % | 0 | 152 | 62 | 7413 | 0.0 % | 0.0 % | 97.2 % | 0 of 35 |
| 3 %: final output | 96 | 3 % | 19 % | 31 | 198 | 31 | 7367 | 13.5 % | 50.0 % | 97.0 % | 24 of 35 |
| 3 %: final output, reached tests first | 96 | 3 % | 11 % | 27 | 202 | 35 | 7363 | 11.8 % | 43.5 % | 96.9 % | 22 of 35 |
| 3 %: model without simulated | 96 | 3 % | 11 % | 27 | 202 | 35 | 7363 | 11.8 % | 43.5 % | 96.9 % | 22 of 35 |
| 3 %: fixed score only | 96 | 3 % | 10 % | 14 | 215 | 48 | 7350 | 6.1 % | 22.6 % | 96.6 % | 11 of 35 |
| 3 %: static analysis | 96 | 3 % | 10 % | 14 | 177 | 48 | 7388 | 7.3 % | 22.6 % | 97.0 % | 11 of 35 |
| 3 %: random | 96 | 3 % | 2 % | 2.5 | 226.5 | 59.5 | 7338.5 | 1.1 % | 4.0 % | 96.3 % | 2.4 of 35 |
| 3 %: failure rate | 96 | 3 % | 41 % | 14 | 215 | 48 | 7350 | 6.1 % | 22.6 % | 96.6 % | 13 of 35 |
| 3 %: most recent failure | 96 | 3 % | 1 % | 35 | 194 | 27 | 7371 | 15.3 % | 56.5 % | 97.1 % | 23 of 35 |
| 3 %: shortest first | 96 | 3 % | 0 % | 0 | 229 | 62 | 7336 | 0.0 % | 0.0 % | 96.2 % | 0 of 35 |
| 5 %: final output | 96 | 5 % | 21 % | 52 | 328 | 10 | 7237 | 13.7 % | 83.9 % | 95.6 % | 31 of 35 |
| 5 %: final output, reached tests first | 96 | 5 % | 12 % | 46 | 334 | 16 | 7231 | 12.1 % | 74.2 % | 95.4 % | 26 of 35 |
| 5 %: model without simulated | 96 | 5 % | 24 % | 50 | 330 | 12 | 7235 | 13.2 % | 80.6 % | 95.5 % | 31 of 35 |
| 5 %: fixed score only | 96 | 5 % | 11 % | 19 | 361 | 43 | 7204 | 5.0 % | 30.6 % | 94.7 % | 13 of 35 |
| 5 %: static analysis | 96 | 4 % | 11 % | 19 | 263 | 43 | 7302 | 6.7 % | 30.6 % | 96.0 % | 13 of 35 |
| 5 %: random | 96 | 5 % | 5 % | 3.9 | 376.1 | 58.1 | 7188.9 | 1.0 % | 6.3 % | 94.3 % | 3.7 of 35 |
| 5 %: failure rate | 96 | 5 % | 56 % | 25 | 355 | 37 | 7210 | 6.6 % | 40.3 % | 94.9 % | 18 of 35 |
| 5 %: most recent failure | 96 | 5 % | 2 % | 39 | 341 | 23 | 7224 | 10.3 % | 62.9 % | 95.2 % | 23 of 35 |
| 5 %: shortest first | 96 | 5 % | 0 % | 3 | 377 | 59 | 7188 | 0.8 % | 4.8 % | 94.3 % | 3 of 35 |
| 10 %: final output | 96 | 10 % | 58 % | 60 | 702 | 2 | 6863 | 7.9 % | 96.8 % | 90.8 % | 33 of 35 |
| 10 %: final output, reached tests first | 96 | 10 % | 43 % | 60 | 702 | 2 | 6863 | 7.9 % | 96.8 % | 90.8 % | 33 of 35 |
| 10 %: model without simulated | 96 | 10 % | 48 % | 57 | 705 | 5 | 6860 | 7.5 % | 91.9 % | 90.7 % | 33 of 35 |
| 10 %: fixed score only | 96 | 10 % | 12 % | 27 | 735 | 35 | 6830 | 3.5 % | 43.5 % | 89.9 % | 19 of 35 |
| 10 %: static analysis | 96 | 6 % | 12 % | 25 | 398 | 37 | 7167 | 5.9 % | 40.3 % | 94.3 % | 17 of 35 |
| 10 %: random | 96 | 10 % | 9 % | 6.9 | 755.1 | 55.1 | 6809.9 | 0.9 % | 11.1 % | 89.4 % | 6.5 of 35 |
| 10 %: failure rate | 96 | 10 % | 57 % | 42 | 720 | 20 | 6845 | 5.5 % | 67.7 % | 90.3 % | 25 of 35 |
| 10 %: most recent failure | 96 | 10 % | 2 % | 39 | 723 | 23 | 6842 | 5.1 % | 62.9 % | 90.2 % | 23 of 35 |
| 10 %: shortest first | 96 | 10 % | 0 % | 9 | 753 | 53 | 6812 | 1.2 % | 14.5 % | 89.4 % | 6 of 35 |
| 20 %: final output | 96 | 20 % | 59 % | 62 | 1465 | 0 | 6100 | 4.1 % | 100.0 % | 80.8 % | 35 of 35 |
| 20 %: final output, reached tests first | 96 | 20 % | 59 % | 62 | 1465 | 0 | 6100 | 4.1 % | 100.0 % | 80.8 % | 35 of 35 |
| 20 %: model without simulated | 96 | 20 % | 59 % | 62 | 1465 | 0 | 6100 | 4.1 % | 100.0 % | 80.8 % | 35 of 35 |
| 20 %: fixed score only | 96 | 20 % | 48 % | 40 | 1487 | 22 | 6078 | 2.6 % | 64.5 % | 80.2 % | 25 of 35 |
| 20 %: static analysis | 96 | 7 % | 48 % | 27 | 521 | 35 | 7044 | 4.9 % | 43.5 % | 92.7 % | 18 of 35 |
| 20 %: random | 96 | 20 % | 17 % | 14.5 | 1512.5 | 47.5 | 6052.5 | 0.9 % | 23.4 % | 79.5 % | 12.7 of 35 |
| 20 %: failure rate | 96 | 20 % | 59 % | 58 | 1469 | 4 | 6096 | 3.8 % | 93.5 % | 80.7 % | 33 of 35 |
| 20 %: most recent failure | 96 | 20 % | 2 % | 40 | 1487 | 22 | 6078 | 2.6 % | 64.5 % | 80.2 % | 24 of 35 |
| 20 %: shortest first | 96 | 20 % | 1 % | 23 | 1504 | 39 | 6061 | 1.5 % | 37.1 % | 79.8 % | 14 of 35 |
| 30 %: final output | 96 | 30 % | 60 % | 62 | 2228 | 0 | 5337 | 2.7 % | 100.0 % | 70.8 % | 35 of 35 |
| 30 %: final output, reached tests first | 96 | 30 % | 60 % | 62 | 2228 | 0 | 5337 | 2.7 % | 100.0 % | 70.8 % | 35 of 35 |
| 30 %: model without simulated | 96 | 30 % | 60 % | 62 | 2228 | 0 | 5337 | 2.7 % | 100.0 % | 70.8 % | 35 of 35 |
| 30 %: fixed score only | 96 | 30 % | 48 % | 41 | 2249 | 21 | 5316 | 1.8 % | 66.1 % | 70.2 % | 25 of 35 |
| 30 %: static analysis | 96 | 8 % | 48 % | 28 | 614 | 34 | 6951 | 4.4 % | 45.2 % | 91.5 % | 18 of 35 |
| 30 %: random | 96 | 30 % | 26 % | 20.3 | 2269.7 | 41.7 | 5295.3 | 0.9 % | 32.7 % | 69.7 % | 16.6 of 35 |
| 30 %: failure rate | 96 | 30 % | 60 % | 62 | 2228 | 0 | 5337 | 2.7 % | 100.0 % | 70.8 % | 35 of 35 |
| 30 %: most recent failure | 96 | 30 % | 3 % | 47 | 2243 | 15 | 5322 | 2.1 % | 75.8 % | 70.4 % | 28 of 35 |
| 30 %: shortest first | 96 | 30 % | 1 % | 24 | 2266 | 38 | 5299 | 1.0 % | 38.7 % | 69.8 % | 15 of 35 |
| 40 %: final output | 96 | 40 % | 60 % | 62 | 2990 | 0 | 4575 | 2.0 % | 100.0 % | 60.8 % | 35 of 35 |
| 40 %: final output, reached tests first | 96 | 40 % | 60 % | 62 | 2990 | 0 | 4575 | 2.0 % | 100.0 % | 60.8 % | 35 of 35 |
| 40 %: model without simulated | 96 | 40 % | 60 % | 62 | 2990 | 0 | 4575 | 2.0 % | 100.0 % | 60.8 % | 35 of 35 |
| 40 %: fixed score only | 96 | 40 % | 49 % | 48 | 3004 | 14 | 4561 | 1.6 % | 77.4 % | 60.4 % | 29 of 35 |
| 40 %: static analysis | 96 | 9 % | 48 % | 29 | 665 | 33 | 6900 | 4.2 % | 46.8 % | 90.8 % | 19 of 35 |
| 40 %: random | 96 | 40 % | 38 % | 25.3 | 3026.7 | 36.7 | 4538.3 | 0.8 % | 40.8 % | 59.8 % | 19.6 of 35 |
| 40 %: failure rate | 96 | 40 % | 60 % | 62 | 2990 | 0 | 4575 | 2.0 % | 100.0 % | 60.8 % | 35 of 35 |
| 40 %: most recent failure | 96 | 40 % | 3 % | 47 | 3005 | 15 | 4560 | 1.5 % | 75.8 % | 60.4 % | 28 of 35 |
| 40 %: shortest first | 96 | 40 % | 11 % | 35 | 3017 | 27 | 4548 | 1.1 % | 56.5 % | 60.1 % | 22 of 35 |
| 50 %: final output | 96 | 50 % | 60 % | 62 | 3750 | 0 | 3815 | 1.6 % | 100.0 % | 50.8 % | 35 of 35 |
| 50 %: final output, reached tests first | 96 | 50 % | 60 % | 62 | 3750 | 0 | 3815 | 1.6 % | 100.0 % | 50.8 % | 35 of 35 |
| 50 %: model without simulated | 96 | 50 % | 60 % | 62 | 3750 | 0 | 3815 | 1.6 % | 100.0 % | 50.8 % | 35 of 35 |
| 50 %: fixed score only | 96 | 50 % | 49 % | 50 | 3762 | 12 | 3803 | 1.3 % | 80.6 % | 50.5 % | 30 of 35 |
| 50 %: static analysis | 96 | 9 % | 48 % | 29 | 675 | 33 | 6890 | 4.1 % | 46.8 % | 90.7 % | 19 of 35 |
| 50 %: random | 96 | 50 % | 51 % | 30.9 | 3781.1 | 31.1 | 3783.9 | 0.8 % | 49.8 % | 50.0 % | 23 of 35 |
| 50 %: failure rate | 96 | 50 % | 61 % | 62 | 3750 | 0 | 3815 | 1.6 % | 100.0 % | 50.8 % | 35 of 35 |
| 50 %: most recent failure | 96 | 50 % | 13 % | 51 | 3761 | 11 | 3804 | 1.3 % | 82.3 % | 50.5 % | 30 of 35 |
| 50 %: shortest first | 96 | 50 % | 11 % | 41 | 3771 | 21 | 3794 | 1.1 % | 66.1 % | 50.3 % | 25 of 35 |
| 100 %: final output | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: final output, reached tests first | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: model without simulated | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: fixed score only | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: static analysis | 96 | 9 % | 48 % | 29 | 675 | 33 | 6890 | 4.1 % | 46.8 % | 90.7 % | 19 of 35 |
| 100 %: random | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: failure rate | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: most recent failure | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: shortest first | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |

## fractions by time

96 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 96 | 7 % | 11 % | 55 | 483 | 7 | 7082 | 10.2 % | 88.7 % | 93.6 % | 35 of 35 |
| 1 %: final output, reached tests first | 96 | 7 % | 11 % | 51 | 490 | 11 | 7075 | 9.4 % | 82.3 % | 93.4 % | 31 of 35 |
| 1 %: model without simulated | 96 | 7 % | 11 % | 52 | 507 | 10 | 7058 | 9.3 % | 83.9 % | 93.2 % | 35 of 35 |
| 1 %: fixed score only | 96 | 8 % | 10 % | 21 | 576 | 41 | 6989 | 3.5 % | 33.9 % | 91.9 % | 15 of 35 |
| 1 %: static analysis | 96 | 4 % | 10 % | 21 | 273 | 41 | 7292 | 7.1 % | 33.9 % | 95.9 % | 15 of 35 |
| 1 %: random | 96 | 8 % | 1 % | 5 | 568.5 | 57 | 6996.5 | 0.9 % | 8.1 % | 91.8 % | 4.8 of 35 |
| 1 %: failure rate | 96 | 6 % | 10 % | 24 | 438 | 38 | 7127 | 5.2 % | 38.7 % | 93.8 % | 18 of 35 |
| 1 %: most recent failure | 96 | 6 % | 1 % | 37 | 452 | 25 | 7113 | 7.6 % | 59.7 % | 93.7 % | 23 of 35 |
| 1 %: shortest first | 96 | 12 % | 2 % | 4 | 881 | 58 | 6684 | 0.5 % | 6.5 % | 87.7 % | 4 of 35 |
| 2 %: final output | 96 | 13 % | 12 % | 61 | 940 | 1 | 6625 | 6.1 % | 98.4 % | 87.7 % | 35 of 35 |
| 2 %: final output, reached tests first | 96 | 13 % | 12 % | 60 | 938 | 2 | 6627 | 6.0 % | 96.8 % | 87.7 % | 34 of 35 |
| 2 %: model without simulated | 96 | 14 % | 11 % | 59 | 972 | 3 | 6593 | 5.7 % | 95.2 % | 87.2 % | 34 of 35 |
| 2 %: fixed score only | 96 | 14 % | 11 % | 28 | 1032 | 34 | 6533 | 2.6 % | 45.2 % | 86.0 % | 19 of 35 |
| 2 %: static analysis | 96 | 5 % | 11 % | 27 | 384 | 35 | 7181 | 6.6 % | 43.5 % | 94.5 % | 18 of 35 |
| 2 %: random | 96 | 14 % | 3 % | 10.4 | 1086.3 | 51.6 | 6478.7 | 0.9 % | 16.8 % | 85.1 % | 9.5 of 35 |
| 2 %: failure rate | 96 | 11 % | 11 % | 45 | 793 | 17 | 6772 | 5.4 % | 72.6 % | 89.4 % | 29 of 35 |
| 2 %: most recent failure | 96 | 16 % | 3 % | 39 | 1196 | 23 | 6369 | 3.2 % | 62.9 % | 84.0 % | 23 of 35 |
| 2 %: shortest first | 96 | 19 % | 2 % | 14 | 1435 | 48 | 6130 | 1.0 % | 22.6 % | 80.6 % | 13 of 35 |
| 3 %: final output | 96 | 21 % | 12 % | 62 | 1519 | 0 | 6046 | 3.9 % | 100.0 % | 80.1 % | 35 of 35 |
| 3 %: final output, reached tests first | 96 | 21 % | 12 % | 62 | 1524 | 0 | 6041 | 3.9 % | 100.0 % | 80.0 % | 35 of 35 |
| 3 %: model without simulated | 96 | 20 % | 12 % | 61 | 1477 | 1 | 6088 | 4.0 % | 98.4 % | 80.6 % | 34 of 35 |
| 3 %: fixed score only | 96 | 22 % | 12 % | 38 | 1657 | 24 | 5908 | 2.2 % | 61.3 % | 78.0 % | 25 of 35 |
| 3 %: static analysis | 96 | 6 % | 11 % | 27 | 451 | 35 | 7114 | 5.6 % | 43.5 % | 93.6 % | 18 of 35 |
| 3 %: random | 96 | 20 % | 4 % | 13.8 | 1549.7 | 48.2 | 6015.3 | 0.9 % | 22.3 % | 79.0 % | 12.3 of 35 |
| 3 %: failure rate | 96 | 15 % | 12 % | 54 | 1123 | 8 | 6442 | 4.6 % | 87.1 % | 85.2 % | 32 of 35 |
| 3 %: most recent failure | 96 | 23 % | 3 % | 42 | 1743 | 20 | 5822 | 2.4 % | 67.7 % | 76.9 % | 25 of 35 |
| 3 %: shortest first | 96 | 25 % | 3 % | 27 | 1890 | 35 | 5675 | 1.4 % | 43.5 % | 74.8 % | 17 of 35 |
| 5 %: final output | 96 | 32 % | 14 % | 62 | 2385 | 0 | 5180 | 2.5 % | 100.0 % | 68.7 % | 35 of 35 |
| 5 %: final output, reached tests first | 96 | 32 % | 14 % | 62 | 2385 | 0 | 5180 | 2.5 % | 100.0 % | 68.7 % | 35 of 35 |
| 5 %: model without simulated | 96 | 33 % | 13 % | 62 | 2475 | 0 | 5090 | 2.4 % | 100.0 % | 67.5 % | 35 of 35 |
| 5 %: fixed score only | 96 | 35 % | 13 % | 42 | 2617 | 20 | 4948 | 1.6 % | 67.7 % | 65.4 % | 25 of 35 |
| 5 %: static analysis | 96 | 8 % | 12 % | 28 | 570 | 34 | 6995 | 4.7 % | 45.2 % | 92.1 % | 18 of 35 |
| 5 %: random | 96 | 32 % | 5 % | 21.9 | 2395.4 | 40.1 | 5169.6 | 0.9 % | 35.3 % | 68.1 % | 18.2 of 35 |
| 5 %: failure rate | 96 | 27 % | 14 % | 61 | 2034 | 1 | 5531 | 2.9 % | 98.4 % | 73.3 % | 34 of 35 |
| 5 %: most recent failure | 96 | 35 % | 5 % | 48 | 2636 | 14 | 4929 | 1.8 % | 77.4 % | 65.3 % | 29 of 35 |
| 5 %: shortest first | 96 | 37 % | 4 % | 29 | 2813 | 33 | 4752 | 1.0 % | 46.8 % | 62.7 % | 19 of 35 |
| 10 %: final output | 96 | 57 % | 17 % | 62 | 4262 | 0 | 3303 | 1.4 % | 100.0 % | 44.1 % | 35 of 35 |
| 10 %: final output, reached tests first | 96 | 57 % | 17 % | 62 | 4262 | 0 | 3303 | 1.4 % | 100.0 % | 44.1 % | 35 of 35 |
| 10 %: model without simulated | 96 | 59 % | 16 % | 62 | 4440 | 0 | 3125 | 1.4 % | 100.0 % | 41.8 % | 35 of 35 |
| 10 %: fixed score only | 96 | 61 % | 16 % | 56 | 4587 | 6 | 2978 | 1.2 % | 90.3 % | 39.8 % | 34 of 35 |
| 10 %: static analysis | 96 | 9 % | 12 % | 29 | 655 | 33 | 6910 | 4.2 % | 46.8 % | 91.0 % | 19 of 35 |
| 10 %: random | 96 | 57 % | 10 % | 39.1 | 4326.3 | 22.9 | 3238.7 | 0.9 % | 63.1 % | 43.0 % | 28.7 of 35 |
| 10 %: failure rate | 96 | 52 % | 17 % | 61 | 3917 | 1 | 3648 | 1.5 % | 98.4 % | 48.6 % | 34 of 35 |
| 10 %: most recent failure | 96 | 59 % | 8 % | 55 | 4417 | 7 | 3148 | 1.2 % | 88.7 % | 42.0 % | 33 of 35 |
| 10 %: shortest first | 96 | 66 % | 16 % | 53 | 4968 | 9 | 2597 | 1.1 % | 85.5 % | 34.7 % | 34 of 35 |
| 20 %: final output | 96 | 88 % | 19 % | 62 | 6633 | 0 | 932 | 0.9 % | 100.0 % | 13.0 % | 35 of 35 |
| 20 %: final output, reached tests first | 96 | 88 % | 19 % | 62 | 6633 | 0 | 932 | 0.9 % | 100.0 % | 13.0 % | 35 of 35 |
| 20 %: model without simulated | 96 | 90 % | 19 % | 62 | 6830 | 0 | 735 | 0.9 % | 100.0 % | 10.4 % | 35 of 35 |
| 20 %: fixed score only | 96 | 91 % | 19 % | 60 | 6866 | 2 | 699 | 0.9 % | 96.8 % | 10.0 % | 35 of 35 |
| 20 %: static analysis | 96 | 9 % | 14 % | 29 | 665 | 33 | 6900 | 4.2 % | 46.8 % | 90.8 % | 19 of 35 |
| 20 %: random | 96 | 86 % | 14 % | 57.4 | 6523.3 | 4.6 | 1041.7 | 0.9 % | 92.6 % | 14.4 % | 34 of 35 |
| 20 %: failure rate | 96 | 78 % | 20 % | 62 | 5913 | 0 | 1652 | 1.0 % | 100.0 % | 22.5 % | 35 of 35 |
| 20 %: most recent failure | 96 | 89 % | 18 % | 60 | 6755 | 2 | 810 | 0.9 % | 96.8 % | 11.4 % | 34 of 35 |
| 20 %: shortest first | 96 | 96 % | 18 % | 59 | 7290 | 3 | 275 | 0.8 % | 95.2 % | 4.4 % | 35 of 35 |
| 30 %: final output | 96 | 95 % | 20 % | 62 | 7206 | 0 | 359 | 0.9 % | 100.0 % | 5.5 % | 35 of 35 |
| 30 %: final output, reached tests first | 96 | 95 % | 20 % | 62 | 7206 | 0 | 359 | 0.9 % | 100.0 % | 5.5 % | 35 of 35 |
| 30 %: model without simulated | 96 | 96 % | 20 % | 62 | 7244 | 0 | 321 | 0.8 % | 100.0 % | 5.0 % | 35 of 35 |
| 30 %: fixed score only | 96 | 96 % | 20 % | 62 | 7265 | 0 | 300 | 0.8 % | 100.0 % | 4.7 % | 35 of 35 |
| 30 %: static analysis | 96 | 9 % | 14 % | 29 | 667 | 33 | 6898 | 4.2 % | 46.8 % | 90.8 % | 19 of 35 |
| 30 %: random | 96 | 93 % | 16 % | 61.5 | 7064.3 | 0.5 | 500.7 | 0.9 % | 99.2 % | 7.4 % | 34.5 of 35 |
| 30 %: failure rate | 96 | 87 % | 21 % | 62 | 6598 | 0 | 967 | 0.9 % | 100.0 % | 13.5 % | 35 of 35 |
| 30 %: most recent failure | 96 | 98 % | 20 % | 62 | 7389 | 0 | 176 | 0.8 % | 100.0 % | 3.1 % | 35 of 35 |
| 30 %: shortest first | 96 | 98 % | 20 % | 62 | 7435 | 0 | 130 | 0.8 % | 100.0 % | 2.5 % | 35 of 35 |
| 40 %: final output | 96 | 98 % | 21 % | 62 | 7410 | 0 | 155 | 0.8 % | 100.0 % | 2.8 % | 35 of 35 |
| 40 %: final output, reached tests first | 96 | 98 % | 21 % | 62 | 7410 | 0 | 155 | 0.8 % | 100.0 % | 2.8 % | 35 of 35 |
| 40 %: model without simulated | 96 | 98 % | 21 % | 62 | 7444 | 0 | 121 | 0.8 % | 100.0 % | 2.4 % | 35 of 35 |
| 40 %: fixed score only | 96 | 98 % | 21 % | 62 | 7448 | 0 | 117 | 0.8 % | 100.0 % | 2.3 % | 35 of 35 |
| 40 %: static analysis | 96 | 9 % | 14 % | 29 | 667 | 33 | 6898 | 4.2 % | 46.8 % | 90.8 % | 19 of 35 |
| 40 %: random | 96 | 97 % | 20 % | 62 | 7360.3 | 0 | 204.7 | 0.8 % | 100.0 % | 3.5 % | 35 of 35 |
| 40 %: failure rate | 96 | 95 % | 21 % | 62 | 7193 | 0 | 372 | 0.9 % | 100.0 % | 5.7 % | 35 of 35 |
| 40 %: most recent failure | 96 | 99 % | 21 % | 62 | 7452 | 0 | 113 | 0.8 % | 100.0 % | 2.3 % | 35 of 35 |
| 40 %: shortest first | 96 | 99 % | 21 % | 62 | 7455 | 0 | 110 | 0.8 % | 100.0 % | 2.3 % | 35 of 35 |
| 50 %: final output | 96 | 99 % | 36 % | 62 | 7456 | 0 | 109 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 50 %: final output, reached tests first | 96 | 99 % | 36 % | 62 | 7456 | 0 | 109 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 50 %: model without simulated | 96 | 99 % | 36 % | 62 | 7462 | 0 | 103 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 50 %: fixed score only | 96 | 99 % | 32 % | 62 | 7462 | 0 | 103 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 50 %: static analysis | 96 | 9 % | 25 % | 29 | 670 | 33 | 6895 | 4.1 % | 46.8 % | 90.8 % | 19 of 35 |
| 50 %: random | 96 | 97 % | 37 % | 61.9 | 7369.1 | 0.1 | 195.9 | 0.8 % | 99.8 % | 3.4 % | 35 of 35 |
| 50 %: failure rate | 96 | 96 % | 39 % | 62 | 7258 | 0 | 307 | 0.8 % | 100.0 % | 4.8 % | 35 of 35 |
| 50 %: most recent failure | 96 | 99 % | 25 % | 62 | 7463 | 0 | 102 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 50 %: shortest first | 96 | 99 % | 25 % | 62 | 7463 | 0 | 102 | 0.8 % | 100.0 % | 2.2 % | 35 of 35 |
| 100 %: final output | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: final output, reached tests first | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: model without simulated | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: fixed score only | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: static analysis | 96 | 9 % | 48 % | 29 | 675 | 33 | 6890 | 4.1 % | 46.8 % | 90.7 % | 19 of 35 |
| 100 %: random | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: failure rate | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: most recent failure | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |
| 100 %: shortest first | 96 | 100 % | 100 % | 62 | 7565 | 0 | 0 | 0.8 % | 100.0 % | 0.8 % | 35 of 35 |

## exploration

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| only chosen runs + 0% random | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.56 |
| only chosen runs + 5% random | 27.3 of 62 | 20.3 of 23 | 7 of 39 | 21 of 35 | 3 % | 0.06 | 9.0 | 20 % | 0.000221 s | 0.00892 s | 0.68 |
| only chosen runs + 10% random | 27 of 62 | 18 of 23 | 9 of 39 | 22.3 of 35 | 2 % | 0.04 | 12.1 | 22 % | 0.000242 s | 0.00887 s | 0.78 |
| only chosen runs + 20% random | 31.7 of 62 | 17.7 of 23 | 14 of 39 | 24.7 of 35 | 2 % | 0.03 | 19.1 | 26 % | 0.000284 s | 0.00842 s | 0.88 |
