197 training and 85 held-out commits, 1 failures held out (1 new), 1 failing commits, 169 simulated changes; budget 20 % = 0.00878 s

## methods

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 155.5 | 100 % | 0.047 s | 0.0712 s | 0.75 |
| model (xgboost) | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| model (logreg) | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.0 | 0 % | 0.000157 s | 0.00975 s | 1.00 |
| fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |
| static analysis, all reached | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 0.75 |
| random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 118.6 | 20 % | 0.00935 s | 0.0276 s | 0.53 |
| failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.74 |
| most recent failure | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.77 |
| shortest first | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.99 |

## budget

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 9.16e-05 s | 0.00149 s | 1.00 |
| 5 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 7.6 | 3 % | 0.00141 s | 0.0433 s | 1.00 |
| 5 %: random | 0.9 of 1 | 0.9 of 1 | 0 of 0 | 0.9 of 1 | 0 % | 0.00 | 109.2 | 5 % | 0.00234 s | 0.00765 s | 0.53 |
| 5 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 138.1 | 5 % | 0.00223 s | 0.00337 s | 0.74 |
| 10 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| 10 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 7.9 | 4 % | 0.00171 s | 0.0433 s | 1.00 |
| 10 %: random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 103.2 | 10 % | 0.00473 s | 0.0183 s | 0.53 |
| 10 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 143.4 | 9 % | 0.00434 s | 0.00688 s | 0.74 |
| 20 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| 20 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |
| 20 %: random | 0.8 of 1 | 0.8 of 1 | 0 of 0 | 0.8 of 1 | 0 % | 0.00 | 118.6 | 20 % | 0.00935 s | 0.0276 s | 0.53 |
| 20 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 146.4 | 19 % | 0.00894 s | 0.0148 s | 0.74 |
| 50 %: model | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.2 | 2 % | 0.00072 s | 0.0152 s | 1.00 |
| 50 %: fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.2 | 8 % | 0.00381 s | 0.0433 s | 1.00 |
| 50 %: random | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 136.6 | 49 % | 0.023 s | 0.0475 s | 0.53 |
| 50 %: failure rate | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 149.5 | 47 % | 0.0219 s | 0.0324 s | 0.74 |

## min_failures

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 10 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures = 20 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.8 | 1 % | 0.000413 s | 0.00874 s | 1.00 |
| min_failures = 50 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |

## theta_lo

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| theta_lo = 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.1 | 1 % | 0.000274 s | 0.00874 s | 1.00 |
| theta_lo = 0.0001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 5.6 | 2 % | 0.000776 s | 0.0109 s | 1.00 |
| theta_lo = 0 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 96.5 | 13 % | 0.00607 s | 0.0155 s | 1.00 |

## little_history

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.5 | 0 % | 0.000154 s | 0.00332 s | 1.00 |
| xgboost, empty | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.2 | 0 % | 0.000124 s | 0.00307 s | 1.00 |
| xgboost, median | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.0 | 0 % | 0.000212 s | 0.00822 s | 1.00 |
| xgboost, mean | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.0 | 0 % | 0.000212 s | 0.00822 s | 1.00 |
| logreg, bypass | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.3 | 0 % | 0.000158 s | 0.00976 s | 1.00 |
| logreg, median | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.03 | 0.7 | 1 % | 0.000498 s | 0.0318 s | 1.00 |
| logreg, mean | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.04 | 0.6 | 1 % | 0.000402 s | 0.0318 s | 1.00 |

## inputs

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| without history | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.7 | 0 % | 0.00021 s | 0.00307 s | 0.99 |
| without static graph | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 2 % | 0.03 | 0.7 | 0 % | 4.32e-05 s | 0.00126 s | 1.00 |
| balanced class weight | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 0.3 | 0 % | 2.49e-05 s | 0.00101 s | 1.00 |

