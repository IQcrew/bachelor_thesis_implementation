9 blocks over the last 226 commits (first one trained on 56), failures per block 0 0 0 0 0 19 1 0 0, 20 failures held out (6 new), 8 failing commits, 244 simulated changes; budget 20 % = 0.00645 to 0.00893 s

## methods

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 20 of 20 | 6 of 6 | 14 of 14 | 8 of 8 | 0 % | 0.00 | 135.4 | 100 % | 0.135 s | 20 s | 0.66 |
| model (xgboost) | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| model (logreg) | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.7 | 0 % | 0.000113 s | 0.0131 s | 0.67 |
| fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |
| random | 7.5 of 20 | 2.3 of 6 | 5.2 of 14 | 4.7 of 8 | 0 % | 0.00 | 103.8 | 6 % | 0.00866 s | 0.0276 s | 0.50 |
| failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.81 |
| most recent failure | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.84 |
| shortest first | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.67 |

## budget

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 5 %: fixed score only | 5 of 20 | 5 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 7.3 | 1 % | 0.00142 s | 0.0517 s | 0.75 |
| 5 %: random | 6.5 of 20 | 2.6 of 6 | 3.9 of 14 | 4 of 8 | 0 % | 0.00 | 90.1 | 2 % | 0.00221 s | 0.0147 s | 0.50 |
| 5 %: failure rate | 12 of 20 | 3 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 113.9 | 2 % | 0.00209 s | 0.0147 s | 0.81 |
| 10 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 10 %: fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.6 | 1 % | 0.00171 s | 0.0517 s | 0.75 |
| 10 %: random | 6.6 of 20 | 2.7 of 6 | 3.9 of 14 | 4.5 of 8 | 0 % | 0.00 | 90.7 | 3 % | 0.00438 s | 0.0183 s | 0.50 |
| 10 %: failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 123.1 | 3 % | 0.00396 s | 0.0172 s | 0.81 |
| 20 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| 20 %: fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |
| 20 %: random | 7.5 of 20 | 2.3 of 6 | 5.2 of 14 | 4.7 of 8 | 0 % | 0.00 | 103.8 | 6 % | 0.00866 s | 0.0276 s | 0.50 |
| 20 %: failure rate | 13 of 20 | 4 of 6 | 9 of 14 | 7 of 8 | 0 % | 0.00 | 126.0 | 6 % | 0.00817 s | 0.0214 s | 0.81 |
| 50 %: model | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 0.000179 s | 0.015 s | 0.67 |
| 50 %: fixed score only | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 1 % | 0.01 | 8.8 | 69 % | 0.0924 s | 20 s | 0.75 |
| 50 %: random | 12.8 of 20 | 4.2 of 6 | 8.6 of 14 | 6.7 of 8 | 0 % | 0.00 | 117.6 | 42 % | 0.0567 s | 20 s | 0.50 |
| 50 %: failure rate | 20 of 20 | 6 of 6 | 14 of 14 | 8 of 8 | 0 % | 0.00 | 128.9 | 81 % | 0.109 s | 20 s | 0.81 |

## min_failures

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_failures = 0 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| min_failures = 5 | 4 of 20 | 4 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 4.3 | 1 % | 0.00123 s | 0.0517 s | 0.64 |
| min_failures = 10 | 4 of 20 | 4 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 4.3 | 1 % | 0.00123 s | 0.0517 s | 0.60 |
| min_failures = 20 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 1 % | 0.01 | 6.0 | 1 % | 0.00147 s | 0.0517 s | 0.75 |
| min_failures = 50 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |

## theta_lo

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| theta_lo = 0.01 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| theta_lo = 0.001 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 1.0 | 0 % | 0.000134 s | 0.0131 s | 0.67 |
| theta_lo = 0.0001 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.00 | 19.0 | 1 % | 0.00158 s | 0.0214 s | 0.67 |
| theta_lo = 0 | 9 of 20 | 4 of 6 | 5 of 14 | 5 of 8 | 0 % | 0.00 | 69.3 | 3 % | 0.00456 s | 0.0214 s | 0.67 |

