197 training and 85 held-out commits, 1 failures held out (1 new), 1 failing commits, 169 simulated changes; budget 20 % = 0.00878 s

## methods

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 155.5 | 100 % | 0.047 s | 0.0712 s | 0.75 |
| model (xgboost) | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| model (logreg) | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 1 % | 0.02 | 1.0 | 0 % | 0.000157 s | 0.00975 s | 1.00 |
| fixed score only | 1 of 1 | 1 of 1 | 0 of 0 | 1 of 1 | 0 % | 0.00 | 8.1 | 5 % | 0.00216 s | 0.0433 s | 1.00 |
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

## exploration

85 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.1 | 0 % | 0.000153 s | 0.0033 s | 1.00 |
| only chosen runs + 0% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 1.3 | 0 % | 8.66e-05 s | 0.00207 s | 1.00 |
| only chosen runs + 5% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 8.7 | 5 % | 0.00257 s | 0.0198 s | 0.99 |
| only chosen runs + 10% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 16.4 | 10 % | 0.00467 s | 0.0276 s | 0.99 |
| only chosen runs + 20% random | 0 of 1 | 0 of 1 | 0 of 0 | 0 of 1 | 0 % | 0.00 | 31.6 | 21 % | 0.01 s | 0.0309 s | 0.98 |