## together

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| min_failures 10 and theta_lo 0.001, no simulated | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 3.1 | 1 % | 0.000274 s | 0.00874 s | 1.00 |
| simulated 25 % | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| simulated, min_failures 10 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| simulated, theta_lo 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.0013 s | 0.0109 s | 1.00 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.0013 s | 0.0109 s | 1.00 |
| today + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| simulated 25 % + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| proposed + static reach | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 1.00 |
| today + static reach, within the budget | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.00129 s | 0.0104 s | 1.00 |
| proposed + static reach, within the budget | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.9 | 3 % | 0.00129 s | 0.0104 s | 1.00 |
| static analysis alone | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 9.9 | 13 % | 0.00612 s | 0.044 s | 0.75 |

## simulated

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0), weight 0.5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| logreg, 0% asked, 0% used (0), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.0 | 0 % | 0.000157 s | 0.00975 s | 1.00 |
| xgboost, 10% asked, 10% used (22), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 2.5 | 1 % | 0.000399 s | 0.00837 s | 1.00 |
| logreg, 10% asked, 10% used (22), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.01 | 4.6 | 2 % | 0.000863 s | 0.0107 s | 0.99 |
| xgboost, 25% asked, 25% used (66), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.2 | 2 % | 0.00112 s | 0.0109 s | 1.00 |
| logreg, 25% asked, 25% used (66), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 2 % | 0.00113 s | 0.0109 s | 0.99 |
| xgboost, 50% asked, 46% used (169), weight 0.5 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.6 | 3 % | 0.00127 s | 0.0104 s | 1.00 |
| logreg, 50% asked, 46% used (169), weight 0.5 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 3 % | 0.00118 s | 0.0109 s | 1.00 |
| xgboost, 25% asked, 25% used (66), weight 1 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.6 | 3 % | 0.00125 s | 0.0109 s | 1.00 |
| logreg, 25% asked, 25% used (66), weight 1 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 2 % | 0.00113 s | 0.0109 s | 0.99 |
| xgboost, 50% asked, 46% used (169), weight 1 | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.3 | 3 % | 0.00128 s | 0.0104 s | 1.00 |
| logreg, 50% asked, 46% used (169), weight 1 | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 7.4 | 3 % | 0.00118 s | 0.0109 s | 0.99 |

## fractions by count

