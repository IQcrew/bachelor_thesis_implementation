# cjson, single (4 December 2026)

Single split: trained on the oldest 80 % of main, measured on the newest 20 %.
Blocks: train 680, test 170 from d6296762be (2020-12-17), 216 simulated.
Setup and limits: [summary.md](summary.md).

## budget

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 %: model | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 12 % | 0.21 | 10.2 | 6 % | 0.00287 s | 0.0183 s | 0.88 |
| 20 %: model + simulated | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 11.2 | 6 % | 0.00295 s | 0.0182 s | 0.88 |
| 20 %: fixed score only | 205 of 259 | 205 of 259 | 0 of 0 | 49 of 55 | 7 % | 0.13 | 17.2 | 9 % | 0.00413 s | 0.0249 s | 0.93 |
| 20 %: failure rate | 212 of 259 | 212 of 259 | 0 of 0 | 47 of 55 | 1 % | 0.02 | 118.5 | 20 % | 0.00958 s | 0.0164 s | 0.43 |
| 20 %: most recent failure | 210 of 259 | 210 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 135.3 | 21 % | 0.00966 s | 0.0167 s | 0.50 |
| 20 %: shortest first | 206 of 259 | 206 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 148.0 | 19 % | 0.00887 s | 0.0136 s | 0.81 |
| 20 %: random | 152.9 of 259 | 152.9 of 259 | 0 of 0 | 42.2 of 55 | 1 % | 0.01 | 118.9 | 20 % | 0.00948 s | 0.0282 s | 0.51 |
| 5 %: model | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 10 % | 0.18 | 11.1 | 3 % | 0.0012 s | 0.0103 s | 0.88 |
| 5 %: model + simulated | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 10 % | 0.18 | 11.1 | 2 % | 0.00114 s | 0.00503 s | 0.88 |
| 5 %: fixed score only | 186 of 259 | 186 of 259 | 0 of 0 | 49 of 55 | 7 % | 0.12 | 16.4 | 2 % | 0.00117 s | 0.00503 s | 0.93 |
| 5 %: failure rate | 159 of 259 | 159 of 259 | 0 of 0 | 43 of 55 | 1 % | 0.02 | 104.1 | 5 % | 0.00231 s | 0.00429 s | 0.43 |
| 5 %: most recent failure | 127 of 259 | 127 of 259 | 0 of 0 | 41 of 55 | 1 % | 0.02 | 91.8 | 5 % | 0.00216 s | 0.00366 s | 0.50 |
| 5 %: shortest first | 172 of 259 | 172 of 259 | 0 of 0 | 45 of 55 | 1 % | 0.01 | 143.0 | 4 % | 0.00201 s | 0.00294 s | 0.81 |
| 5 %: random | 126.8 of 259 | 126.8 of 259 | 0 of 0 | 39.3 of 55 | 1 % | 0.01 | 110.8 | 5 % | 0.00234 s | 0.0146 s | 0.51 |
| 10 %: model | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 13 % | 0.22 | 9.3 | 4 % | 0.00184 s | 0.0103 s | 0.88 |
| 10 %: model + simulated | 197 of 259 | 197 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 10.4 | 4 % | 0.00181 s | 0.0098 s | 0.88 |
| 10 %: fixed score only | 161 of 259 | 161 of 259 | 0 of 0 | 49 of 55 | 6 % | 0.12 | 14.9 | 5 % | 0.00245 s | 0.0197 s | 0.93 |
| 10 %: failure rate | 129 of 259 | 129 of 259 | 0 of 0 | 37 of 55 | 2 % | 0.03 | 42.8 | 10 % | 0.00476 s | 0.00851 s | 0.43 |
| 10 %: most recent failure | 186 of 259 | 186 of 259 | 0 of 0 | 47 of 55 | 1 % | 0.02 | 122.3 | 10 % | 0.00479 s | 0.0074 s | 0.50 |
| 10 %: shortest first | 190 of 259 | 190 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 145.0 | 9 % | 0.00428 s | 0.00688 s | 0.81 |
| 10 %: random | 136.1 of 259 | 136.1 of 259 | 0 of 0 | 38.7 of 55 | 1 % | 0.02 | 103.5 | 10 % | 0.00476 s | 0.0198 s | 0.51 |
| 50 %: model | 233 of 259 | 233 of 259 | 0 of 0 | 55 of 55 | 11 % | 0.20 | 12.5 | 19 % | 0.00874 s | 0.0474 s | 0.88 |
| 50 %: model + simulated | 213 of 259 | 213 of 259 | 0 of 0 | 55 of 55 | 10 % | 0.18 | 12.1 | 19 % | 0.0089 s | 0.0475 s | 0.88 |
| 50 %: fixed score only | 236 of 259 | 236 of 259 | 0 of 0 | 55 of 55 | 7 % | 0.13 | 19.7 | 24 % | 0.0114 s | 0.0461 s | 0.93 |
| 50 %: failure rate | 176 of 259 | 176 of 259 | 0 of 0 | 43 of 55 | 2 % | 0.05 | 41.4 | 50 % | 0.0236 s | 0.0433 s | 0.43 |
| 50 %: most recent failure | 235 of 259 | 235 of 259 | 0 of 0 | 53 of 55 | 1 % | 0.02 | 128.0 | 50 % | 0.0236 s | 0.0436 s | 0.50 |
| 50 %: shortest first | 230 of 259 | 230 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 154.2 | 47 % | 0.0223 s | 0.0433 s | 0.81 |
| 50 %: random | 202.9 of 259 | 202.9 of 259 | 0 of 0 | 49.7 of 55 | 1 % | 0.02 | 138.5 | 49 % | 0.0231 s | 0.047 s | 0.51 |

## static

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| static analysis, all reached | 259 of 259 | 259 of 259 | 0 of 0 | 55 of 55 | 10 % | 0.19 | 14.7 | 27 % | 0.0129 s | 0.0671 s | 0.74 |
| run all | 259 of 259 | 259 of 259 | 0 of 0 | 55 of 55 | 1 % | 0.02 | 157.2 | 100 % | 0.047 s | 0.0712 s | 0.65 |

## theta_lo

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| model, theta_lo = 0.01 | 191 of 259 | 191 of 259 | 0 of 0 | 49 of 55 | 15 % | 0.25 | 7.4 | 6 % | 0.0026 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.01 | 198 of 259 | 198 of 259 | 0 of 0 | 49 of 55 | 13 % | 0.23 | 8.8 | 6 % | 0.00271 s | 0.0182 s | 0.88 |
| model, theta_lo = 0.001 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 12 % | 0.21 | 10.2 | 6 % | 0.00287 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.001 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 11.2 | 6 % | 0.00295 s | 0.0182 s | 0.88 |
| model, theta_lo = 0.0001 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 12 % | 0.20 | 10.8 | 6 % | 0.00297 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.0001 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 10 % | 0.18 | 11.8 | 7 % | 0.00312 s | 0.0182 s | 0.88 |
| model, theta_lo = 0 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.03 | 98.0 | 18 % | 0.00865 s | 0.0293 s | 0.88 |
| model + simulated, theta_lo = 0 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 109.5 | 18 % | 0.00869 s | 0.0183 s | 0.88 |

