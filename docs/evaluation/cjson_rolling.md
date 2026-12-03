9 blocks over the last 226 commits (first one trained on 56), failures per block 0 0 0 0 0 19 1 0 0, 20 failures held out (6 new), 8 failing commits, 244 simulated changes; budget 20 % = 0.00645 to 0.00893 s

## methods

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run all | 20 of 20 | 6 of 6 | 14 of 14 | 8 of 8 | 0 % | 0.00 | 135.4 | 100 % | 0.135 s | 20 s | 0.66 |
| model (xgboost) | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| model (logreg) | 1 of 20 | 1 of 6 | 0 of 14 | 1 of 8 | 1 % | 0.01 | 0.7 | 0 % | 0.000113 s | 0.0131 s | 0.67 |
| fixed score only | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.8 | 2 % | 0.00212 s | 0.0517 s | 0.75 |
| static analysis, all reached | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.63 |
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

## together

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| min_failures 10 and theta_lo 0.001, no simulated | 5 of 20 | 5 of 6 | 0 of 14 | 2 of 8 | 0 % | 0.01 | 4.8 | 1 % | 0.00128 s | 0.0517 s | 0.60 |
| simulated 25 % | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 5.5 | 1 % | 0.00113 s | 0.0219 s | 0.81 |
| simulated, min_failures 10 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.2 | 1 % | 0.00174 s | 0.0517 s | 0.73 |
| simulated, theta_lo 0.001 | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 7.7 | 1 % | 0.00132 s | 0.0221 s | 0.81 |
| proposed: simulated, min_failures 10, theta_lo 0.001 | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.1 | 1 % | 0.00181 s | 0.0517 s | 0.73 |
| today + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.77 |
| simulated 25 % + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.81 |
| proposed + static reach | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.73 |
| today + static reach, within the budget | 6 of 20 | 4 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.3 | 1 % | 0.00134 s | 0.0213 s | 0.67 |
| proposed + static reach, within the budget | 7 of 20 | 5 of 6 | 2 of 14 | 4 of 8 | 0 % | 0.01 | 8.4 | 1 % | 0.00184 s | 0.0517 s | 0.73 |
| static analysis alone | 10 of 20 | 6 of 6 | 4 of 14 | 5 of 8 | 0 % | 0.01 | 9.3 | 70 % | 0.0948 s | 20 s | 0.63 |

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

## fractions by count