85 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 85 | 1 % | 3 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: final output, reached tests first | 85 | 1 % | 3 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: model without simulated | 85 | 1 % | 3 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: fixed score only | 85 | 1 % | 0 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: static analysis | 85 | 1 % | 0 % | 0 | 79 | 1 | 13136 | 0.0 % | 0.0 % | 99.4 % | 0 of 1 |
| 1 %: random | 85 | 1 % | 1 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: failure rate | 85 | 1 % | 4 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: most recent failure | 85 | 1 % | 20 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 1 %: shortest first | 85 | 1 % | 0 % | 0 | 167 | 1 | 13048 | 0.0 % | 0.0 % | 98.7 % | 0 of 1 |
| 2 %: final output | 85 | 2 % | 5 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: final output, reached tests first | 85 | 2 % | 5 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: model without simulated | 85 | 2 % | 5 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: fixed score only | 85 | 2 % | 1 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: static analysis | 85 | 1 % | 1 % | 0 | 110 | 1 | 13105 | 0.0 % | 0.0 % | 99.2 % | 0 of 1 |
| 2 %: random | 85 | 2 % | 2 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: failure rate | 85 | 2 % | 6 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: most recent failure | 85 | 2 % | 23 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 2 %: shortest first | 85 | 2 % | 0 % | 0 | 255 | 1 | 12960 | 0.0 % | 0.0 % | 98.1 % | 0 of 1 |
| 3 %: final output | 85 | 3 % | 6 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: final output, reached tests first | 85 | 3 % | 6 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: model without simulated | 85 | 3 % | 6 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: fixed score only | 85 | 3 % | 2 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: static analysis | 85 | 1 % | 2 % | 0 | 153 | 1 | 13062 | 0.0 % | 0.0 % | 98.8 % | 0 of 1 |
| 3 %: random | 85 | 3 % | 3 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: failure rate | 85 | 3 % | 14 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: most recent failure | 85 | 3 % | 23 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 3 %: shortest first | 85 | 3 % | 0 % | 0 | 421 | 1 | 12794 | 0.0 % | 0.0 % | 96.8 % | 0 of 1 |
| 5 %: final output | 85 | 5 % | 7 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: final output, reached tests first | 85 | 5 % | 6 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: model without simulated | 85 | 5 % | 7 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: fixed score only | 85 | 5 % | 2 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: static analysis | 85 | 2 % | 2 % | 0 | 208 | 1 | 13007 | 0.0 % | 0.0 % | 98.4 % | 0 of 1 |
| 5 %: random | 85 | 5 % | 5 % | 0.1 | 676.9 | 0.9 | 12538.1 | 0.0 % | 10.0 % | 94.9 % | 0.1 of 1 |
| 5 %: failure rate | 85 | 5 % | 22 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: most recent failure | 85 | 5 % | 23 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 5 %: shortest first | 85 | 5 % | 0 % | 0 | 677 | 1 | 12538 | 0.0 % | 0.0 % | 94.9 % | 0 of 1 |
| 10 %: final output | 85 | 10 % | 10 % | 0 | 1338 | 1 | 11877 | 0.0 % | 0.0 % | 89.9 % | 0 of 1 |
| 10 %: final output, reached tests first | 85 | 10 % | 7 % | 1 | 1337 | 0 | 11878 | 0.1 % | 100.0 % | 89.9 % | 1 of 1 |
| 10 %: model without simulated | 85 | 10 % | 8 % | 0 | 1338 | 1 | 11877 | 0.0 % | 0.0 % | 89.9 % | 0 of 1 |
| 10 %: fixed score only | 85 | 10 % | 3 % | 1 | 1337 | 0 | 11878 | 0.1 % | 100.0 % | 89.9 % | 1 of 1 |
| 10 %: static analysis | 85 | 2 % | 3 % | 1 | 309 | 0 | 12906 | 0.3 % | 100.0 % | 97.7 % | 1 of 1 |
| 10 %: random | 85 | 10 % | 10 % | 0.1 | 1337.9 | 0.9 | 11877.1 | 0.0 % | 10.0 % | 89.9 % | 0.1 of 1 |
| 10 %: failure rate | 85 | 10 % | 23 % | 0 | 1338 | 1 | 11877 | 0.0 % | 0.0 % | 89.9 % | 0 of 1 |
| 10 %: most recent failure | 85 | 10 % | 23 % | 0 | 1338 | 1 | 11877 | 0.0 % | 0.0 % | 89.9 % | 0 of 1 |
| 10 %: shortest first | 85 | 10 % | 0 % | 0 | 1338 | 1 | 11877 | 0.0 % | 0.0 % | 89.9 % | 0 of 1 |
| 20 %: final output | 85 | 20 % | 13 % | 1 | 2634 | 0 | 10581 | 0.0 % | 100.0 % | 80.1 % | 1 of 1 |
| 20 %: final output, reached tests first | 85 | 20 % | 11 % | 1 | 2634 | 0 | 10581 | 0.0 % | 100.0 % | 80.1 % | 1 of 1 |
| 20 %: model without simulated | 85 | 20 % | 10 % | 1 | 2634 | 0 | 10581 | 0.0 % | 100.0 % | 80.1 % | 1 of 1 |
| 20 %: fixed score only | 85 | 20 % | 5 % | 1 | 2634 | 0 | 10581 | 0.0 % | 100.0 % | 80.1 % | 1 of 1 |
| 20 %: static analysis | 85 | 4 % | 5 % | 1 | 490 | 0 | 12725 | 0.2 % | 100.0 % | 96.3 % | 1 of 1 |
| 20 %: random | 85 | 20 % | 20 % | 0.3 | 2634.7 | 0.7 | 10580.3 | 0.0 % | 30.0 % | 80.1 % | 0.3 of 1 |
| 20 %: failure rate | 85 | 20 % | 23 % | 0 | 2635 | 1 | 10580 | 0.0 % | 0.0 % | 80.1 % | 0 of 1 |
| 20 %: most recent failure | 85 | 20 % | 23 % | 0 | 2635 | 1 | 10580 | 0.0 % | 0.0 % | 80.1 % | 0 of 1 |
| 20 %: shortest first | 85 | 20 % | 0 % | 0 | 2635 | 1 | 10580 | 0.0 % | 0.0 % | 80.1 % | 0 of 1 |
| 30 %: final output | 85 | 30 % | 14 % | 1 | 3952 | 0 | 9263 | 0.0 % | 100.0 % | 70.1 % | 1 of 1 |
| 30 %: final output, reached tests first | 85 | 30 % | 15 % | 1 | 3952 | 0 | 9263 | 0.0 % | 100.0 % | 70.1 % | 1 of 1 |
| 30 %: model without simulated | 85 | 30 % | 13 % | 1 | 3952 | 0 | 9263 | 0.0 % | 100.0 % | 70.1 % | 1 of 1 |
| 30 %: fixed score only | 85 | 30 % | 7 % | 1 | 3952 | 0 | 9263 | 0.0 % | 100.0 % | 70.1 % | 1 of 1 |
| 30 %: static analysis | 85 | 5 % | 7 % | 1 | 644 | 0 | 12571 | 0.2 % | 100.0 % | 95.1 % | 1 of 1 |
| 30 %: random | 85 | 30 % | 30 % | 0.3 | 3952.7 | 0.7 | 9262.3 | 0.0 % | 30.0 % | 70.1 % | 0.3 of 1 |
| 30 %: failure rate | 85 | 30 % | 23 % | 0 | 3953 | 1 | 9262 | 0.0 % | 0.0 % | 70.1 % | 0 of 1 |
| 30 %: most recent failure | 85 | 30 % | 23 % | 0 | 3953 | 1 | 9262 | 0.0 % | 0.0 % | 70.1 % | 0 of 1 |
| 30 %: shortest first | 85 | 30 % | 0 % | 0 | 3953 | 1 | 9262 | 0.0 % | 0.0 % | 70.1 % | 0 of 1 |
| 40 %: final output | 85 | 40 % | 15 % | 1 | 5275 | 0 | 7940 | 0.0 % | 100.0 % | 60.1 % | 1 of 1 |
| 40 %: final output, reached tests first | 85 | 40 % | 16 % | 1 | 5275 | 0 | 7940 | 0.0 % | 100.0 % | 60.1 % | 1 of 1 |
| 40 %: model without simulated | 85 | 40 % | 15 % | 1 | 5275 | 0 | 7940 | 0.0 % | 100.0 % | 60.1 % | 1 of 1 |
| 40 %: fixed score only | 85 | 40 % | 9 % | 1 | 5275 | 0 | 7940 | 0.0 % | 100.0 % | 60.1 % | 1 of 1 |
| 40 %: static analysis | 85 | 6 % | 9 % | 1 | 730 | 0 | 12485 | 0.1 % | 100.0 % | 94.5 % | 1 of 1 |
| 40 %: random | 85 | 40 % | 41 % | 0.4 | 5275.6 | 0.6 | 7939.4 | 0.0 % | 40.0 % | 60.1 % | 0.4 of 1 |
| 40 %: failure rate | 85 | 40 % | 24 % | 0 | 5276 | 1 | 7939 | 0.0 % | 0.0 % | 60.1 % | 0 of 1 |
| 40 %: most recent failure | 85 | 40 % | 23 % | 0 | 5276 | 1 | 7939 | 0.0 % | 0.0 % | 60.1 % | 0 of 1 |
| 40 %: shortest first | 85 | 40 % | 0 % | 0 | 5276 | 1 | 7939 | 0.0 % | 0.0 % | 60.1 % | 0 of 1 |
| 50 %: final output | 85 | 50 % | 18 % | 1 | 6625 | 0 | 6590 | 0.0 % | 100.0 % | 49.9 % | 1 of 1 |
| 50 %: final output, reached tests first | 85 | 50 % | 18 % | 1 | 6625 | 0 | 6590 | 0.0 % | 100.0 % | 49.9 % | 1 of 1 |
| 50 %: model without simulated | 85 | 50 % | 17 % | 1 | 6625 | 0 | 6590 | 0.0 % | 100.0 % | 49.9 % | 1 of 1 |
| 50 %: fixed score only | 85 | 50 % | 12 % | 1 | 6625 | 0 | 6590 | 0.0 % | 100.0 % | 49.9 % | 1 of 1 |
| 50 %: static analysis | 85 | 6 % | 12 % | 1 | 793 | 0 | 12422 | 0.1 % | 100.0 % | 94.0 % | 1 of 1 |
| 50 %: random | 85 | 50 % | 51 % | 0.5 | 6625.5 | 0.5 | 6589.5 | 0.0 % | 50.0 % | 49.9 % | 0.5 of 1 |
| 50 %: failure rate | 85 | 50 % | 24 % | 0 | 6626 | 1 | 6589 | 0.0 % | 0.0 % | 49.9 % | 0 of 1 |
| 50 %: most recent failure | 85 | 50 % | 23 % | 0 | 6626 | 1 | 6589 | 0.0 % | 0.0 % | 49.9 % | 0 of 1 |
| 50 %: shortest first | 85 | 50 % | 0 % | 0 | 6626 | 1 | 6589 | 0.0 % | 0.0 % | 49.9 % | 0 of 1 |
| 100 %: final output | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: final output, reached tests first | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: model without simulated | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: fixed score only | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: static analysis | 85 | 6 % | 13 % | 1 | 838 | 0 | 12377 | 0.1 % | 100.0 % | 93.7 % | 1 of 1 |
| 100 %: random | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: failure rate | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: most recent failure | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: shortest first | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |

## fractions by time

85 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 85 | 77 % | 1 % | 1 | 10240 | 0 | 2975 | 0.0 % | 100.0 % | 22.5 % | 1 of 1 |
| 1 %: final output, reached tests first | 85 | 77 % | 1 % | 1 | 10230 | 0 | 2985 | 0.0 % | 100.0 % | 22.6 % | 1 of 1 |
| 1 %: model without simulated | 85 | 79 % | 1 % | 1 | 10377 | 0 | 2838 | 0.0 % | 100.0 % | 21.5 % | 1 of 1 |
| 1 %: fixed score only | 85 | 78 % | 1 % | 1 | 10261 | 0 | 2954 | 0.0 % | 100.0 % | 22.4 % | 1 of 1 |
| 1 %: static analysis | 85 | 5 % | 0 % | 1 | 668 | 0 | 12547 | 0.1 % | 100.0 % | 94.9 % | 1 of 1 |
| 1 %: random | 85 | 46 % | 1 % | 0.6 | 6081.4 | 0.4 | 7133.6 | 0.0 % | 60.0 % | 54.0 % | 0.6 of 1 |
| 1 %: failure rate | 85 | 64 % | 1 % | 0 | 8469 | 1 | 4746 | 0.0 % | 0.0 % | 35.9 % | 0 of 1 |
| 1 %: most recent failure | 85 | 81 % | 1 % | 1 | 10665 | 0 | 2550 | 0.0 % | 100.0 % | 19.3 % | 1 of 1 |
| 1 %: shortest first | 85 | 81 % | 1 % | 1 | 10665 | 0 | 2550 | 0.0 % | 100.0 % | 19.3 % | 1 of 1 |
| 2 %: final output | 85 | 90 % | 2 % | 1 | 11844 | 0 | 1371 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 2 %: final output, reached tests first | 85 | 90 % | 2 % | 1 | 11844 | 0 | 1371 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 2 %: model without simulated | 85 | 90 % | 2 % | 1 | 11844 | 0 | 1371 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 2 %: fixed score only | 85 | 90 % | 2 % | 1 | 11844 | 0 | 1371 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 2 %: static analysis | 85 | 5 % | 0 % | 1 | 680 | 0 | 12535 | 0.1 % | 100.0 % | 94.9 % | 1 of 1 |
| 2 %: random | 85 | 87 % | 2 % | 1 | 11453 | 0 | 1762 | 0.0 % | 100.0 % | 13.3 % | 1 of 1 |
| 2 %: failure rate | 85 | 88 % | 2 % | 0 | 11610 | 1 | 1605 | 0.0 % | 0.0 % | 12.1 % | 0 of 1 |
| 2 %: most recent failure | 85 | 90 % | 2 % | 1 | 11845 | 0 | 1370 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 2 %: shortest first | 85 | 90 % | 2 % | 1 | 11845 | 0 | 1370 | 0.0 % | 100.0 % | 10.4 % | 1 of 1 |
| 3 %: final output | 85 | 85 % | 2 % | 1 | 11261 | 0 | 1954 | 0.0 % | 100.0 % | 14.8 % | 1 of 1 |
| 3 %: final output, reached tests first | 85 | 84 % | 2 % | 1 | 11057 | 0 | 2158 | 0.0 % | 100.0 % | 16.3 % | 1 of 1 |
| 3 %: model without simulated | 85 | 89 % | 2 % | 1 | 11758 | 0 | 1457 | 0.0 % | 100.0 % | 11.0 % | 1 of 1 |
| 3 %: fixed score only | 85 | 87 % | 2 % | 1 | 11457 | 0 | 1758 | 0.0 % | 100.0 % | 13.3 % | 1 of 1 |
| 3 %: static analysis | 85 | 5 % | 1 % | 1 | 695 | 0 | 12520 | 0.1 % | 100.0 % | 94.7 % | 1 of 1 |
| 3 %: random | 85 | 52 % | 3 % | 0.7 | 6879.8 | 0.3 | 6335.2 | 0.0 % | 70.0 % | 47.9 % | 0.7 of 1 |
| 3 %: failure rate | 85 | 40 % | 3 % | 0 | 5261 | 1 | 7954 | 0.0 % | 0.0 % | 60.2 % | 0 of 1 |
| 3 %: most recent failure | 85 | 50 % | 3 % | 0 | 6579 | 1 | 6636 | 0.0 % | 0.0 % | 50.2 % | 0 of 1 |
| 3 %: shortest first | 85 | 90 % | 2 % | 1 | 11930 | 0 | 1285 | 0.0 % | 100.0 % | 9.7 % | 1 of 1 |
| 5 %: final output | 85 | 88 % | 4 % | 1 | 11657 | 0 | 1558 | 0.0 % | 100.0 % | 11.8 % | 1 of 1 |
| 5 %: final output, reached tests first | 85 | 84 % | 4 % | 1 | 11086 | 0 | 2129 | 0.0 % | 100.0 % | 16.1 % | 1 of 1 |
| 5 %: model without simulated | 85 | 91 % | 4 % | 1 | 12015 | 0 | 1200 | 0.0 % | 100.0 % | 9.1 % | 1 of 1 |
| 5 %: fixed score only | 85 | 85 % | 4 % | 1 | 11211 | 0 | 2004 | 0.0 % | 100.0 % | 15.2 % | 1 of 1 |
| 5 %: static analysis | 85 | 5 % | 1 % | 1 | 709 | 0 | 12506 | 0.1 % | 100.0 % | 94.6 % | 1 of 1 |
| 5 %: random | 85 | 72 % | 5 % | 0.9 | 9498.6 | 0.1 | 3716.4 | 0.0 % | 90.0 % | 28.1 % | 0.9 of 1 |
| 5 %: failure rate | 85 | 82 % | 5 % | 1 | 10815 | 0 | 2400 | 0.0 % | 100.0 % | 18.2 % | 1 of 1 |
| 5 %: most recent failure | 85 | 91 % | 5 % | 1 | 12015 | 0 | 1200 | 0.0 % | 100.0 % | 9.1 % | 1 of 1 |
| 5 %: shortest first | 85 | 91 % | 4 % | 1 | 12015 | 0 | 1200 | 0.0 % | 100.0 % | 9.1 % | 1 of 1 |
| 10 %: final output | 85 | 92 % | 10 % | 1 | 12178 | 0 | 1037 | 0.0 % | 100.0 % | 7.9 % | 1 of 1 |
| 10 %: final output, reached tests first | 85 | 92 % | 10 % | 1 | 12178 | 0 | 1037 | 0.0 % | 100.0 % | 7.9 % | 1 of 1 |
| 10 %: model without simulated | 85 | 92 % | 9 % | 1 | 12185 | 0 | 1030 | 0.0 % | 100.0 % | 7.8 % | 1 of 1 |
| 10 %: fixed score only | 85 | 92 % | 9 % | 1 | 12185 | 0 | 1030 | 0.0 % | 100.0 % | 7.8 % | 1 of 1 |
| 10 %: static analysis | 85 | 6 % | 2 % | 1 | 731 | 0 | 12484 | 0.1 % | 100.0 % | 94.5 % | 1 of 1 |
| 10 %: random | 85 | 67 % | 10 % | 0.7 | 8824.1 | 0.3 | 4390.9 | 0.0 % | 70.0 % | 33.2 % | 0.7 of 1 |
| 10 %: failure rate | 85 | 92 % | 9 % | 1 | 12185 | 0 | 1030 | 0.0 % | 100.0 % | 7.8 % | 1 of 1 |
| 10 %: most recent failure | 85 | 92 % | 9 % | 1 | 12185 | 0 | 1030 | 0.0 % | 100.0 % | 7.8 % | 1 of 1 |
| 10 %: shortest first | 85 | 92 % | 9 % | 1 | 12185 | 0 | 1030 | 0.0 % | 100.0 % | 7.8 % | 1 of 1 |
| 20 %: final output | 85 | 94 % | 19 % | 1 | 12438 | 0 | 777 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: final output, reached tests first | 85 | 94 % | 19 % | 1 | 12438 | 0 | 777 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: model without simulated | 85 | 94 % | 20 % | 1 | 12439 | 0 | 776 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: fixed score only | 85 | 94 % | 19 % | 1 | 12440 | 0 | 775 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: static analysis | 85 | 6 % | 3 % | 1 | 758 | 0 | 12457 | 0.1 % | 100.0 % | 94.3 % | 1 of 1 |
| 20 %: random | 85 | 75 % | 20 % | 0.8 | 9916.5 | 0.2 | 3298.5 | 0.0 % | 80.0 % | 25.0 % | 0.8 of 1 |
| 20 %: failure rate | 85 | 94 % | 19 % | 1 | 12440 | 0 | 775 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: most recent failure | 85 | 94 % | 19 % | 1 | 12440 | 0 | 775 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 20 %: shortest first | 85 | 94 % | 19 % | 1 | 12440 | 0 | 775 | 0.0 % | 100.0 % | 5.9 % | 1 of 1 |
| 30 %: final output | 85 | 95 % | 30 % | 1 | 12568 | 0 | 647 | 0.0 % | 100.0 % | 4.9 % | 1 of 1 |
| 30 %: final output, reached tests first | 85 | 95 % | 30 % | 1 | 12562 | 0 | 653 | 0.0 % | 100.0 % | 4.9 % | 1 of 1 |
| 30 %: model without simulated | 85 | 95 % | 30 % | 1 | 12566 | 0 | 649 | 0.0 % | 100.0 % | 4.9 % | 1 of 1 |
| 30 %: fixed score only | 85 | 96 % | 30 % | 1 | 12625 | 0 | 590 | 0.0 % | 100.0 % | 4.5 % | 1 of 1 |
| 30 %: static analysis | 85 | 6 % | 7 % | 1 | 797 | 0 | 12418 | 0.1 % | 100.0 % | 94.0 % | 1 of 1 |
| 30 %: random | 85 | 80 % | 30 % | 0.8 | 10623.3 | 0.2 | 2591.7 | 0.0 % | 80.0 % | 19.6 % | 0.8 of 1 |
| 30 %: failure rate | 85 | 92 % | 27 % | 1 | 12201 | 0 | 1014 | 0.0 % | 100.0 % | 7.7 % | 1 of 1 |
| 30 %: most recent failure | 85 | 92 % | 28 % | 1 | 12201 | 0 | 1014 | 0.0 % | 100.0 % | 7.7 % | 1 of 1 |
| 30 %: shortest first | 85 | 96 % | 30 % | 1 | 12695 | 0 | 520 | 0.0 % | 100.0 % | 3.9 % | 1 of 1 |
| 40 %: final output | 85 | 97 % | 39 % | 1 | 12809 | 0 | 406 | 0.0 % | 100.0 % | 3.1 % | 1 of 1 |
| 40 %: final output, reached tests first | 85 | 97 % | 39 % | 1 | 12789 | 0 | 426 | 0.0 % | 100.0 % | 3.2 % | 1 of 1 |
| 40 %: model without simulated | 85 | 97 % | 39 % | 1 | 12761 | 0 | 454 | 0.0 % | 100.0 % | 3.4 % | 1 of 1 |
| 40 %: fixed score only | 85 | 97 % | 39 % | 1 | 12825 | 0 | 390 | 0.0 % | 100.0 % | 3.0 % | 1 of 1 |
| 40 %: static analysis | 85 | 6 % | 8 % | 1 | 811 | 0 | 12404 | 0.1 % | 100.0 % | 93.9 % | 1 of 1 |
| 40 %: random | 85 | 84 % | 40 % | 0.7 | 11160.7 | 0.3 | 2054.3 | 0.0 % | 70.0 % | 15.5 % | 0.7 of 1 |
| 40 %: failure rate | 85 | 95 % | 39 % | 1 | 12525 | 0 | 690 | 0.0 % | 100.0 % | 5.2 % | 1 of 1 |
| 40 %: most recent failure | 85 | 95 % | 39 % | 1 | 12525 | 0 | 690 | 0.0 % | 100.0 % | 5.2 % | 1 of 1 |
| 40 %: shortest first | 85 | 97 % | 39 % | 1 | 12875 | 0 | 340 | 0.0 % | 100.0 % | 2.6 % | 1 of 1 |
| 50 %: final output | 85 | 97 % | 48 % | 1 | 12792 | 0 | 423 | 0.0 % | 100.0 % | 3.2 % | 1 of 1 |
| 50 %: final output, reached tests first | 85 | 97 % | 48 % | 1 | 12840 | 0 | 375 | 0.0 % | 100.0 % | 2.8 % | 1 of 1 |
| 50 %: model without simulated | 85 | 98 % | 48 % | 1 | 12910 | 0 | 305 | 0.0 % | 100.0 % | 2.3 % | 1 of 1 |
| 50 %: fixed score only | 85 | 97 % | 48 % | 1 | 12805 | 0 | 410 | 0.0 % | 100.0 % | 3.1 % | 1 of 1 |
| 50 %: static analysis | 85 | 6 % | 8 % | 1 | 815 | 0 | 12400 | 0.1 % | 100.0 % | 93.8 % | 1 of 1 |
| 50 %: random | 85 | 88 % | 50 % | 0.9 | 11661.5 | 0.1 | 1553.5 | 0.0 % | 90.0 % | 11.8 % | 0.9 of 1 |
| 50 %: failure rate | 85 | 97 % | 50 % | 1 | 12780 | 0 | 435 | 0.0 % | 100.0 % | 3.3 % | 1 of 1 |
| 50 %: most recent failure | 85 | 97 % | 50 % | 1 | 12780 | 0 | 435 | 0.0 % | 100.0 % | 3.3 % | 1 of 1 |
| 50 %: shortest first | 85 | 98 % | 47 % | 1 | 12960 | 0 | 255 | 0.0 % | 100.0 % | 1.9 % | 1 of 1 |
| 100 %: final output | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: final output, reached tests first | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: model without simulated | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: fixed score only | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: static analysis | 85 | 6 % | 13 % | 1 | 838 | 0 | 12377 | 0.1 % | 100.0 % | 93.7 % | 1 of 1 |
| 100 %: random | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: failure rate | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: most recent failure | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |
| 100 %: shortest first | 85 | 100 % | 100 % | 1 | 13215 | 0 | 0 | 0.0 % | 100.0 % | 0.0 % | 1 of 1 |

## exploration

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| only chosen runs + 0% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.3 | 0 % | 8.66e-05 s | 0.00207 s | 1.00 |
| only chosen runs + 5% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 8.7 | 5 % | 0.00257 s | 0.0198 s | 0.99 |
| only chosen runs + 10% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 16.4 | 10 % | 0.00467 s | 0.0276 s | 0.99 |
| only chosen runs + 20% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 31.6 | 21 % | 0.01 s | 0.0309 s | 0.98 |
