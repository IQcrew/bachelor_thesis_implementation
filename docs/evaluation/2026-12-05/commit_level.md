# Failing commits caught (5 December 2026)

A failing commit is caught if the selected tests include at least one test that fails in it. Cells: share (number).

- 1 to 20 %: first X % of that commit's suite time, in the method's order (model and fixed score: risk / duration); no thresholds.
- Average mode: 5 % target for the mean share per commit, score overhead 0; the achieved mean share is in brackets after the number. Baselines have no risk, so no average mode.
- Model: without simulated changes. Random: mean of 10 seeds.
- Setup, histories and stored tags: [comparison.md](comparison.md).

## rtdrive, rolling: 196 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 97% (190) | 97% (191) | 97% (191) | 97% (191) | 97% (190; 5.2%) |
| random | 49% (95.7) | 86% (168.4) | 97% (191) | 96% (188.8) | - |
| failure rate | 53% (103) | 93% (183) | 97% (191) | 96% (188) | - |
| shortest first | 92% (181) | 97% (191) | 97% (191) | 97% (191) | - |
| fixed score only | 85% (166) | 96% (189) | 97% (191) | 97% (191) | 78% (153; 5.7%) |

## cJSON, rolling: 149 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 83% (124) | 89% (133) | 90% (134) | 90% (134) | 91% (135; 4.8%) |
| random | 56% (83.2) | 73% (108.6) | 72% (106.8) | 77% (114) | - |
| failure rate | 75% (112) | 81% (121) | 64% (95) | 86% (128) | - |
| shortest first | 70% (104) | 83% (124) | 91% (135) | 91% (135) | - |
| fixed score only | 83% (124) | 89% (132) | 91% (135) | 91% (136) | 86% (128; 4.9%) |

## rtdrive, single: 81 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 94% (76) | 96% (78) | 96% (78) | 96% (78) | 91% (74; 5.2%) |
| random | 48% (38.7) | 83% (67.2) | 96% (78) | 95% (76.8) | - |
| failure rate | 44% (36) | 95% (77) | 96% (78) | 95% (77) | - |
| shortest first | 84% (68) | 96% (78) | 96% (78) | 96% (78) | - |
| fixed score only | 83% (67) | 94% (76) | 96% (78) | 96% (78) | 75% (61; 6.3%) |

## cJSON, single: 55 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 82% (45) | 89% (49) | 89% (49) | 89% (49) | 91% (50; 4.8%) |
| random | 53% (29.4) | 70% (38.7) | 70% (38.6) | 75% (41.5) | - |
| failure rate | 75% (41) | 78% (43) | 71% (39) | 84% (46) | - |
| shortest first | 67% (37) | 82% (45) | 89% (49) | 89% (49) | - |
| fixed score only | 82% (45) | 89% (49) | 89% (49) | 89% (49) | 89% (49; 5.3%) |

## Real and generated failures, rolling

rtdrive: 196 generated, 0 real. cJSON single split: 55 generated, 0 real.

### cJSON real: 8 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 50% (4) | 62% (5) | 75% (6) | 75% (6) | 38% (3) |
| random | 34% (2.7) | 46% (3.7) | 55% (4.4) | 50% (4) | - |
| failure rate | 50% (4) | 50% (4) | 75% (6) | 88% (7) | - |
| shortest first | 50% (4) | 50% (4) | 88% (7) | 88% (7) | - |
| fixed score only | 50% (4) | 50% (4) | 88% (7) | 88% (7) | 25% (2) |

### cJSON generated: 141 failing commits

| method | 1 % | 5 % | 10 % | 20 % | average mode, 5 % |
|---|---|---|---|---|---|
| model | 85% (120) | 91% (128) | 91% (128) | 91% (128) | 94% (132) |
| random | 57% (80.5) | 74% (104.9) | 73% (102.4) | 78% (110) | - |
| failure rate | 77% (108) | 83% (117) | 63% (89) | 86% (121) | - |
| shortest first | 71% (100) | 85% (120) | 91% (128) | 91% (128) | - |
| fixed score only | 85% (120) | 91% (128) | 91% (128) | 91% (129) | 89% (126) |

Real = a commit of the history file without the `generated` mark.

Average mode here starts with an empty window per split. [average_mode.md](average_mode.md) was run with the rolling window pre-filled from the single split's (later) commits, so its rolling rows differ: model 190 commits / 596 failures there against 190 / 603 here (rtdrive), 137 / 432 against 135 / 428 (cJSON).