## inputs

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| without history | 193 of 259 | 193 of 259 | 0 of 0 | 49 of 55 | 10 % | 0.18 | 11.3 | 7 % | 0.00308 s | 0.0259 s | 0.90 |
| without static graph | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 9 % | 0.16 | 14.4 | 7 % | 0.00321 s | 0.0259 s | 0.82 |
| without tags | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.20 | 9.8 | 6 % | 0.00303 s | 0.0259 s | 0.87 |
| all inputs | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 11.2 | 6 % | 0.00295 s | 0.0182 s | 0.88 |

## preprocessing

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pre-processing off, usual thresholds | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 10 % | 0.17 | 12.0 | 7 % | 0.00306 s | 0.027 s | 0.85 |
| pre-processing off, ranking only | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 101.1 | 19 % | 0.00879 s | 0.0274 s | 0.85 |
| pre-processing on, usual thresholds | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 11.2 | 6 % | 0.00295 s | 0.0182 s | 0.88 |
| pre-processing on, ranking only | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 109.5 | 18 % | 0.00869 s | 0.0183 s | 0.88 |

## little_history

170 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_runs 20, bypass | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 11.2 | 6 % | 0.00295 s | 0.0182 s | 0.88 |
| min_runs 20, median | 210 of 259 | 210 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.20 | 10.9 | 6 % | 0.00287 s | 0.0183 s | 0.87 |

## fractions by count

