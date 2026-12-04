# Setting comparisons (4 December 2026)

Setup, main results and limits: [summary.md](summary.md). Cells: failures caught (newly failing), tests per change, time share. Budget 20 %.

## theta_lo (a test below this risk is not run)

0.001, the default, catches as much as lower values; 0.01 loses failures.

| method | rtdrive single | rtdrive rolling | cJSON single | cJSON rolling |
|---|---|---|---|---|
| *failures there are* | 344 (220) in 81 commits | 700 (504) in 196 commits | 259 (259) in 55 commits | 539 (525) in 149 commits |
| model, theta_lo = 0.01 | 294 (180), 21 t, 14% | 596 (414), 19 t, 12% | 191 (191), 7 t, 6% | 403 (402), 8 t, 3% |
| model + simulated, theta_lo = 0.01 | 296 (182), 21 t, 14% | 604 (422), 20 t, 12% | 198 (198), 9 t, 6% | 413 (412), 10 t, 3% |
| model, theta_lo = 0.001 | 307 (193), 26 t, 15% | 636 (454), 26 t, 14% | 212 (212), 10 t, 6% | 423 (421), 11 t, 3% |
| model + simulated, theta_lo = 0.001 | 307 (193), 27 t, 15% | 636 (454), 27 t, 14% | 208 (208), 11 t, 6% | 426 (424), 12 t, 3% |
| model, theta_lo = 0.0001 | 307 (193), 27 t, 15% | 636 (454), 30 t, 15% | 212 (212), 11 t, 6% | 423 (421), 11 t, 3% |
| model + simulated, theta_lo = 0.0001 | 307 (193), 27 t, 16% | 636 (454), 28 t, 15% | 208 (208), 12 t, 7% | 426 (424), 12 t, 3% |
| model, theta_lo = 0 | 307 (193), 119 t, 22% | 636 (454), 103 t, 20% | 212 (212), 98 t, 18% | 425 (421), 102 t, 9% |
| model + simulated, theta_lo = 0 | 307 (193), 118 t, 22% | 636 (454), 101 t, 20% | 208 (208), 109 t, 18% | 426 (424), 103 t, 9% |

## Inputs left out

With simulated changes, single split only. History matters most on rtdrive (without it, many more tests are run for fewer failures); tags and history help on cJSON.

| method | rtdrive single | cJSON single |
|---|---|---|
| *failures there are* | 344 (220) in 81 commits | 259 (259) in 55 commits |
| all inputs | 307 (193), 27 t, 15% | 208 (208), 11 t, 6% |
| without history | 296 (193), 89 t, 20% | 193 (193), 11 t, 7% |
| without static graph | 308 (193), 33 t, 16% | 212 (212), 14 t, 7% |
| without tags | 306 (192), 26 t, 15% | 189 (189), 10 t, 6% |

## Little history (fewer than 20 runs)

No difference to read.

| method | rtdrive single | cJSON single |
|---|---|---|
| *failures there are* | 344 (220) in 81 commits | 259 (259) in 55 commits |
| min_runs 20, bypass | 307 (193), 27 t, 15% | 208 (208), 11 t, 6% |
| min_runs 20, median | 307 (193), 26 t, 16% | 210 (210), 11 t, 6% |

