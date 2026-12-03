8 blocks over the last 96 commits (first one trained on 24), failures per block 3 10 3 12 3 14 13 4, 62 failures held out (23 new), 35 failing commits, 237 simulated changes; budget 20 % = 3.52e-06 to 8.26e-05 s

## methods

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 62 of 62 | 23 of 23 | 39 of 39 | 35 of 35 | 1 % | 0.02 | 79.4 | 100 % | 0.00108 s | 0.0113 s | 0.94 |
| model (xgboost) | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| model (logreg) | 46 of 62 | 15 of 23 | 31 of 39 | 26 of 35 | 8 % | 0.15 | 5.9 | 11 % | 0.000121 s | 0.00825 s | 0.97 |
| fixed score only | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.95 |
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

## exploration

96 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 49 of 62 | 13 of 23 | 36 of 39 | 29 of 35 | 14 % | 0.24 | 3.6 | 11 % | 0.000116 s | 0.00822 s | 0.97 |
| only chosen runs + 0% random | 29 of 62 | 23 of 23 | 6 of 39 | 19 of 35 | 4 % | 0.08 | 7.1 | 20 % | 0.000213 s | 0.00885 s | 0.56 |
| only chosen runs + 5% random | 27.3 of 62 | 20.3 of 23 | 7 of 39 | 21 of 35 | 3 % | 0.06 | 9.0 | 20 % | 0.000221 s | 0.00892 s | 0.68 |
| only chosen runs + 10% random | 27 of 62 | 18 of 23 | 9 of 39 | 22.3 of 35 | 2 % | 0.04 | 12.1 | 22 % | 0.000242 s | 0.00887 s | 0.78 |
| only chosen runs + 20% random | 31.7 of 62 | 17.7 of 23 | 14 of 39 | 24.7 of 35 | 2 % | 0.03 | 19.1 | 26 % | 0.000284 s | 0.00842 s | 0.88 |