170 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 170 | 1 % | 6 % | 60 | 280 | 199 | 26181 | 17.6 % | 23.2 % | 98.2 % | 46 of 55 |
| 1 %: final output, reached tests first | 170 | 1 % | 5 % | 58 | 282 | 201 | 26179 | 17.1 % | 22.4 % | 98.2 % | 49 of 55 |
| 1 %: model without simulated | 170 | 1 % | 7 % | 64 | 276 | 195 | 26185 | 18.8 % | 24.7 % | 98.2 % | 50 of 55 |
| 1 %: fixed score only | 170 | 1 % | 1 % | 34 | 306 | 225 | 26155 | 10.0 % | 13.1 % | 98.0 % | 30 of 55 |
| 1 %: static analysis | 170 | 1 % | 1 % | 43 | 225 | 216 | 26236 | 16.0 % | 16.6 % | 98.3 % | 37 of 55 |
| 1 %: random | 170 | 1 % | 1 % | 3.1 | 336.9 | 255.9 | 26124.1 | 0.9 % | 1.2 % | 97.8 % | 3 of 55 |
| 1 %: failure rate | 170 | 1 % | 20 % | 26 | 314 | 233 | 26147 | 7.6 % | 10.0 % | 98.0 % | 22 of 55 |
| 1 %: most recent failure | 170 | 1 % | 6 % | 12 | 328 | 247 | 26133 | 3.5 % | 4.6 % | 97.8 % | 10 of 55 |
| 1 %: shortest first | 170 | 1 % | 0 % | 0 | 340 | 259 | 26121 | 0.0 % | 0.0 % | 97.8 % | 0 of 55 |
| 2 %: final output | 170 | 2 % | 10 % | 77 | 433 | 182 | 26028 | 15.1 % | 29.7 % | 97.7 % | 49 of 55 |
| 2 %: final output, reached tests first | 170 | 2 % | 8 % | 73 | 437 | 186 | 26024 | 14.3 % | 28.2 % | 97.7 % | 51 of 55 |
| 2 %: model without simulated | 170 | 2 % | 11 % | 77 | 433 | 182 | 26028 | 15.1 % | 29.7 % | 97.7 % | 51 of 55 |
| 2 %: fixed score only | 170 | 2 % | 2 % | 47 | 463 | 212 | 25998 | 9.2 % | 18.1 % | 97.5 % | 36 of 55 |
| 2 %: static analysis | 170 | 1 % | 2 % | 59 | 319 | 200 | 26142 | 15.6 % | 22.8 % | 98.1 % | 44 of 55 |
| 2 %: random | 170 | 2 % | 2 % | 4.5 | 505.5 | 254.5 | 25955.5 | 0.9 % | 1.7 % | 97.2 % | 4.3 of 55 |
| 2 %: failure rate | 170 | 2 % | 22 % | 36 | 474 | 223 | 25987 | 7.1 % | 13.9 % | 97.4 % | 27 of 55 |
| 2 %: most recent failure | 170 | 2 % | 9 % | 19 | 491 | 240 | 25970 | 3.7 % | 7.3 % | 97.3 % | 13 of 55 |
| 2 %: shortest first | 170 | 2 % | 0 % | 0 | 510 | 259 | 25951 | 0.0 % | 0.0 % | 97.1 % | 0 of 55 |
| 3 %: final output | 170 | 3 % | 15 % | 95 | 755 | 164 | 25706 | 11.2 % | 36.7 % | 96.6 % | 52 of 55 |
| 3 %: final output, reached tests first | 170 | 3 % | 12 % | 91 | 759 | 168 | 25702 | 10.7 % | 35.1 % | 96.5 % | 52 of 55 |
| 3 %: model without simulated | 170 | 3 % | 15 % | 100 | 750 | 159 | 25711 | 11.8 % | 38.6 % | 96.6 % | 53 of 55 |
| 3 %: fixed score only | 170 | 3 % | 3 % | 71 | 779 | 188 | 25682 | 8.4 % | 27.4 % | 96.4 % | 41 of 55 |
| 3 %: static analysis | 170 | 2 % | 5 % | 89 | 468 | 170 | 25993 | 16.0 % | 34.4 % | 97.6 % | 51 of 55 |
| 3 %: random | 170 | 3 % | 3 % | 7.4 | 842.6 | 251.6 | 25618.4 | 0.9 % | 2.9 % | 95.9 % | 6.1 of 55 |
| 3 %: failure rate | 170 | 3 % | 27 % | 53 | 797 | 206 | 25664 | 6.2 % | 20.5 % | 96.2 % | 30 of 55 |
| 3 %: most recent failure | 170 | 3 % | 13 % | 27 | 823 | 232 | 25638 | 3.2 % | 10.4 % | 96.1 % | 17 of 55 |
| 3 %: shortest first | 170 | 3 % | 0 % | 0 | 850 | 259 | 25611 | 0.0 % | 0.0 % | 95.8 % | 0 of 55 |
| 5 %: final output | 170 | 5 % | 19 % | 115 | 1245 | 144 | 25216 | 8.5 % | 44.4 % | 94.8 % | 53 of 55 |
| 5 %: final output, reached tests first | 170 | 5 % | 15 % | 105 | 1255 | 154 | 25206 | 7.7 % | 40.5 % | 94.7 % | 53 of 55 |
| 5 %: model without simulated | 170 | 5 % | 19 % | 120 | 1240 | 139 | 25221 | 8.8 % | 46.3 % | 94.8 % | 55 of 55 |
| 5 %: fixed score only | 170 | 5 % | 5 % | 88 | 1272 | 171 | 25189 | 6.5 % | 34.0 % | 94.6 % | 45 of 55 |
| 5 %: static analysis | 170 | 3 % | 6 % | 105 | 636 | 154 | 25825 | 14.2 % | 40.5 % | 97.0 % | 53 of 55 |
| 5 %: random | 170 | 5 % | 5 % | 12.3 | 1347.7 | 246.7 | 25113.3 | 0.9 % | 4.7 % | 94.0 % | 8.6 of 55 |
| 5 %: failure rate | 170 | 5 % | 35 % | 70 | 1290 | 189 | 25171 | 5.1 % | 27.0 % | 94.5 % | 30 of 55 |
| 5 %: most recent failure | 170 | 5 % | 17 % | 40 | 1320 | 219 | 25141 | 2.9 % | 15.4 % | 94.2 % | 22 of 55 |
| 5 %: shortest first | 170 | 5 % | 0 % | 0 | 1360 | 259 | 25101 | 0.0 % | 0.0 % | 93.9 % | 0 of 55 |
| 10 %: final output | 170 | 10 % | 38 % | 152 | 2568 | 107 | 23893 | 5.6 % | 58.7 % | 90.0 % | 55 of 55 |
| 10 %: final output, reached tests first | 170 | 10 % | 33 % | 130 | 2590 | 129 | 23871 | 4.8 % | 50.2 % | 89.8 % | 55 of 55 |
| 10 %: model without simulated | 170 | 10 % | 33 % | 155 | 2565 | 104 | 23896 | 5.7 % | 59.8 % | 90.0 % | 55 of 55 |
| 10 %: fixed score only | 170 | 10 % | 14 % | 118 | 2602 | 141 | 23859 | 4.3 % | 45.6 % | 89.7 % | 55 of 55 |
| 10 %: static analysis | 170 | 4 % | 12 % | 122 | 971 | 137 | 25490 | 11.2 % | 47.1 % | 95.9 % | 55 of 55 |
| 10 %: random | 170 | 10 % | 10 % | 23.9 | 2696.1 | 235.1 | 23764.9 | 0.9 % | 9.2 % | 89.0 % | 13 of 55 |
| 10 %: failure rate | 170 | 10 % | 67 % | 109 | 2611 | 150 | 23850 | 4.0 % | 42.1 % | 89.7 % | 32 of 55 |
| 10 %: most recent failure | 170 | 10 % | 22 % | 68 | 2652 | 191 | 23809 | 2.5 % | 26.3 % | 89.4 % | 29 of 55 |
| 10 %: shortest first | 170 | 10 % | 0 % | 4 | 2716 | 255 | 23745 | 0.1 % | 1.5 % | 88.9 % | 4 of 55 |
| 20 %: final output | 170 | 20 % | 72 % | 206 | 5123 | 53 | 21338 | 3.9 % | 79.5 % | 80.6 % | 55 of 55 |
| 20 %: final output, reached tests first | 170 | 20 % | 68 % | 171 | 5158 | 88 | 21303 | 3.2 % | 66.0 % | 80.4 % | 55 of 55 |
| 20 %: model without simulated | 170 | 20 % | 55 % | 204 | 5125 | 55 | 21336 | 3.8 % | 78.8 % | 80.6 % | 55 of 55 |
| 20 %: fixed score only | 170 | 20 % | 23 % | 161 | 5168 | 98 | 21293 | 3.0 % | 62.2 % | 80.3 % | 55 of 55 |
| 20 %: static analysis | 170 | 6 % | 17 % | 166 | 1494 | 93 | 24967 | 10.0 % | 64.1 % | 94.1 % | 55 of 55 |
| 20 %: random | 170 | 20 % | 20 % | 47.4 | 5281.6 | 211.6 | 21179.4 | 0.9 % | 18.3 % | 79.4 % | 21.5 of 55 |
| 20 %: failure rate | 170 | 20 % | 88 % | 160 | 5169 | 99 | 21292 | 3.0 % | 61.8 % | 80.3 % | 40 of 55 |
| 20 %: most recent failure | 170 | 20 % | 33 % | 105 | 5224 | 154 | 21237 | 2.0 % | 40.5 % | 79.9 % | 35 of 55 |
| 20 %: shortest first | 170 | 20 % | 0 % | 10 | 5319 | 249 | 21142 | 0.2 % | 3.9 % | 79.2 % | 7 of 55 |
| 30 %: final output | 170 | 30 % | 79 % | 237 | 7764 | 22 | 18697 | 3.0 % | 91.5 % | 70.9 % | 55 of 55 |
| 30 %: final output, reached tests first | 170 | 30 % | 78 % | 212 | 7789 | 47 | 18672 | 2.6 % | 81.9 % | 70.7 % | 55 of 55 |
| 30 %: model without simulated | 170 | 30 % | 75 % | 234 | 7767 | 25 | 18694 | 2.9 % | 90.3 % | 70.8 % | 55 of 55 |
| 30 %: fixed score only | 170 | 30 % | 33 % | 205 | 7796 | 54 | 18665 | 2.6 % | 79.2 % | 70.6 % | 55 of 55 |
| 30 %: static analysis | 170 | 8 % | 25 % | 208 | 1829 | 51 | 24632 | 10.2 % | 80.3 % | 93.0 % | 55 of 55 |
| 30 %: random | 170 | 30 % | 30 % | 71.5 | 7929.5 | 187.5 | 18531.5 | 0.9 % | 27.6 % | 69.6 % | 27.7 of 55 |
| 30 %: failure rate | 170 | 30 % | 88 % | 196 | 7805 | 63 | 18656 | 2.4 % | 75.7 % | 70.6 % | 46 of 55 |
| 30 %: most recent failure | 170 | 30 % | 68 % | 166 | 7835 | 93 | 18626 | 2.1 % | 64.1 % | 70.3 % | 39 of 55 |
| 30 %: shortest first | 170 | 30 % | 0 % | 21 | 7980 | 238 | 18481 | 0.3 % | 8.1 % | 69.2 % | 12 of 55 |
| 40 %: final output | 170 | 40 % | 84 % | 251 | 10424 | 8 | 16037 | 2.4 % | 96.9 % | 61.0 % | 55 of 55 |
| 40 %: final output, reached tests first | 170 | 40 % | 84 % | 243 | 10432 | 16 | 16029 | 2.3 % | 93.8 % | 60.9 % | 55 of 55 |
| 40 %: model without simulated | 170 | 40 % | 87 % | 251 | 10424 | 8 | 16037 | 2.4 % | 96.9 % | 61.0 % | 55 of 55 |
| 40 %: fixed score only | 170 | 40 % | 36 % | 226 | 10449 | 33 | 16012 | 2.1 % | 87.3 % | 60.8 % | 55 of 55 |
| 40 %: static analysis | 170 | 9 % | 26 % | 230 | 2047 | 29 | 24414 | 10.1 % | 88.8 % | 92.2 % | 55 of 55 |
| 40 %: random | 170 | 40 % | 40 % | 98.4 | 10576.6 | 160.6 | 15884.4 | 0.9 % | 38.0 % | 59.8 % | 33 of 55 |
| 40 %: failure rate | 170 | 40 % | 88 % | 228 | 10447 | 31 | 16014 | 2.1 % | 88.0 % | 60.8 % | 52 of 55 |
| 40 %: most recent failure | 170 | 40 % | 86 % | 200 | 10475 | 59 | 15986 | 1.9 % | 77.2 % | 60.6 % | 47 of 55 |
| 40 %: shortest first | 170 | 40 % | 0 % | 29 | 10646 | 230 | 15815 | 0.3 % | 11.2 % | 59.3 % | 13 of 55 |
| 50 %: final output | 170 | 50 % | 88 % | 259 | 13125 | 0 | 13336 | 1.9 % | 100.0 % | 50.9 % | 55 of 55 |
| 50 %: final output, reached tests first | 170 | 50 % | 88 % | 259 | 13125 | 0 | 13336 | 1.9 % | 100.0 % | 50.9 % | 55 of 55 |
| 50 %: model without simulated | 170 | 50 % | 92 % | 259 | 13125 | 0 | 13336 | 1.9 % | 100.0 % | 50.9 % | 55 of 55 |
| 50 %: fixed score only | 170 | 50 % | 37 % | 259 | 13125 | 0 | 13336 | 1.9 % | 100.0 % | 50.9 % | 55 of 55 |
| 50 %: static analysis | 170 | 9 % | 27 % | 259 | 2199 | 0 | 24262 | 10.5 % | 100.0 % | 91.8 % | 55 of 55 |
| 50 %: random | 170 | 50 % | 50 % | 126.4 | 13257.6 | 132.6 | 13203.4 | 0.9 % | 48.8 % | 49.9 % | 38.7 of 55 |
| 50 %: failure rate | 170 | 50 % | 91 % | 239 | 13145 | 20 | 13316 | 1.8 % | 92.3 % | 50.7 % | 52 of 55 |
| 50 %: most recent failure | 170 | 50 % | 89 % | 224 | 13160 | 35 | 13301 | 1.7 % | 86.5 % | 50.6 % | 51 of 55 |
| 50 %: shortest first | 170 | 50 % | 0 % | 43 | 13341 | 216 | 13120 | 0.3 % | 16.6 % | 49.3 % | 17 of 55 |
| 100 %: final output | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: final output, reached tests first | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: model without simulated | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: fixed score only | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: static analysis | 170 | 9 % | 27 % | 259 | 2244 | 0 | 24217 | 10.3 % | 100.0 % | 91.6 % | 55 of 55 |
| 100 %: random | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: failure rate | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: most recent failure | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: shortest first | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |

## fractions by time

170 changes evaluated.

| method | changes | tests run | time run | true pos. | false pos. | false neg. | true neg. | precision | recall | accuracy | failing changes with a failure caught |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 %: final output | 170 | 75 % | 1 % | 172 | 19966 | 87 | 6495 | 0.9 % | 66.4 % | 25.0 % | 45 of 55 |
| 1 %: final output, reached tests first | 170 | 75 % | 1 % | 172 | 19936 | 87 | 6525 | 0.9 % | 66.4 % | 25.1 % | 45 of 55 |
| 1 %: model without simulated | 170 | 75 % | 1 % | 172 | 19985 | 87 | 6476 | 0.9 % | 66.4 % | 24.9 % | 45 of 55 |
| 1 %: fixed score only | 170 | 75 % | 1 % | 170 | 19869 | 89 | 6592 | 0.8 % | 65.6 % | 25.3 % | 45 of 55 |
| 1 %: static analysis | 170 | 7 % | 0 % | 172 | 1675 | 87 | 24786 | 9.3 % | 66.4 % | 93.4 % | 45 of 55 |
| 1 %: random | 170 | 47 % | 1 % | 85.2 | 12371.4 | 173.8 | 14089.6 | 0.7 % | 32.9 % | 53.0 % | 29.4 of 55 |
| 1 %: failure rate | 170 | 35 % | 1 % | 141 | 9252 | 118 | 17209 | 1.5 % | 54.4 % | 64.9 % | 41 of 55 |
| 1 %: most recent failure | 170 | 34 % | 1 % | 116 | 8921 | 143 | 17540 | 1.3 % | 44.8 % | 66.1 % | 35 of 55 |
| 1 %: shortest first | 170 | 81 % | 1 % | 122 | 21435 | 137 | 5026 | 0.6 % | 47.1 % | 19.3 % | 37 of 55 |
| 2 %: final output | 170 | 90 % | 2 % | 172 | 23797 | 87 | 2664 | 0.7 % | 66.4 % | 10.6 % | 45 of 55 |
| 2 %: final output, reached tests first | 170 | 90 % | 2 % | 172 | 23797 | 87 | 2664 | 0.7 % | 66.4 % | 10.6 % | 45 of 55 |
| 2 %: model without simulated | 170 | 90 % | 2 % | 172 | 23797 | 87 | 2664 | 0.7 % | 66.4 % | 10.6 % | 45 of 55 |
| 2 %: fixed score only | 170 | 90 % | 2 % | 172 | 23794 | 87 | 2667 | 0.7 % | 66.4 % | 10.6 % | 45 of 55 |
| 2 %: static analysis | 170 | 7 % | 0 % | 172 | 1696 | 87 | 24765 | 9.2 % | 66.4 % | 93.3 % | 45 of 55 |
| 2 %: random | 170 | 87 % | 2 % | 164.8 | 22982.4 | 94.2 | 3478.6 | 0.7 % | 63.6 % | 13.6 % | 43.9 of 55 |
| 2 %: failure rate | 170 | 85 % | 2 % | 172 | 22522 | 87 | 3939 | 0.8 % | 66.4 % | 15.4 % | 45 of 55 |
| 2 %: most recent failure | 170 | 87 % | 2 % | 170 | 23149 | 89 | 3312 | 0.7 % | 65.6 % | 13.0 % | 45 of 55 |
| 2 %: shortest first | 170 | 90 % | 2 % | 172 | 23798 | 87 | 2663 | 0.7 % | 66.4 % | 10.6 % | 45 of 55 |
| 3 %: final output | 170 | 82 % | 2 % | 179 | 21707 | 80 | 4754 | 0.8 % | 69.1 % | 18.5 % | 49 of 55 |
| 3 %: final output, reached tests first | 170 | 78 % | 2 % | 170 | 20801 | 89 | 5660 | 0.8 % | 65.6 % | 21.8 % | 49 of 55 |
| 3 %: model without simulated | 170 | 82 % | 2 % | 178 | 21646 | 81 | 4815 | 0.8 % | 68.7 % | 18.7 % | 49 of 55 |
| 3 %: fixed score only | 170 | 80 % | 3 % | 179 | 21194 | 80 | 5267 | 0.8 % | 69.1 % | 20.4 % | 49 of 55 |
| 3 %: static analysis | 170 | 7 % | 1 % | 179 | 1762 | 80 | 24699 | 9.2 % | 69.1 % | 93.1 % | 49 of 55 |
| 3 %: random | 170 | 53 % | 3 % | 97.4 | 14035.3 | 161.6 | 12425.7 | 0.7 % | 37.6 % | 46.9 % | 32.9 of 55 |
| 3 %: failure rate | 170 | 10 % | 3 % | 74 | 2711 | 185 | 23750 | 2.7 % | 28.6 % | 89.2 % | 33 of 55 |
| 3 %: most recent failure | 170 | 28 % | 3 % | 117 | 7305 | 142 | 19156 | 1.6 % | 45.2 % | 72.1 % | 35 of 55 |
| 3 %: shortest first | 170 | 90 % | 2 % | 172 | 23968 | 87 | 2493 | 0.7 % | 66.4 % | 10.0 % | 45 of 55 |
| 5 %: final output | 170 | 74 % | 5 % | 190 | 19708 | 69 | 6753 | 1.0 % | 73.4 % | 26.0 % | 49 of 55 |
| 5 %: final output, reached tests first | 170 | 71 % | 5 % | 189 | 18885 | 70 | 7576 | 1.0 % | 73.0 % | 29.1 % | 49 of 55 |
| 5 %: model without simulated | 170 | 75 % | 5 % | 190 | 19825 | 69 | 6636 | 0.9 % | 73.4 % | 25.5 % | 49 of 55 |
| 5 %: fixed score only | 170 | 77 % | 5 % | 185 | 20474 | 74 | 5987 | 0.9 % | 71.4 % | 23.1 % | 49 of 55 |
| 5 %: static analysis | 170 | 8 % | 2 % | 187 | 1817 | 72 | 24644 | 9.3 % | 72.2 % | 92.9 % | 49 of 55 |
| 5 %: random | 170 | 71 % | 5 % | 130.4 | 18868.9 | 128.6 | 7592.1 | 0.7 % | 50.3 % | 28.9 % | 38.7 of 55 |
| 5 %: failure rate | 170 | 69 % | 5 % | 160 | 18203 | 99 | 8258 | 0.9 % | 61.8 % | 31.5 % | 43 of 55 |
| 5 %: most recent failure | 170 | 57 % | 5 % | 136 | 15165 | 123 | 11296 | 0.9 % | 52.5 % | 42.8 % | 41 of 55 |
| 5 %: shortest first | 170 | 91 % | 4 % | 172 | 24138 | 87 | 2323 | 0.7 % | 66.4 % | 9.3 % | 45 of 55 |
| 10 %: final output | 170 | 89 % | 10 % | 198 | 23652 | 61 | 2809 | 0.8 % | 76.4 % | 11.3 % | 49 of 55 |
| 10 %: final output, reached tests first | 170 | 81 % | 10 % | 182 | 21504 | 77 | 4957 | 0.8 % | 70.3 % | 19.2 % | 49 of 55 |
| 10 %: model without simulated | 170 | 89 % | 10 % | 199 | 23577 | 60 | 2884 | 0.8 % | 76.8 % | 11.5 % | 49 of 55 |
| 10 %: fixed score only | 170 | 86 % | 10 % | 194 | 22819 | 65 | 3642 | 0.8 % | 74.9 % | 14.4 % | 49 of 55 |
| 10 %: static analysis | 170 | 8 % | 4 % | 194 | 1887 | 65 | 24574 | 9.3 % | 74.9 % | 92.7 % | 49 of 55 |
| 10 %: random | 170 | 67 % | 10 % | 136.2 | 17672.5 | 122.8 | 8788.5 | 0.8 % | 52.6 % | 33.4 % | 38.6 of 55 |
| 10 %: failure rate | 170 | 29 % | 10 % | 136 | 7483 | 123 | 18978 | 1.8 % | 52.5 % | 71.5 % | 39 of 55 |
| 10 %: most recent failure | 170 | 81 % | 10 % | 187 | 21380 | 72 | 5081 | 0.9 % | 72.2 % | 19.7 % | 47 of 55 |
| 10 %: shortest first | 170 | 92 % | 9 % | 190 | 24460 | 69 | 2001 | 0.8 % | 73.4 % | 8.2 % | 49 of 55 |
| 20 %: final output | 170 | 94 % | 20 % | 210 | 24815 | 49 | 1646 | 0.8 % | 81.1 % | 6.9 % | 49 of 55 |
| 20 %: final output, reached tests first | 170 | 83 % | 20 % | 188 | 21978 | 71 | 4483 | 0.8 % | 72.6 % | 17.5 % | 49 of 55 |
| 20 %: model without simulated | 170 | 93 % | 20 % | 212 | 24618 | 47 | 1843 | 0.9 % | 81.9 % | 7.7 % | 49 of 55 |
| 20 %: fixed score only | 170 | 91 % | 20 % | 208 | 24019 | 51 | 2442 | 0.9 % | 80.3 % | 9.9 % | 49 of 55 |
| 20 %: static analysis | 170 | 8 % | 6 % | 208 | 1978 | 51 | 24483 | 9.5 % | 80.3 % | 92.4 % | 49 of 55 |
| 20 %: random | 170 | 75 % | 20 % | 150.9 | 19833 | 108.1 | 6628.0 | 0.8 % | 58.3 % | 25.4 % | 41.5 of 55 |
| 20 %: failure rate | 170 | 73 % | 21 % | 174 | 19234 | 85 | 7227 | 0.9 % | 67.2 % | 27.7 % | 46 of 55 |
| 20 %: most recent failure | 170 | 92 % | 21 % | 213 | 24423 | 46 | 2038 | 0.9 % | 82.2 % | 8.4 % | 49 of 55 |
| 20 %: shortest first | 170 | 94 % | 19 % | 206 | 24954 | 53 | 1507 | 0.8 % | 79.5 % | 6.4 % | 49 of 55 |
| 30 %: final output | 170 | 93 % | 30 % | 241 | 24731 | 18 | 1730 | 1.0 % | 93.1 % | 7.4 % | 55 of 55 |
| 30 %: final output, reached tests first | 170 | 91 % | 30 % | 240 | 24153 | 19 | 2308 | 1.0 % | 92.7 % | 9.5 % | 55 of 55 |
| 30 %: model without simulated | 170 | 94 % | 30 % | 243 | 24863 | 16 | 1598 | 1.0 % | 93.8 % | 6.9 % | 55 of 55 |
| 30 %: fixed score only | 170 | 94 % | 30 % | 238 | 24878 | 21 | 1583 | 0.9 % | 91.9 % | 6.8 % | 54 of 55 |
| 30 %: static analysis | 170 | 9 % | 15 % | 241 | 2089 | 18 | 24372 | 10.3 % | 93.1 % | 92.1 % | 55 of 55 |
| 30 %: random | 170 | 80 % | 30 % | 174 | 21120.3 | 85 | 5340.7 | 0.8 % | 67.2 % | 20.6 % | 45.4 of 55 |
| 30 %: failure rate | 170 | 21 % | 29 % | 139 | 5406 | 120 | 21055 | 2.5 % | 53.7 % | 79.3 % | 42 of 55 |
| 30 %: most recent failure | 170 | 38 % | 29 % | 164 | 9937 | 95 | 16524 | 1.6 % | 63.3 % | 62.5 % | 41 of 55 |
| 30 %: shortest first | 170 | 96 % | 30 % | 221 | 25449 | 38 | 1012 | 0.9 % | 85.3 % | 4.6 % | 49 of 55 |
| 40 %: final output | 170 | 96 % | 39 % | 248 | 25479 | 11 | 982 | 1.0 % | 95.8 % | 4.6 % | 55 of 55 |
| 40 %: final output, reached tests first | 170 | 89 % | 40 % | 240 | 23446 | 19 | 3015 | 1.0 % | 92.7 % | 12.2 % | 55 of 55 |
| 40 %: model without simulated | 170 | 96 % | 39 % | 245 | 25465 | 14 | 996 | 1.0 % | 94.6 % | 4.6 % | 55 of 55 |
| 40 %: fixed score only | 170 | 97 % | 39 % | 245 | 25584 | 14 | 877 | 0.9 % | 94.6 % | 4.2 % | 54 of 55 |
| 40 %: static analysis | 170 | 9 % | 16 % | 248 | 2150 | 11 | 24311 | 10.3 % | 95.8 % | 91.9 % | 55 of 55 |
| 40 %: random | 170 | 85 % | 40 % | 188.9 | 22609.7 | 70.1 | 3851.3 | 0.8 % | 72.9 % | 15.1 % | 46.8 of 55 |
| 40 %: failure rate | 170 | 35 % | 39 % | 183 | 9147 | 76 | 17314 | 2.0 % | 70.7 % | 65.5 % | 45 of 55 |
| 40 %: most recent failure | 170 | 63 % | 39 % | 203 | 16695 | 56 | 9766 | 1.2 % | 78.4 % | 37.3 % | 49 of 55 |
| 40 %: shortest first | 170 | 97 % | 39 % | 230 | 25810 | 29 | 651 | 0.9 % | 88.8 % | 3.3 % | 49 of 55 |
| 50 %: final output | 170 | 96 % | 49 % | 249 | 25363 | 10 | 1098 | 1.0 % | 96.1 % | 5.0 % | 55 of 55 |
| 50 %: final output, reached tests first | 170 | 94 % | 49 % | 250 | 24943 | 9 | 1518 | 1.0 % | 96.5 % | 6.6 % | 55 of 55 |
| 50 %: model without simulated | 170 | 96 % | 49 % | 248 | 25388 | 11 | 1073 | 1.0 % | 95.8 % | 4.9 % | 55 of 55 |
| 50 %: fixed score only | 170 | 95 % | 49 % | 246 | 25169 | 13 | 1292 | 1.0 % | 95.0 % | 5.8 % | 54 of 55 |
| 50 %: static analysis | 170 | 9 % | 18 % | 249 | 2165 | 10 | 24296 | 10.3 % | 96.1 % | 91.9 % | 55 of 55 |
| 50 %: random | 170 | 89 % | 50 % | 205.7 | 23472.1 | 53.3 | 2988.9 | 0.9 % | 79.4 % | 12.0 % | 49.5 of 55 |
| 50 %: failure rate | 170 | 38 % | 51 % | 210 | 9850 | 49 | 16611 | 2.1 % | 81.1 % | 63.0 % | 48 of 55 |
| 50 %: most recent failure | 170 | 80 % | 51 % | 235 | 21114 | 24 | 5347 | 1.1 % | 90.7 % | 20.9 % | 53 of 55 |
| 50 %: shortest first | 170 | 98 % | 47 % | 230 | 25980 | 29 | 481 | 0.9 % | 88.8 % | 2.7 % | 49 of 55 |
| 100 %: final output | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: final output, reached tests first | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: model without simulated | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: fixed score only | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: static analysis | 170 | 9 % | 27 % | 259 | 2244 | 0 | 24217 | 10.3 % | 100.0 % | 91.6 % | 55 of 55 |
| 100 %: random | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: failure rate | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: most recent failure | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |
| 100 %: shortest first | 170 | 100 % | 100 % | 259 | 26461 | 0 | 0 | 1.0 % | 100.0 % | 1.0 % | 55 of 55 |