## little_history

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, bypass | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 1.0 | 0 % | 0.000156 s | 0.0131 s | 0.67 |
| xgboost, empty | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.1 | 0 % | 2.21e-05 s | 0.00307 s | 0.67 |
| xgboost, median | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.0 | 0 % | 1.8e-05 s | 0.00307 s | 0.67 |
| xgboost, mean | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.0 | 0 % | 1.8e-05 s | 0.00307 s | 0.67 |
| logreg, bypass | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 1.2 | 0 % | 0.000183 s | 0.0131 s | 0.67 |
| logreg, median | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 2 % | 0.03 | 0.2 | 0 % | 5.23e-05 s | 0.0103 s | 0.67 |
| logreg, mean | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 2 % | 0.03 | 0.2 | 0 % | 5.23e-05 s | 0.0103 s | 0.67 |

## inputs

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all inputs | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| without history | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.98e-05 s | 0.0131 s | 0.67 |
| without static graph | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.6 | 0 % | 7.43e-05 s | 0.0131 s | 0.67 |
| balanced class weight | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 6.77e-05 s | 0.0131 s | 0.67 |

## simulated

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| xgboost, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| logreg, 0% asked, 0% used (0 to 0 per block), weight 0.5 | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.7 | 0 % | 0.000113 s | 0.0131 s | 0.67 |
| xgboost, 10% asked, 10% used (6 to 28 per block), weight 0.5 | 3 of 20 | 3 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 2.9 | 0 % | 0.000577 s | 0.0219 s | 0.76 |
| logreg, 10% asked, 10% used (6 to 28 per block), weight 0.5 | 3 of 20 | 3 of 6 | 0 of 14 | 1 of 8 | 0 % | 0.01 | 5.1 | 1 % | 0.00106 s | 0.022 s | 0.70 |
| xgboost, 25% asked, 25% used (19 to 85 per block), weight 0.5 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.5 | 1 % | 0.00113 s | 0.0219 s | 0.81 |
| logreg, 25% asked, 25% used (19 to 85 per block), weight 0.5 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.7 | 1 % | 0.00145 s | 0.0373 s | 0.72 |
| xgboost, 50% asked, 47% used (47 to 244 per block), weight 0.5 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.6 | 1 % | 0.00127 s | 0.0221 s | 0.78 |
| logreg, 50% asked, 47% used (47 to 244 per block), weight 0.5 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.00 | 7.1 | 1 % | 0.00136 s | 0.0221 s | 0.72 |
| xgboost, 25% asked, 25% used (19 to 85 per block), weight 1 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.7 | 1 % | 0.00113 s | 0.0219 s | 0.82 |
| logreg, 25% asked, 25% used (19 to 85 per block), weight 1 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.7 | 1 % | 0.00148 s | 0.0373 s | 0.72 |
| xgboost, 50% asked, 47% used (47 to 244 per block), weight 1 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 1 % | 0.0013 s | 0.0221 s | 0.81 |
| logreg, 50% asked, 47% used (47 to 244 per block), weight 1 | 4 of 20 | 3 of 6 | 1 of 14 | 2 of 8 | 0 % | 0.01 | 6.8 | 1 % | 0.00146 s | 0.0271 s | 0.72 |

## exploration

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| only chosen runs + 0% random | 4 of 20 | 2 of 6 | 2 of 14 | 3 of 8 | 0 % | 0.01 | 4.5 | 1 % | 0.00116 s | 0.015 s | 0.66 |
| only chosen runs + 5% random | 0.7 of 20 | 0 of 6 | 0.7 of 14 | 0.7 of 8 | 0 % | 0.00 | 7.9 | 2 % | 0.00263 s | 0.0203 s | 0.67 |
| only chosen runs + 10% random | 2 of 20 | 1 of 6 | 1 of 14 | 1.3 of 8 | 0 % | 0.00 | 14.3 | 4 % | 0.00476 s | 0.0242 s | 0.67 |
| only chosen runs + 20% random | 4.3 of 20 | 1.3 of 6 | 3 of 14 | 3.3 of 8 | 0 % | 0.00 | 27.7 | 7 % | 0.00925 s | 0.0312 s | 0.67 |