226 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 226 | 1 % | 1 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 1 %: final output, reached tests first | 226 | 1 % | 1 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 1 %: model without simulated | 226 | 1 % | 0 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 1 %: fixed score only | 226 | 1 % | 0 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 1 %: static analysis | 226 | 0 % | 0 % | 0 | 125 | 20 | 30462 | 0.0 % | 0.0 % | 99.5 % | 0 of 8 |
| 1 %: random | 226 | 1 % | 0 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 1 %: failure rate | 226 | 1 % | 1 % | 3 | 305 | 17 | 30282 | 1.0 % | 15.0 % | 98.9 % | 3 of 8 |
| 1 %: most recent failure | 226 | 1 % | 3 % | 4 | 304 | 16 | 30283 | 1.3 % | 20.0 % | 99.0 % | 4 of 8 |
| 1 %: shortest first | 226 | 1 % | 0 % | 0 | 308 | 20 | 30279 | 0.0 % | 0.0 % | 98.9 % | 0 of 8 |
| 2 %: final output | 226 | 2 % | 1 % | 5 | 617 | 15 | 29970 | 0.8 % | 25.0 % | 97.9 % | 3 of 8 |
| 2 %: final output, reached tests first | 226 | 2 % | 1 % | 5 | 617 | 15 | 29970 | 0.8 % | 25.0 % | 97.9 % | 3 of 8 |
| 2 %: model without simulated | 226 | 2 % | 0 % | 0 | 622 | 20 | 29965 | 0.0 % | 0.0 % | 97.9 % | 0 of 8 |
| 2 %: fixed score only | 226 | 2 % | 0 % | 0 | 622 | 20 | 29965 | 0.0 % | 0.0 % | 97.9 % | 0 of 8 |
| 2 %: static analysis | 226 | 1 % | 0 % | 0 | 223 | 20 | 30364 | 0.0 % | 0.0 % | 99.2 % | 0 of 8 |
| 2 %: random | 226 | 2 % | 1 % | 0.5 | 621.5 | 19.5 | 29965.5 | 0.1 % | 2.5 % | 97.9 % | 0.5 of 8 |
| 2 %: failure rate | 226 | 2 % | 67 % | 7 | 615 | 13 | 29972 | 1.1 % | 35.0 % | 97.9 % | 4 of 8 |
| 2 %: most recent failure | 226 | 2 % | 69 % | 12 | 610 | 8 | 29977 | 1.9 % | 60.0 % | 98.0 % | 6 of 8 |
| 2 %: shortest first | 226 | 2 % | 0 % | 0 | 622 | 20 | 29965 | 0.0 % | 0.0 % | 97.9 % | 0 of 8 |
| 3 %: final output | 226 | 3 % | 2 % | 6 | 923 | 14 | 29664 | 0.6 % | 30.0 % | 96.9 % | 3 of 8 |
| 3 %: final output, reached tests first | 226 | 3 % | 2 % | 6 | 923 | 14 | 29664 | 0.6 % | 30.0 % | 96.9 % | 3 of 8 |
| 3 %: model without simulated | 226 | 3 % | 1 % | 0 | 929 | 20 | 29658 | 0.0 % | 0.0 % | 96.9 % | 0 of 8 |
| 3 %: fixed score only | 226 | 3 % | 0 % | 2 | 927 | 18 | 29660 | 0.2 % | 10.0 % | 96.9 % | 2 of 8 |
| 3 %: static analysis | 226 | 1 % | 0 % | 2 | 303 | 18 | 30284 | 0.7 % | 10.0 % | 99.0 % | 2 of 8 |
| 3 %: random | 226 | 3 % | 1 % | 0.5 | 928.5 | 19.5 | 29658.5 | 0.1 % | 2.5 % | 96.9 % | 0.5 of 8 |
| 3 %: failure rate | 226 | 3 % | 68 % | 7 | 922 | 13 | 29665 | 0.8 % | 35.0 % | 96.9 % | 4 of 8 |
| 3 %: most recent failure | 226 | 3 % | 69 % | 15 | 914 | 5 | 29673 | 1.6 % | 75.0 % | 97.0 % | 6 of 8 |
| 3 %: shortest first | 226 | 3 % | 0 % | 0 | 929 | 20 | 29658 | 0.0 % | 0.0 % | 96.9 % | 0 of 8 |
| 5 %: final output | 226 | 5 % | 68 % | 7 | 1545 | 13 | 29042 | 0.5 % | 35.0 % | 94.9 % | 4 of 8 |
| 5 %: final output, reached tests first | 226 | 5 % | 2 % | 6 | 1546 | 14 | 29041 | 0.4 % | 30.0 % | 94.9 % | 3 of 8 |
| 5 %: model without simulated | 226 | 5 % | 1 % | 0 | 1552 | 20 | 29035 | 0.0 % | 0.0 % | 94.9 % | 0 of 8 |
| 5 %: fixed score only | 226 | 5 % | 1 % | 4 | 1548 | 16 | 29039 | 0.3 % | 20.0 % | 94.9 % | 2 of 8 |
| 5 %: static analysis | 226 | 1 % | 1 % | 4 | 438 | 16 | 30149 | 0.9 % | 20.0 % | 98.5 % | 2 of 8 |
| 5 %: random | 226 | 5 % | 2 % | 1 | 1551 | 19 | 29036 | 0.1 % | 5.0 % | 94.9 % | 1 of 8 |
| 5 %: failure rate | 226 | 5 % | 69 % | 7 | 1545 | 13 | 29042 | 0.5 % | 35.0 % | 94.9 % | 4 of 8 |
| 5 %: most recent failure | 226 | 5 % | 69 % | 15 | 1537 | 5 | 29050 | 1.0 % | 75.0 % | 95.0 % | 6 of 8 |
| 5 %: shortest first | 226 | 5 % | 0 % | 0 | 1552 | 20 | 29035 | 0.0 % | 0.0 % | 94.9 % | 0 of 8 |
| 10 %: final output | 226 | 10 % | 70 % | 9 | 3057 | 11 | 27530 | 0.3 % | 45.0 % | 90.0 % | 5 of 8 |
| 10 %: final output, reached tests first | 226 | 10 % | 4 % | 9 | 3057 | 11 | 27530 | 0.3 % | 45.0 % | 90.0 % | 5 of 8 |
| 10 %: model without simulated | 226 | 10 % | 1 % | 0 | 3066 | 20 | 27521 | 0.0 % | 0.0 % | 89.9 % | 0 of 8 |
| 10 %: fixed score only | 226 | 10 % | 1 % | 7 | 3059 | 13 | 27528 | 0.2 % | 35.0 % | 90.0 % | 4 of 8 |
| 10 %: static analysis | 226 | 2 % | 1 % | 7 | 688 | 13 | 29899 | 1.0 % | 35.0 % | 97.7 % | 4 of 8 |
| 10 %: random | 226 | 10 % | 10 % | 2.2 | 3063.8 | 17.8 | 27523.2 | 0.1 % | 11.0 % | 89.9 % | 2.1 of 8 |
| 10 %: failure rate | 226 | 10 % | 69 % | 13 | 3053 | 7 | 27534 | 0.4 % | 65.0 % | 90.0 % | 6 of 8 |
| 10 %: most recent failure | 226 | 10 % | 69 % | 15 | 3051 | 5 | 27536 | 0.5 % | 75.0 % | 90.0 % | 6 of 8 |
| 10 %: shortest first | 226 | 10 % | 0 % | 0 | 3066 | 20 | 27521 | 0.0 % | 0.0 % | 89.9 % | 0 of 8 |
| 20 %: final output | 226 | 20 % | 71 % | 11 | 6097 | 9 | 24490 | 0.2 % | 55.0 % | 80.1 % | 5 of 8 |
| 20 %: final output, reached tests first | 226 | 20 % | 4 % | 11 | 6097 | 9 | 24490 | 0.2 % | 55.0 % | 80.1 % | 5 of 8 |
| 20 %: model without simulated | 226 | 20 % | 1 % | 1 | 6107 | 19 | 24480 | 0.0 % | 5.0 % | 80.0 % | 1 of 8 |
| 20 %: fixed score only | 226 | 20 % | 2 % | 9 | 6099 | 11 | 24488 | 0.1 % | 45.0 % | 80.0 % | 4 of 8 |
| 20 %: static analysis | 226 | 4 % | 2 % | 9 | 1139 | 11 | 29448 | 0.8 % | 45.0 % | 96.2 % | 4 of 8 |
| 20 %: random | 226 | 20 % | 20 % | 4.3 | 6103.7 | 15.7 | 24483.3 | 0.1 % | 21.5 % | 80.0 % | 3.8 of 8 |
| 20 %: failure rate | 226 | 20 % | 69 % | 13 | 6095 | 7 | 24492 | 0.2 % | 65.0 % | 80.1 % | 6 of 8 |
| 20 %: most recent failure | 226 | 20 % | 69 % | 15 | 6093 | 5 | 24494 | 0.2 % | 75.0 % | 80.1 % | 6 of 8 |
| 20 %: shortest first | 226 | 20 % | 0 % | 0 | 6108 | 20 | 24479 | 0.0 % | 0.0 % | 80.0 % | 0 of 8 |
| 30 %: final output | 226 | 30 % | 71 % | 11 | 9181 | 9 | 21406 | 0.1 % | 55.0 % | 70.0 % | 5 of 8 |
| 30 %: final output, reached tests first | 226 | 30 % | 71 % | 12 | 9180 | 8 | 21407 | 0.1 % | 60.0 % | 70.0 % | 6 of 8 |
| 30 %: model without simulated | 226 | 30 % | 1 % | 1 | 9191 | 19 | 21396 | 0.0 % | 5.0 % | 69.9 % | 1 of 8 |
| 30 %: fixed score only | 226 | 30 % | 68 % | 10 | 9182 | 10 | 21405 | 0.1 % | 50.0 % | 70.0 % | 5 of 8 |
| 30 %: static analysis | 226 | 5 % | 68 % | 10 | 1501 | 10 | 29086 | 0.7 % | 50.0 % | 95.1 % | 5 of 8 |
| 30 %: random | 226 | 30 % | 37 % | 6.7 | 9185.3 | 13.3 | 21401.7 | 0.1 % | 33.5 % | 69.9 % | 5.2 of 8 |
| 30 %: failure rate | 226 | 30 % | 70 % | 13 | 9179 | 7 | 21408 | 0.1 % | 65.0 % | 70.0 % | 6 of 8 |
| 30 %: most recent failure | 226 | 30 % | 69 % | 15 | 9177 | 5 | 21410 | 0.2 % | 75.0 % | 70.0 % | 6 of 8 |
| 30 %: shortest first | 226 | 30 % | 0 % | 0 | 9192 | 20 | 21395 | 0.0 % | 0.0 % | 69.9 % | 0 of 8 |
| 40 %: final output | 226 | 40 % | 72 % | 12 | 12205 | 8 | 18382 | 0.1 % | 60.0 % | 60.1 % | 6 of 8 |
| 40 %: final output, reached tests first | 226 | 40 % | 72 % | 12 | 12205 | 8 | 18382 | 0.1 % | 60.0 % | 60.1 % | 6 of 8 |
| 40 %: model without simulated | 226 | 40 % | 2 % | 1 | 12216 | 19 | 18371 | 0.0 % | 5.0 % | 60.0 % | 1 of 8 |
| 40 %: fixed score only | 226 | 40 % | 69 % | 10 | 12207 | 10 | 18380 | 0.1 % | 50.0 % | 60.1 % | 5 of 8 |
| 40 %: static analysis | 226 | 6 % | 69 % | 10 | 1683 | 10 | 28904 | 0.6 % | 50.0 % | 94.5 % | 5 of 8 |
| 40 %: random | 226 | 40 % | 40 % | 8.7 | 12208.3 | 11.3 | 18378.7 | 0.1 % | 43.5 % | 60.1 % | 5.9 of 8 |
| 40 %: failure rate | 226 | 40 % | 71 % | 15 | 12202 | 5 | 18385 | 0.1 % | 75.0 % | 60.1 % | 6 of 8 |
| 40 %: most recent failure | 226 | 40 % | 69 % | 15 | 12202 | 5 | 18385 | 0.1 % | 75.0 % | 60.1 % | 6 of 8 |
| 40 %: shortest first | 226 | 40 % | 0 % | 0 | 12217 | 20 | 18370 | 0.0 % | 0.0 % | 60.0 % | 0 of 8 |
| 50 %: final output | 226 | 50 % | 72 % | 12 | 15283 | 8 | 15304 | 0.1 % | 60.0 % | 50.0 % | 6 of 8 |
| 50 %: final output, reached tests first | 226 | 50 % | 72 % | 12 | 15283 | 8 | 15304 | 0.1 % | 60.0 % | 50.0 % | 6 of 8 |
| 50 %: model without simulated | 226 | 50 % | 2 % | 1 | 15294 | 19 | 15293 | 0.0 % | 5.0 % | 50.0 % | 1 of 8 |
| 50 %: fixed score only | 226 | 50 % | 69 % | 10 | 15285 | 10 | 15302 | 0.1 % | 50.0 % | 50.0 % | 5 of 8 |
| 50 %: static analysis | 226 | 6 % | 69 % | 10 | 1826 | 10 | 28761 | 0.5 % | 50.0 % | 94.0 % | 5 of 8 |
| 50 %: random | 226 | 50 % | 50 % | 10.5 | 15284.5 | 9.5 | 15302.5 | 0.1 % | 52.5 % | 50.0 % | 6.5 of 8 |
| 50 %: failure rate | 226 | 50 % | 72 % | 15 | 15280 | 5 | 15307 | 0.1 % | 75.0 % | 50.1 % | 6 of 8 |
| 50 %: most recent failure | 226 | 50 % | 69 % | 15 | 15280 | 5 | 15307 | 0.1 % | 75.0 % | 50.1 % | 6 of 8 |
| 50 %: shortest first | 226 | 50 % | 0 % | 0 | 15295 | 20 | 15292 | 0.0 % | 0.0 % | 50.0 % | 0 of 8 |
| 100 %: final output | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: final output, reached tests first | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: model without simulated | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: fixed score only | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: static analysis | 226 | 7 % | 70 % | 10 | 2089 | 10 | 28498 | 0.5 % | 50.0 % | 93.1 % | 5 of 8 |
| 100 %: random | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: failure rate | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: most recent failure | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: shortest first | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |

## fractions by time

226 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 226 | 78 % | 0 % | 7 | 23879 | 13 | 6708 | 0.0 % | 35.0 % | 21.9 % | 4 of 8 |
| 1 %: final output, reached tests first | 226 | 78 % | 0 % | 7 | 23871 | 13 | 6716 | 0.0 % | 35.0 % | 22.0 % | 4 of 8 |
| 1 %: model without simulated | 226 | 80 % | 0 % | 7 | 24352 | 13 | 6235 | 0.0 % | 35.0 % | 20.4 % | 4 of 8 |
| 1 %: fixed score only | 226 | 78 % | 0 % | 7 | 23896 | 13 | 6691 | 0.0 % | 35.0 % | 21.9 % | 4 of 8 |
| 1 %: static analysis | 226 | 5 % | 0 % | 3 | 1609 | 17 | 28978 | 0.2 % | 15.0 % | 94.7 % | 2 of 8 |
| 1 %: random | 226 | 49 % | 0 % | 3.5 | 14962.6 | 16.5 | 15624.4 | 0.0 % | 17.5 % | 51.1 % | 2.8 of 8 |
| 1 %: failure rate | 226 | 61 % | 0 % | 4 | 18785 | 16 | 11802 | 0.0 % | 20.0 % | 38.6 % | 2 of 8 |
| 1 %: most recent failure | 226 | 80 % | 0 % | 7 | 24601 | 13 | 5986 | 0.0 % | 35.0 % | 19.6 % | 4 of 8 |
| 1 %: shortest first | 226 | 80 % | 0 % | 7 | 24601 | 13 | 5986 | 0.0 % | 35.0 % | 19.6 % | 4 of 8 |
| 2 %: final output | 226 | 88 % | 1 % | 7 | 27040 | 13 | 3547 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 2 %: final output, reached tests first | 226 | 88 % | 1 % | 7 | 27040 | 13 | 3547 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 2 %: model without simulated | 226 | 88 % | 1 % | 7 | 27040 | 13 | 3547 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 2 %: fixed score only | 226 | 88 % | 1 % | 7 | 27040 | 13 | 3547 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 2 %: static analysis | 226 | 5 % | 0 % | 3 | 1657 | 17 | 28930 | 0.2 % | 15.0 % | 94.5 % | 2 of 8 |
| 2 %: random | 226 | 87 % | 1 % | 6.6 | 26507.5 | 13.4 | 4079.5 | 0.0 % | 33.0 % | 13.4 % | 4 of 8 |
| 2 %: failure rate | 226 | 87 % | 1 % | 6 | 26754 | 14 | 3833 | 0.0 % | 30.0 % | 12.5 % | 3 of 8 |
| 2 %: most recent failure | 226 | 88 % | 1 % | 7 | 27041 | 13 | 3546 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 2 %: shortest first | 226 | 88 % | 1 % | 7 | 27041 | 13 | 3546 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 3 %: final output | 226 | 83 % | 1 % | 9 | 25415 | 11 | 5172 | 0.0 % | 45.0 % | 16.9 % | 6 of 8 |
| 3 %: final output, reached tests first | 226 | 82 % | 1 % | 9 | 25137 | 11 | 5450 | 0.0 % | 45.0 % | 17.8 % | 6 of 8 |
| 3 %: model without simulated | 226 | 88 % | 1 % | 7 | 27043 | 13 | 3544 | 0.0 % | 35.0 % | 11.6 % | 4 of 8 |
| 3 %: fixed score only | 226 | 84 % | 1 % | 7 | 25851 | 13 | 4736 | 0.0 % | 35.0 % | 15.5 % | 4 of 8 |
| 3 %: static analysis | 226 | 6 % | 0 % | 3 | 1699 | 17 | 28888 | 0.2 % | 15.0 % | 94.4 % | 2 of 8 |
| 3 %: random | 226 | 53 % | 1 % | 4.9 | 16222.5 | 15.1 | 14364.5 | 0.0 % | 24.5 % | 46.9 % | 3.7 of 8 |
| 3 %: failure rate | 226 | 63 % | 1 % | 10 | 19149 | 10 | 11438 | 0.1 % | 50.0 % | 37.4 % | 6 of 8 |
| 3 %: most recent failure | 226 | 69 % | 1 % | 11 | 20955 | 9 | 9632 | 0.1 % | 55.0 % | 31.5 % | 6 of 8 |
| 3 %: shortest first | 226 | 89 % | 1 % | 7 | 27215 | 13 | 3372 | 0.0 % | 35.0 % | 11.0 % | 4 of 8 |
| 5 %: final output | 226 | 87 % | 2 % | 10 | 26641 | 10 | 3946 | 0.0 % | 50.0 % | 12.9 % | 7 of 8 |
| 5 %: final output, reached tests first | 226 | 84 % | 2 % | 10 | 25840 | 10 | 4747 | 0.0 % | 50.0 % | 15.5 % | 7 of 8 |
| 5 %: model without simulated | 226 | 90 % | 1 % | 7 | 27441 | 13 | 3146 | 0.0 % | 35.0 % | 10.3 % | 4 of 8 |
| 5 %: fixed score only | 226 | 86 % | 1 % | 7 | 26197 | 13 | 4390 | 0.0 % | 35.0 % | 14.4 % | 4 of 8 |
| 5 %: static analysis | 226 | 6 % | 0 % | 3 | 1725 | 17 | 28862 | 0.2 % | 15.0 % | 94.3 % | 2 of 8 |
| 5 %: random | 226 | 73 % | 2 % | 6.7 | 22373.5 | 13.3 | 8213.5 | 0.0 % | 33.5 % | 26.9 % | 4.1 of 8 |
| 5 %: failure rate | 226 | 86 % | 2 % | 12 | 26236 | 8 | 4351 | 0.0 % | 60.0 % | 14.3 % | 7 of 8 |
| 5 %: most recent failure | 226 | 90 % | 2 % | 12 | 27436 | 8 | 3151 | 0.0 % | 60.0 % | 10.3 % | 7 of 8 |
| 5 %: shortest first | 226 | 90 % | 1 % | 7 | 27441 | 13 | 3146 | 0.0 % | 35.0 % | 10.3 % | 4 of 8 |
| 10 %: final output | 226 | 91 % | 3 % | 13 | 27849 | 7 | 2738 | 0.0 % | 65.0 % | 9.0 % | 7 of 8 |
| 10 %: final output, reached tests first | 226 | 91 % | 3 % | 13 | 27849 | 7 | 2738 | 0.0 % | 65.0 % | 9.0 % | 7 of 8 |
| 10 %: model without simulated | 226 | 91 % | 3 % | 13 | 27881 | 7 | 2706 | 0.0 % | 65.0 % | 8.9 % | 7 of 8 |
| 10 %: fixed score only | 226 | 91 % | 3 % | 13 | 27875 | 7 | 2712 | 0.0 % | 65.0 % | 8.9 % | 7 of 8 |
| 10 %: static analysis | 226 | 6 % | 1 % | 6 | 1792 | 14 | 28795 | 0.3 % | 30.0 % | 94.1 % | 4 of 8 |
| 10 %: random | 226 | 67 % | 4 % | 6.4 | 20389.1 | 13.6 | 10197.9 | 0.0 % | 32.0 % | 33.3 % | 4.3 of 8 |
| 10 %: failure rate | 226 | 91 % | 3 % | 13 | 27882 | 7 | 2705 | 0.0 % | 65.0 % | 8.9 % | 7 of 8 |
| 10 %: most recent failure | 226 | 91 % | 3 % | 13 | 27882 | 7 | 2705 | 0.0 % | 65.0 % | 8.9 % | 7 of 8 |
| 10 %: shortest first | 226 | 91 % | 3 % | 13 | 27882 | 7 | 2705 | 0.0 % | 65.0 % | 8.9 % | 7 of 8 |
| 20 %: final output | 226 | 93 % | 7 % | 13 | 28543 | 7 | 2044 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: final output, reached tests first | 226 | 93 % | 7 % | 13 | 28543 | 7 | 2044 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: model without simulated | 226 | 93 % | 7 % | 13 | 28553 | 7 | 2034 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: fixed score only | 226 | 93 % | 7 % | 13 | 28553 | 7 | 2034 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: static analysis | 226 | 6 % | 1 % | 6 | 1869 | 14 | 28718 | 0.3 % | 30.0 % | 93.8 % | 4 of 8 |
| 20 %: random | 226 | 75 % | 7 % | 7.5 | 23083.4 | 12.5 | 7503.6 | 0.0 % | 37.5 % | 24.5 % | 4.8 of 8 |
| 20 %: failure rate | 226 | 93 % | 6 % | 13 | 28555 | 7 | 2032 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: most recent failure | 226 | 93 % | 6 % | 13 | 28555 | 7 | 2032 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 20 %: shortest first | 226 | 93 % | 6 % | 13 | 28555 | 7 | 2032 | 0.0 % | 65.0 % | 6.7 % | 7 of 8 |
| 30 %: final output | 226 | 95 % | 76 % | 16 | 29050 | 4 | 1537 | 0.1 % | 80.0 % | 5.1 % | 8 of 8 |
| 30 %: final output, reached tests first | 226 | 95 % | 76 % | 17 | 28961 | 3 | 1626 | 0.1 % | 85.0 % | 5.4 % | 8 of 8 |
| 30 %: model without simulated | 226 | 95 % | 10 % | 13 | 29152 | 7 | 1435 | 0.0 % | 65.0 % | 4.7 % | 7 of 8 |
| 30 %: fixed score only | 226 | 95 % | 76 % | 16 | 29050 | 4 | 1537 | 0.1 % | 80.0 % | 5.1 % | 8 of 8 |
| 30 %: static analysis | 226 | 6 % | 68 % | 9 | 1973 | 11 | 28614 | 0.5 % | 45.0 % | 93.5 % | 5 of 8 |
| 30 %: random | 226 | 80 % | 23 % | 9.8 | 24375.7 | 10.2 | 6211.3 | 0.0 % | 49.0 % | 20.3 % | 5.7 of 8 |
| 30 %: failure rate | 226 | 91 % | 75 % | 20 | 27963 | 0 | 2624 | 0.1 % | 100.0 % | 8.6 % | 8 of 8 |
| 30 %: most recent failure | 226 | 94 % | 75 % | 19 | 28638 | 1 | 1949 | 0.1 % | 95.0 % | 6.4 % | 8 of 8 |
| 30 %: shortest first | 226 | 96 % | 10 % | 13 | 29228 | 7 | 1359 | 0.0 % | 65.0 % | 4.5 % | 7 of 8 |
| 40 %: final output | 226 | 97 % | 79 % | 16 | 29543 | 4 | 1044 | 0.1 % | 80.0 % | 3.5 % | 8 of 8 |
| 40 %: final output, reached tests first | 226 | 96 % | 79 % | 17 | 29508 | 3 | 1079 | 0.1 % | 85.0 % | 3.6 % | 8 of 8 |
| 40 %: model without simulated | 226 | 97 % | 13 % | 13 | 29628 | 7 | 959 | 0.0 % | 65.0 % | 3.2 % | 7 of 8 |
| 40 %: fixed score only | 226 | 97 % | 79 % | 16 | 29563 | 4 | 1024 | 0.1 % | 80.0 % | 3.4 % | 8 of 8 |
| 40 %: static analysis | 226 | 7 % | 68 % | 9 | 2012 | 11 | 28575 | 0.4 % | 45.0 % | 93.4 % | 5 of 8 |
| 40 %: random | 226 | 84 % | 27 % | 11.5 | 25829 | 8.5 | 4758 | 0.0 % | 57.5 % | 15.6 % | 6.1 of 8 |
| 40 %: failure rate | 226 | 94 % | 79 % | 20 | 28787 | 0 | 1800 | 0.1 % | 100.0 % | 5.9 % | 8 of 8 |
| 40 %: most recent failure | 226 | 96 % | 79 % | 19 | 29274 | 1 | 1313 | 0.1 % | 95.0 % | 4.4 % | 8 of 8 |
| 40 %: shortest first | 226 | 97 % | 13 % | 13 | 29690 | 7 | 897 | 0.0 % | 65.0 % | 3.0 % | 7 of 8 |
| 50 %: final output | 226 | 96 % | 82 % | 16 | 29445 | 4 | 1142 | 0.1 % | 80.0 % | 3.8 % | 8 of 8 |
| 50 %: final output, reached tests first | 226 | 96 % | 82 % | 17 | 29359 | 3 | 1228 | 0.1 % | 85.0 % | 4.1 % | 8 of 8 |
| 50 %: model without simulated | 226 | 98 % | 16 % | 13 | 29884 | 7 | 703 | 0.0 % | 65.0 % | 2.3 % | 7 of 8 |
| 50 %: fixed score only | 226 | 96 % | 82 % | 16 | 29420 | 4 | 1167 | 0.1 % | 80.0 % | 3.9 % | 8 of 8 |
| 50 %: static analysis | 226 | 7 % | 69 % | 9 | 2025 | 11 | 28562 | 0.4 % | 45.0 % | 93.3 % | 5 of 8 |
| 50 %: random | 226 | 88 % | 43 % | 13.6 | 26984.1 | 6.4 | 3602.9 | 0.1 % | 68.0 % | 11.8 % | 6.8 of 8 |
| 50 %: failure rate | 226 | 96 % | 83 % | 20 | 29450 | 0 | 1137 | 0.1 % | 100.0 % | 3.8 % | 8 of 8 |
| 50 %: most recent failure | 226 | 97 % | 82 % | 19 | 29700 | 1 | 887 | 0.1 % | 95.0 % | 3.0 % | 8 of 8 |
| 50 %: shortest first | 226 | 98 % | 16 % | 13 | 29916 | 7 | 671 | 0.0 % | 65.0 % | 2.2 % | 7 of 8 |
| 100 %: final output | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: final output, reached tests first | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: model without simulated | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: fixed score only | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: static analysis | 226 | 7 % | 70 % | 10 | 2089 | 10 | 28498 | 0.5 % | 50.0 % | 93.1 % | 5 of 8 |
| 100 %: random | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: failure rate | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: most recent failure | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |
| 100 %: shortest first | 226 | 100 % | 100 % | 20 | 30587 | 0 | 0 | 0.1 % | 100.0 % | 0.1 % | 8 of 8 |

## exploration

226 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all tests recorded | 0 of 20 | 0 of 6 | 0 of 14 | 0 of 8 | 0 % | 0.00 | 0.5 | 0 % | 8.53e-05 s | 0.0131 s | 0.67 |
| only chosen runs + 0% random | 4 of 20 | 2 of 6 | 2 of 14 | 3 of 8 | 0 % | 0.01 | 4.5 | 1 % | 0.00116 s | 0.015 s | 0.66 |
| only chosen runs + 5% random | 0.7 of 20 | 0 of 6 | 0.7 of 14 | 0.7 of 8 | 0 % | 0.00 | 7.9 | 2 % | 0.00263 s | 0.0203 s | 0.67 |
| only chosen runs + 10% random | 2 of 20 | 1 of 6 | 1 of 14 | 1.3 of 8 | 0 % | 0.00 | 14.3 | 4 % | 0.00476 s | 0.0242 s | 0.67 |
| only chosen runs + 20% random | 4.3 of 20 | 1.3 of 6 | 3 of 14 | 3.3 of 8 | 0 % | 0.00 | 27.7 | 7 % | 0.00925 s | 0.0312 s | 0.67 |