## real commits: budget

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 %: model | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 4.0 | 2 % | 0.00101 s | 0.0107 s | - |
| 20 %: model + simulated | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.7 | 3 % | 0.00125 s | 0.0139 s | - |
| 20 %: fixed score only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 12.0 | 6 % | 0.0027 s | 0.0109 s | - |
| 20 %: failure rate | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 118.7 | 20 % | 0.00948 s | 0.0164 s | - |
| 20 %: most recent failure | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 137.1 | 20 % | 0.00953 s | 0.0167 s | - |
| 20 %: shortest first | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 148.2 | 19 % | 0.00877 s | 0.0136 s | - |
| 20 %: random | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 119.4 | 20 % | 0.00941 s | 0.0254 s | - |
| 5 %: model | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.2 | 1 % | 0.000512 s | 0.00355 s | - |
| 5 %: model + simulated | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.0 | 1 % | 0.000542 s | 0.00355 s | - |
| 5 %: fixed score only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 11.0 | 2 % | 0.000743 s | 0.00354 s | - |
| 5 %: failure rate | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 104.5 | 5 % | 0.00233 s | 0.00429 s | - |
| 5 %: most recent failure | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 87.3 | 5 % | 0.00215 s | 0.00366 s | - |
| 5 %: shortest first | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 143.2 | 4 % | 0.00203 s | 0.00294 s | - |
| 5 %: random | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 113.1 | 5 % | 0.00232 s | 0.00479 s | - |
| 10 %: model | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 3.8 | 2 % | 0.000717 s | 0.00539 s | - |
| 10 %: model + simulated | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.5 | 2 % | 0.000762 s | 0.00484 s | - |
| 10 %: fixed score only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 9.6 | 3 % | 0.00152 s | 0.00618 s | - |
| 10 %: failure rate | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 42.4 | 10 % | 0.00473 s | 0.00851 s | - |
| 10 %: most recent failure | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 124.1 | 10 % | 0.00475 s | 0.0074 s | - |
| 10 %: shortest first | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 145.2 | 9 % | 0.00426 s | 0.00688 s | - |
| 10 %: random | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 101.2 | 10 % | 0.00472 s | 0.0192 s | - |
| 50 %: model | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.9 | 7 % | 0.00342 s | 0.0267 s | - |
| 50 %: model + simulated | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.1 | 8 % | 0.0038 s | 0.0272 s | - |
| 50 %: fixed score only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 13.3 | 16 % | 0.00732 s | 0.0257 s | - |
| 50 %: failure rate | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 40.9 | 50 % | 0.0232 s | 0.0433 s | - |
| 50 %: most recent failure | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 129.8 | 50 % | 0.0232 s | 0.0436 s | - |
| 50 %: shortest first | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 154.4 | 47 % | 0.022 s | 0.0433 s | - |
| 50 %: random | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 137.9 | 49 % | 0.023 s | 0.0459 s | - |

## real commits: static

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| static analysis, all reached | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 7.5 | 12 % | 0.00538 s | 0.044 s | - |
| run all | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 157.4 | 100 % | 0.0466 s | 0.0712 s | - |

## real commits: theta_lo

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| model, theta_lo = 0.01 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 2.9 | 2 % | 0.000892 s | 0.0107 s | - |
| model + simulated, theta_lo = 0.01 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.3 | 3 % | 0.00125 s | 0.0139 s | - |
| model, theta_lo = 0.001 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 4.0 | 2 % | 0.00101 s | 0.0107 s | - |
| model + simulated, theta_lo = 0.001 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.7 | 3 % | 0.00125 s | 0.0139 s | - |
| model, theta_lo = 0.0001 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.4 | 3 % | 0.0012 s | 0.0107 s | - |
| model + simulated, theta_lo = 0.0001 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 8.4 | 4 % | 0.00163 s | 0.0139 s | - |
| model, theta_lo = 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 71.2 | 15 % | 0.00678 s | 0.0293 s | - |
| model + simulated, theta_lo = 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 89.5 | 14 % | 0.0066 s | 0.0183 s | - |

## real commits: inputs

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| without history | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.8 | 3 % | 0.00137 s | 0.0107 s | - |
| without static graph | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 8.7 | 3 % | 0.00145 s | 0.00982 s | - |
| without tags | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 4.7 | 3 % | 0.00124 s | 0.0141 s | - |
| all inputs | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.7 | 3 % | 0.00125 s | 0.0139 s | - |

## real commits: preprocessing

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pre-processing off, usual thresholds | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 5.1 | 3 % | 0.00117 s | 0.0108 s | - |
| pre-processing off, ranking only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 68.3 | 14 % | 0.00665 s | 0.0182 s | - |
| pre-processing on, usual thresholds | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.7 | 3 % | 0.00125 s | 0.0139 s | - |
| pre-processing on, ranking only | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 89.5 | 14 % | 0.0066 s | 0.0183 s | - |

## real commits: little_history

59 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_runs 20, bypass | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.7 | 3 % | 0.00125 s | 0.0139 s | - |
| min_runs 20, median | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 % | - | 6.5 | 2 % | 0.00116 s | 0.00982 s | - |

## generated commits: budget

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 %: model | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.4 | 8 % | 0.00386 s | 0.0183 s | 0.88 |
| 20 %: model + simulated | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.6 | 8 % | 0.00385 s | 0.0182 s | 0.88 |
| 20 %: fixed score only | 205 of 259 | 205 of 259 | 0 of 0 | 49 of 55 | 9 % | 0.17 | 20.0 | 10 % | 0.00488 s | 0.0249 s | 0.93 |
| 20 %: failure rate | 212 of 259 | 212 of 259 | 0 of 0 | 47 of 55 | 2 % | 0.03 | 118.3 | 20 % | 0.00964 s | 0.0164 s | 0.43 |
| 20 %: most recent failure | 210 of 259 | 210 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.03 | 134.3 | 21 % | 0.00974 s | 0.0167 s | 0.50 |
| 20 %: shortest first | 206 of 259 | 206 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 147.9 | 19 % | 0.00892 s | 0.0136 s | 0.81 |
| 20 %: random | 152.9 of 259 | 152.9 of 259 | 0 of 0 | 42.2 of 55 | 1 % | 0.02 | 118.6 | 20 % | 0.00951 s | 0.0282 s | 0.51 |
| 5 %: model | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 12 % | 0.20 | 14.3 | 3 % | 0.00156 s | 0.0103 s | 0.88 |
| 5 %: model + simulated | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 12 % | 0.20 | 14.4 | 3 % | 0.00146 s | 0.00503 s | 0.88 |
| 5 %: fixed score only | 186 of 259 | 186 of 259 | 0 of 0 | 49 of 55 | 9 % | 0.16 | 19.3 | 3 % | 0.0014 s | 0.00503 s | 0.93 |
| 5 %: failure rate | 159 of 259 | 159 of 259 | 0 of 0 | 43 of 55 | 1 % | 0.03 | 103.9 | 5 % | 0.0023 s | 0.00336 s | 0.43 |
| 5 %: most recent failure | 127 of 259 | 127 of 259 | 0 of 0 | 41 of 55 | 1 % | 0.02 | 94.1 | 5 % | 0.00216 s | 0.00366 s | 0.50 |
| 5 %: shortest first | 172 of 259 | 172 of 259 | 0 of 0 | 45 of 55 | 1 % | 0.02 | 142.9 | 4 % | 0.002 s | 0.00273 s | 0.81 |
| 5 %: random | 126.8 of 259 | 126.8 of 259 | 0 of 0 | 39.3 of 55 | 1 % | 0.02 | 109.6 | 5 % | 0.00235 s | 0.0146 s | 0.51 |
| 10 %: model | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 15 % | 0.25 | 12.3 | 5 % | 0.00244 s | 0.0103 s | 0.88 |
| 10 %: model + simulated | 197 of 259 | 197 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.23 | 13.0 | 5 % | 0.00236 s | 0.0098 s | 0.88 |
| 10 %: fixed score only | 161 of 259 | 161 of 259 | 0 of 0 | 49 of 55 | 8 % | 0.14 | 17.7 | 6 % | 0.00295 s | 0.0197 s | 0.93 |
| 10 %: failure rate | 129 of 259 | 129 of 259 | 0 of 0 | 37 of 55 | 3 % | 0.05 | 43.1 | 10 % | 0.00478 s | 0.00851 s | 0.43 |
| 10 %: most recent failure | 186 of 259 | 186 of 259 | 0 of 0 | 47 of 55 | 1 % | 0.03 | 121.4 | 10 % | 0.0048 s | 0.0074 s | 0.50 |
| 10 %: shortest first | 190 of 259 | 190 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.02 | 144.9 | 9 % | 0.00429 s | 0.00688 s | 0.81 |
| 10 %: random | 136.1 of 259 | 136.1 of 259 | 0 of 0 | 38.7 of 55 | 1 % | 0.02 | 104.7 | 10 % | 0.00479 s | 0.0198 s | 0.51 |
| 50 %: model | 233 of 259 | 233 of 259 | 0 of 0 | 55 of 55 | 13 % | 0.23 | 16.0 | 24 % | 0.0116 s | 0.0474 s | 0.88 |
| 50 %: model + simulated | 213 of 259 | 213 of 259 | 0 of 0 | 55 of 55 | 13 % | 0.22 | 15.3 | 25 % | 0.0116 s | 0.0475 s | 0.88 |
| 50 %: fixed score only | 236 of 259 | 236 of 259 | 0 of 0 | 55 of 55 | 9 % | 0.17 | 23.2 | 29 % | 0.0136 s | 0.0461 s | 0.93 |
| 50 %: failure rate | 176 of 259 | 176 of 259 | 0 of 0 | 43 of 55 | 4 % | 0.07 | 41.7 | 50 % | 0.0238 s | 0.0433 s | 0.43 |
| 50 %: most recent failure | 235 of 259 | 235 of 259 | 0 of 0 | 53 of 55 | 2 % | 0.03 | 127.0 | 50 % | 0.0238 s | 0.0436 s | 0.50 |
| 50 %: shortest first | 230 of 259 | 230 of 259 | 0 of 0 | 49 of 55 | 1 % | 0.03 | 154.1 | 47 % | 0.0224 s | 0.0433 s | 0.81 |
| 50 %: random | 202.9 of 259 | 202.9 of 259 | 0 of 0 | 49.7 of 55 | 1 % | 0.03 | 138.7 | 49 % | 0.0231 s | 0.047 s | 0.51 |

## generated commits: static

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| static analysis, all reached | 259 of 259 | 259 of 259 | 0 of 0 | 55 of 55 | 13 % | 0.22 | 18.5 | 36 % | 0.0169 s | 0.0671 s | 0.74 |
| run all | 259 of 259 | 259 of 259 | 0 of 0 | 55 of 55 | 1 % | 0.03 | 157.1 | 100 % | 0.0473 s | 0.0712 s | 0.65 |

## generated commits: theta_lo

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| model, theta_lo = 0.01 | 191 of 259 | 191 of 259 | 0 of 0 | 49 of 55 | 18 % | 0.28 | 9.8 | 7 % | 0.0035 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.01 | 198 of 259 | 198 of 259 | 0 of 0 | 49 of 55 | 18 % | 0.29 | 10.2 | 7 % | 0.00349 s | 0.0182 s | 0.88 |
| model, theta_lo = 0.001 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.4 | 8 % | 0.00386 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.001 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.6 | 8 % | 0.00385 s | 0.0182 s | 0.88 |
| model, theta_lo = 0.0001 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.7 | 8 % | 0.0039 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0.0001 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.23 | 13.7 | 8 % | 0.0039 s | 0.0182 s | 0.88 |
| model, theta_lo = 0 | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 2 % | 0.03 | 112.3 | 20 % | 0.00964 s | 0.0183 s | 0.88 |
| model + simulated, theta_lo = 0 | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 2 % | 0.03 | 120.1 | 21 % | 0.0098 s | 0.0182 s | 0.88 |

## generated commits: inputs

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| without history | 193 of 259 | 193 of 259 | 0 of 0 | 49 of 55 | 13 % | 0.22 | 13.7 | 8 % | 0.00399 s | 0.0259 s | 0.90 |
| without static graph | 212 of 259 | 212 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.19 | 17.5 | 9 % | 0.00414 s | 0.0259 s | 0.82 |
| without tags | 189 of 259 | 189 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.23 | 12.5 | 8 % | 0.00398 s | 0.0259 s | 0.87 |
| all inputs | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.6 | 8 % | 0.00385 s | 0.0182 s | 0.88 |

## generated commits: preprocessing

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pre-processing off, usual thresholds | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 11 % | 0.20 | 15.7 | 9 % | 0.00407 s | 0.027 s | 0.85 |
| pre-processing off, ranking only | 200 of 259 | 200 of 259 | 0 of 0 | 49 of 55 | 2 % | 0.03 | 118.6 | 21 % | 0.00993 s | 0.0274 s | 0.85 |
| pre-processing on, usual thresholds | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.6 | 8 % | 0.00385 s | 0.0182 s | 0.88 |
| pre-processing on, ranking only | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 2 % | 0.03 | 120.1 | 21 % | 0.0098 s | 0.0182 s | 0.88 |

## generated commits: little_history

111 changes evaluated.

| method | failures caught | new | repeats | failing changes | precision | F1 | tests per change | time of full suite | mean time | longest change | APFDc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min_runs 20, bypass | 208 of 259 | 208 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.23 | 13.6 | 8 % | 0.00385 s | 0.0182 s | 0.88 |
| min_runs 20, median | 210 of 259 | 210 of 259 | 0 of 0 | 49 of 55 | 14 % | 0.24 | 13.3 | 8 % | 0.00377 s | 0.0183 s | 0.87 |
