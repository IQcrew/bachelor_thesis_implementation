# What the LLM part contributes: ablation (5 December 2026)

Setup as in [comparison.md](comparison.md): same histories, held-out commits, blocks, budgets and stored tags; no model server was asked. "full" gives the stored numbers again (68 of 68 checked cells equal in failures and failing commits caught).

| variant | model inputs | fixed score | "no functional change" gate |
|---|---:|---|---|
| full | 27 | static and relevance | static analysis and LLM flag |
| no LLM | 23: without `relevance`, `tag_change_count`, `tag_test_count`, `aspect_risk` | static only | static analysis only |
| no relevance | 26: without `relevance` | static only | static analysis and LLM flag |

- "X % time", "10 % tests": the first part of each change's order (model: without simulated changes; risk / duration for time, risk for count), no thresholds.
- "budget X %": the campaign builder with that time budget per change (template settings, overhead 0.5 s). 1 % was not in the earlier tables.

## Failures caught, by the order of the tests

| data (total) | method | 1 % time | 5 % time | 10 % time | 20 % time | 10 % tests |
|---|---|---|---|---|---|---|
| rtdrive rolling (700) | full | 526 | 604 | 617 | 628 | 486 |
| rtdrive rolling (700) | no LLM | 519 | 605 | 617 | 628 | 479 |
| rtdrive rolling (700) | no relevance | 521 | 605 | 617 | 628 | 476 |
| rtdrive rolling (700) | fixed, with tags | 420 | 590 | 617 | 625 | 280 |
| rtdrive rolling (700) | fixed, static only | 422 | 596 | 617 | 625 | 275 |
| cJSON rolling (539) | full | 333 | 376 | 401 | 428 | 363 |
| cJSON rolling (539) | no LLM | 333 | 376 | 399 | 429 | 355 |
| cJSON rolling (539) | no relevance | 333 | 375 | 399 | 425 | 365 |
| cJSON rolling (539) | fixed, with tags | 334 | 369 | 396 | 430 | 324 |
| cJSON rolling (539) | fixed, static only | 335 | 371 | 396 | 423 | 298 |
| rtdrive single (344) | full | 237 | 280 | 290 | 299 | 222 |
| rtdrive single (344) | no LLM | 237 | 282 | 290 | 299 | 219 |
| rtdrive single (344) | no relevance | 236 | 283 | 290 | 299 | 224 |
| rtdrive single (344) | fixed, with tags | 186 | 271 | 290 | 297 | 105 |
| rtdrive single (344) | fixed, static only | 188 | 275 | 290 | 297 | 102 |
| cJSON single (259) | full | 172 | 188 | 200 | 212 | 150 |
| cJSON single (259) | no LLM | 172 | 189 | 198 | 212 | 140 |
| cJSON single (259) | no relevance | 172 | 190 | 200 | 210 | 148 |
| cJSON single (259) | fixed, with tags | 171 | 186 | 194 | 207 | 114 |
| cJSON single (259) | fixed, static only | 172 | 186 | 196 | 207 | 115 |

## Failures caught, time budget per change

| data (total) | method | budget 1 % | budget 5 % | budget 10 % | budget 20 % |
|---|---|---|---|---|---|
| rtdrive rolling (700) | full | 483 | 611 | 627 | 636 |
| rtdrive rolling (700) | no LLM | 493 | 609 | 627 | 636 |
| rtdrive rolling (700) | no relevance | 488 | 610 | 627 | 636 |
| rtdrive rolling (700) | fixed, with tags | 328 | 446 | 469 | 478 |
| rtdrive rolling (700) | fixed, static only | 359 | 465 | 488 | 494 |
| rtdrive rolling (700) | failure rate | 234 | 577 | 617 | 618 |
| rtdrive rolling (700) | most recent failure | 352 | 573 | 617 | 623 |
| rtdrive rolling (700) | shortest first | 438 | 583 | 617 | 617 |
| rtdrive rolling (700) | random | 168 | 473 | 617 | 603 |
| cJSON rolling (539) | full | 331 | 357 | 377 | 419 |
| cJSON rolling (539) | no LLM | 324 | 351 | 380 | 422 |
| cJSON rolling (539) | no relevance | 331 | 350 | 385 | 424 |
| cJSON rolling (539) | fixed, with tags | 330 | 359 | 367 | 407 |
| cJSON rolling (539) | fixed, static only | 344 | 368 | 393 | 419 |
| cJSON rolling (539) | failure rate | 265 | 326 | 236 | 392 |
| cJSON rolling (539) | most recent failure | 246 | 278 | 348 | 410 |
| cJSON rolling (539) | shortest first | 238 | 335 | 389 | 417 |
| cJSON rolling (539) | random | 169 | 263 | 270 | 318 |
| rtdrive single (344) | full | 228 | 287 | 300 | 307 |
| rtdrive single (344) | no LLM | 233 | 288 | 300 | 307 |
| rtdrive single (344) | no relevance | 241 | 287 | 300 | 307 |
| rtdrive single (344) | fixed, with tags | 113 | 185 | 196 | 203 |
| rtdrive single (344) | fixed, static only | 130 | 197 | 208 | 213 |
| rtdrive single (344) | failure rate | 90 | 282 | 290 | 298 |
| rtdrive single (344) | most recent failure | 174 | 278 | 290 | 298 |
| rtdrive single (344) | shortest first | 193 | 268 | 290 | 292 |
| rtdrive single (344) | random | 76 | 217 | 290 | 295 |
| cJSON single (259) | full | 172 | 189 | 168 | 211 |
| cJSON single (259) | no LLM | 172 | 185 | 181 | 210 |
| cJSON single (259) | no relevance | 172 | 185 | 188 | 213 |
| cJSON single (259) | fixed, with tags | 170 | 186 | 176 | 207 |
| cJSON single (259) | fixed, static only | 174 | 187 | 197 | 208 |
| cJSON single (259) | failure rate | 139 | 159 | 129 | 212 |
| cJSON single (259) | most recent failure | 122 | 127 | 186 | 210 |
| cJSON single (259) | shortest first | 122 | 172 | 190 | 206 |
| cJSON single (259) | random | 84 | 127 | 136 | 153 |

## Failing commits caught (at least one of its failures)

| data (total) | method | 1 % time | 5 % time | 10 % time | 20 % time | 10 % tests | budget 5 % | budget 20 % |
|---|---|---|---|---|---|---|---|---|
| rtdrive rolling (196) | full | 190 | 191 | 191 | 191 | 181 | 191 | 191 |
| rtdrive rolling (196) | no LLM | 189 | 191 | 191 | 191 | 180 | 191 | 191 |
| rtdrive rolling (196) | no relevance | 189 | 191 | 191 | 191 | 178 | 191 | 191 |
| rtdrive rolling (196) | fixed, with tags | 166 | 189 | 191 | 191 | 136 | 154 | 154 |
| rtdrive rolling (196) | fixed, static only | 166 | 189 | 191 | 191 | 135 | 156 | 156 |
| cJSON rolling (149) | full | 124 | 133 | 134 | 134 | 141 | 130 | 131 |
| cJSON rolling (149) | no LLM | 124 | 133 | 135 | 135 | 139 | 129 | 132 |
| cJSON rolling (149) | no relevance | 124 | 133 | 135 | 135 | 139 | 128 | 133 |
| cJSON rolling (149) | fixed, with tags | 124 | 132 | 135 | 136 | 143 | 130 | 133 |
| cJSON rolling (149) | fixed, static only | 124 | 132 | 135 | 136 | 143 | 131 | 133 |
| rtdrive single (81) | full | 76 | 78 | 78 | 78 | 75 | 77 | 78 |
| rtdrive single (81) | no LLM | 76 | 78 | 78 | 78 | 73 | 78 | 78 |
| rtdrive single (81) | no relevance | 77 | 78 | 78 | 78 | 72 | 78 | 78 |
| rtdrive single (81) | fixed, with tags | 67 | 76 | 78 | 78 | 51 | 61 | 61 |
| rtdrive single (81) | fixed, static only | 68 | 76 | 78 | 78 | 50 | 62 | 62 |
| cJSON single (55) | full | 45 | 49 | 49 | 49 | 55 | 49 | 49 |
| cJSON single (55) | no LLM | 45 | 49 | 49 | 49 | 55 | 47 | 49 |
| cJSON single (55) | no relevance | 45 | 49 | 49 | 49 | 55 | 47 | 49 |
| cJSON single (55) | fixed, with tags | 45 | 49 | 49 | 49 | 55 | 49 | 49 |
| cJSON single (55) | fixed, static only | 45 | 49 | 49 | 49 | 55 | 49 | 49 |

## Training noise: 5 seeds, mean (min-max)

XGBoost as configured has no random part, so a seed alone changes nothing. These models use `subsample` and `colsample_bytree` 0.8; they are not the evaluated default.

| data | model | 1 % time | 5 % time | 10 % time | 20 % time | 10 % tests |
|---|---|---|---|---|---|---|
| rtdrive rolling | full | 523 (521-524) | 602 (600-603) | 617 (617-617) | 628 (628-628) | 480 (477-488) |
| rtdrive rolling | no LLM | 522 (522-522) | 604 (603-605) | 617 (617-617) | 628 (628-628) | 466 (455-472) |
| rtdrive rolling | no relevance | 523 (520-524) | 604 (603-605) | 617 (617-617) | 628 (628-628) | 472 (467-478) |
| cJSON rolling | full | 333 (332-335) | 376 (375-376) | 401 (398-405) | 429 (429-430) | 370 (367-375) |
| cJSON rolling | no LLM | 334 (333-335) | 375 (374-377) | 401 (399-403) | 430 (428-432) | 358 (350-362) |
| cJSON rolling | no relevance | 335 (334-335) | 375 (373-376) | 403 (401-404) | 431 (429-434) | 368 (361-373) |
| rtdrive single | full | 238 (237-240) | 280 (279-282) | 290 (290-290) | 299 (299-299) | 220 (213-226) |
| rtdrive single | no LLM | 238 (235-239) | 282 (281-282) | 290 (290-290) | 299 (299-299) | 217 (209-227) |
| rtdrive single | no relevance | 237 (236-238) | 282 (280-283) | 290 (290-290) | 299 (299-299) | 215 (208-224) |
| cJSON single | full | 172 (172-172) | 189 (188-190) | 199 (198-200) | 212 (211-214) | 148 (146-151) |
| cJSON single | no LLM | 172 (172-172) | 189 (188-190) | 198 (197-199) | 211 (209-213) | 136 (133-139) |
| cJSON single | no relevance | 172 (172-172) | 189 (188-190) | 199 (198-200) | 212 (210-214) | 146 (143-148) |

| data | model | budget 1 % | budget 5 % | budget 10 % | budget 20 % |
|---|---|---|---|---|---|
| rtdrive rolling | full | 490 (485-498) | 607 (604-610) | 627 (627-629) | 636 (636-638) |
| rtdrive rolling | no LLM | 484 (478-491) | 607 (605-610) | 627 (627-629) | 636 (636-638) |
| rtdrive rolling | no relevance | 481 (475-487) | 607 (606-609) | 627 (627-627) | 636 (636-636) |
| cJSON rolling | full | 331 (330-332) | 353 (351-355) | 383 (366-398) | 418 (409-423) |
| cJSON rolling | no LLM | 323 (315-327) | 353 (352-356) | 392 (384-397) | 423 (419-427) |
| cJSON rolling | no relevance | 331 (330-333) | 357 (351-364) | 382 (373-397) | 419 (412-427) |
| rtdrive single | full | 233 (225-245) | 285 (283-288) | 300 (300-302) | 307 (307-309) |
| rtdrive single | no LLM | 231 (226-235) | 288 (285-289) | 300 (300-302) | 307 (307-309) |
| rtdrive single | no relevance | 227 (222-238) | 286 (282-289) | 300 (300-300) | 307 (307-307) |
| cJSON single | full | 172 (171-172) | 189 (187-190) | 179 (155-197) | 197 (187-203) |
| cJSON single | no LLM | 170 (164-172) | 187 (185-189) | 194 (181-200) | 212 (210-214) |
| cJSON single | no relevance | 172 (172-172) | 188 (187-189) | 185 (176-201) | 208 (197-214) |

## Differences against noise (failures caught)

Cell: difference of the default model [95 % bootstrap interval over failing commits]; mean (range) of the five paired seed differences. **Bold** = above noise: the interval excludes 0 and, for the model, all five seeds agree in sign. Neighbouring commits are not independent, so the intervals are rather too narrow.

| data | full minus variant | 1 % time | 5 % time | 10 % time | 20 % time | 10 % tests |
|---|---|---|---|---|---|---|
| rtdrive rolling | model − no LLM | +7 [+1, +15]; seeds +1 (-1..+2) | -1 [-5, +3]; seeds -2 (-3..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +7 [-14, +29]; seeds +14 (+7..+23) |
| rtdrive rolling | model − no relevance | +5 [+1, +10]; seeds -0 (-2..+1) | -1 [-4, +2]; seeds -2 (-4..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +10 [-7, +25]; seeds +8 (-1..+21) |
| rtdrive rolling | fixed − static only | -2 [-7, +3] | -6 [-14, +0] | +0 [+0, +0] | +0 [+0, +0] | +5 [-9, +19] |
| cJSON rolling | model − no LLM | +0 [+0, +0]; seeds -1 (-2..+1) | +0 [-4, +4]; seeds +0 (-1..+1) | +2 [-2, +6]; seeds +0 (-5..+3) | -1 [-5, +3]; seeds -0 (-3..+1) | +8 [-2, +19]; seeds +12 (+5..+21) |
| cJSON rolling | model − no relevance | +0 [+0, +0]; seeds -1 (-2..+0) | +1 [-2, +5]; seeds +1 (+0..+2) | +2 [-2, +6]; seeds -1 (-6..+4) | +3 [-2, +8]; seeds -2 (-5..+0) | -2 [-12, +8]; seeds +2 (-2..+6) |
| cJSON rolling | fixed − static only | -1 [-3, +0] | -2 [-6, +2] | +0 [-4, +5] | **+7 [+2, +13]** | **+26 [+5, +51]** |
| rtdrive single | model − no LLM | +0 [+0, +0]; seeds +1 (-2..+5) | -2 [-6, +2]; seeds -1 (-2..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +3 [-7, +12]; seeds +4 (-1..+9) |
| rtdrive single | model − no relevance | +1 [-2, +4]; seeds +1 (-1..+3) | -3 [-7, +0]; seeds -1 (-2..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | -2 [-16, +10]; seeds +6 (+2..+15) |
| rtdrive single | fixed − static only | -2 [-5, +0] | -4 [-10, +0] | +0 [+0, +0] | +0 [+0, +0] | +3 [-4, +11] |
| cJSON single | model − no LLM | +0 [+0, +0]; seeds +0 (+0..+0) | -1 [-3, +0]; seeds -1 (-1..+0) | +2 [+0, +5]; seeds +0 (-1..+2) | +0 [+0, +0]; seeds +1 (-1..+4) | +10 [+0, +25]; seeds +12 (+7..+15) |
| cJSON single | model − no relevance | +0 [+0, +0]; seeds +0 (+0..+0) | -2 [-5, +0]; seeds -0 (-2..+1) | +0 [-3, +3]; seeds -0 (-1..+2) | +2 [-2, +6]; seeds +0 (-2..+2) | +2 [-7, +14]; seeds +3 (-2..+8) |
| cJSON single | fixed − static only | -1 [-3, +0] | +0 [-3, +3] | -2 [-5, +0] | +0 [+0, +0] | -1 [-11, +7] |

| data | full minus variant | budget 1 % | budget 5 % | budget 10 % | budget 20 % |
|---|---|---|---|---|---|
| rtdrive rolling | model − no LLM | -10 [-23, +2]; seeds +5 (-5..+17) | +2 [-5, +9]; seeds -1 (-4..+4) | +0 [+0, +0]; seeds +0 (-2..+2) | +0 [+0, +0]; seeds +0 (-2..+2) |
| rtdrive rolling | model − no relevance | -5 [-32, +15]; seeds +9 (-2..+23) | +1 [+0, +3]; seeds -1 (-5..+2) | +0 [+0, +0]; seeds +0 (+0..+2) | +0 [+0, +0]; seeds +0 (+0..+2) |
| rtdrive rolling | fixed − static only | **-31 [-60, -3]** | **-19 [-36, -4]** | **-19 [-36, -4]** | **-16 [-31, -2]** |
| cJSON rolling | model − no LLM | +7 [+0, +20]; seeds +9 (+5..+15) | +6 [+2, +11]; seeds -0 (-3..+3) | -3 [-8, +1]; seeds -9 (-30..+12) | -3 [-9, +2]; seeds -4 (-18..+2) |
| cJSON rolling | model − no relevance | +0 [+0, +0]; seeds +0 (-2..+2) | +7 [+2, +12]; seeds -3 (-11..+1) | -8 [-54, +29]; seeds +2 (-13..+23) | -5 [-15, +3]; seeds -1 (-18..+6) |
| cJSON rolling | fixed − static only | **-14 [-26, -4]** | **-9 [-18, -2]** | **-26 [-58, -3]** | -12 [-38, +6] |
| rtdrive single | model − no LLM | -5 [-15, +3]; seeds +2 (-8..+19) | -1 [-9, +8]; seeds -3 (-6..+0) | +0 [+0, +0]; seeds +0 (-2..+2) | +0 [+0, +0]; seeds +0 (-2..+2) |
| rtdrive single | model − no relevance | -13 [-38, +3]; seeds +6 (-2..+23) | +0 [-3, +3]; seeds -1 (-4..+3) | +0 [+0, +0]; seeds +0 (+0..+2) | +0 [+0, +0]; seeds +0 (+0..+2) |
| rtdrive single | fixed − static only | -17 [-39, +6] | **-12 [-23, -3]** | **-12 [-23, -3]** | **-10 [-20, -2]** |
| cJSON single | model − no LLM | +0 [+0, +0]; seeds +1 (-1..+8) | +4 [-1, +12]; seeds +2 (+1..+5) | -13 [-39, +1]; seeds -15 (-42..+10) | +1 [+0, +3]; seeds -15 (-27..-10) |
| cJSON single | model − no relevance | +0 [+0, +0]; seeds -0 (-1..+0) | +4 [-1, +12]; seeds +1 (-2..+3) | -20 [-72, +19]; seeds -6 (-28..+15) | -2 [-9, +3]; seeds -11 (-27..+4) |
| cJSON single | fixed − static only | -4 [-11, +0] | -1 [-4, +2] | **-21 [-48, -1]** | -1 [-7, +4] |

Model, full against no LLM: no cell of the two tables above is above noise (0 of 36); the same for full against no relevance.

## Cold start: little history

History cut by training on the first 10 % or 20 % of the commits and measuring the 20 % of commits that follow. Model cells: default (range of 5 seeds).

- rtdrive cold 10%: trained on the first 80 commits (125 failures in 39 commits), measured on the next 160 (205 failures in 78 commits).
- cJSON cold 10%: trained on the first 85 commits (166 failures in 29 commits), measured on the next 170 (310 failures in 56 commits).
- rtdrive cold 20%: trained on the first 160 commits (218 failures in 79 commits), measured on the next 160 (189 failures in 71 commits).
- cJSON cold 20%: trained on the first 170 commits (392 failures in 57 commits), measured on the next 170 (250 failures in 57 commits).

| data | method | 5 % time | 10 % time | 20 % time | 10 % tests | budget 5 % | budget 20 % |
|---|---|---|---|---|---|---|---|
| rtdrive cold 10% | full | 181 (181-181) | 182 (182-182) | 186 (186-186) | 140 (137-139) | 179 (177-180) | 184 (181-183) |
| rtdrive cold 10% | no LLM | 181 (180-181) | 182 (182-182) | 186 (186-186) | 140 (131-140) | 173 (172-179) | 176 (175-182) |
| rtdrive cold 10% | fixed, with tags | 181 | 182 | 186 | 114 | 165 | 169 |
| rtdrive cold 10% | fixed, static only | 181 | 182 | 186 | 111 | 169 | 171 |
| rtdrive cold 10% | **full − no LLM** | +0 [+0, +0]; seeds +0 (+0..+1) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [-9, +9]; seeds +3 (-2..+8) | +6 [+1, +12]; seeds +4 (-1..+8) | +8 [+2, +15]; seeds +4 (+0..+8) |
| cJSON cold 10% | full | 177 (174-177) | 196 (195-197) | 227 (224-229) | 129 (135-137) | 173 (165-179) | 224 (208-225) |
| cJSON cold 10% | no LLM | 178 (176-177) | 197 (196-198) | 229 (224-228) | 132 (126-131) | 173 (170-179) | 221 (221-226) |
| cJSON cold 10% | fixed, with tags | 174 | 190 | 220 | 116 | 173 | 210 |
| cJSON cold 10% | fixed, static only | 171 | 187 | 216 | 122 | 173 | 215 |
| cJSON cold 10% | **full − no LLM** | -1 [-5, +2]; seeds -1 (-3..+0) | -1 [-5, +3]; seeds -1 (-3..+1) | -2 [-6, +2]; seeds +0 (-3..+4) | -3 [-14, +6]; seeds +6 (+4..+10) | +0 [-20, +24]; seeds -1 (-10..+6) | +3 [-15, +31]; seeds -2 (-18..+4) |
| rtdrive cold 20% | full | 168 (167-168) | 170 (170-170) | 175 (175-175) | 128 (124-129) | 165 (163-167) | 168 (165-171) |
| rtdrive cold 20% | no LLM | 168 (167-168) | 170 (170-170) | 175 (175-175) | 126 (124-129) | 165 (159-164) | 168 (161-167) |
| rtdrive cold 20% | fixed, with tags | 168 | 170 | 175 | 97 | 147 | 152 |
| rtdrive cold 20% | fixed, static only | 168 | 170 | 175 | 94 | 146 | 150 |
| rtdrive cold 20% | **full − no LLM** | +0 [+0, +0]; seeds +0 (-1..+1) | +0 [+0, +0]; seeds +0 (+0..+0) | +0 [+0, +0]; seeds +0 (+0..+0) | +2 [-8, +14]; seeds +1 (-2..+4) | +0 [-3, +3]; seeds +4 (+0..+7) | +0 [-3, +3]; seeds +5 (+0..+9) |
| cJSON cold 20% | full | 151 (151-153) | 177 (170-176) | 192 (190-193) | 123 (121-129) | 149 (133-146) | 176 (172-179) |
| cJSON cold 20% | no LLM | 153 (151-154) | 173 (170-174) | 190 (191-192) | 111 (110-119) | 146 (135-147) | 176 (174-178) |
| cJSON cold 20% | fixed, with tags | 151 | 168 | 190 | 103 | 142 | 173 |
| cJSON cold 20% | fixed, static only | 150 | 169 | 185 | 109 | 152 | 180 |
| cJSON cold 20% | **full − no LLM** | -2 [-5, +0]; seeds -1 (-2..+1) | +4 [+1, +8]; seeds +1 (-1..+4) | +2 [-2, +6]; seeds +0 (-2..+2) | **+12 [+3, +23]; seeds +10 (+6..+14)** | +3 [-2, +9]; seeds -2 (-14..+8) | +0 [-14, +16]; seeds -1 (-5..+3) |

## For the thesis

With a recorded failure history, the LLM tags did not measurably improve test selection on these two examples. Across the rolling and single splits of rtdrive and cJSON, no difference in failures caught between the full model and the model without any tag input was above training noise; in the first 1 to 20 % of suite time the two differ by at most 7 failures (of 700), and in failing commits caught by at most 2; under time budgets of 1 to 20 % the differences go both ways (-13 to +7 failures). The one recurring effect is in the order by test count: in the first 10 % of tests the full model caught 3 to 10 more failures (486 against 479, 363 against 355, 222 against 219, 150 against 140), with the same direction on average over the seeds, but never clearly enough over commits; on cJSON removing only the relevance score keeps this gain, so it comes from the other tag-derived inputs. With little history the picture is the same, apart from single cells (cJSON, 20 % cold start, by test count: 123 against 111). In the fixed score, which replaces the model before there are enough failures, the relevance part helped in a few cases (cJSON rolling, 10 % of tests: 324 against 298) but lowered the failures caught under several time budgets (rtdrive rolling, 20 %: 478 against 494). The LLM's "no functional change" flag kept 14 held-out cJSON commits (rolling) running that static analysis alone would have skipped; they hold 2 failures. The cost is a local model server, one LLM call per change (about 2 s on the GPU, see [pipeline_timing.md](../pipeline_timing.md)), one per new test and a tag set written once per project. On this evidence the LLM part should be presented as optional, not as a source of the tool's results.

## Limits

- Almost all failures are generated, in two small projects whose tests take microseconds to milliseconds. The result says nothing certain about real failures or other projects.
- The stored tags are those of 4 December (tagger before the later changes); better tags could give another result. Their quality: [llm_tag_audit.md](llm_tag_audit.md).
- Budget results at 1 and 10 % are unstable on cJSON single (seeds 155 to 197 of 259), so single cells there should not be read alone.
- The cold-start cells are many and one or two can pass the noise test by chance.

## Reproduce

`tools/ablation_llm.py <eval folder> <project>`, then `tools/ablation_report.py <eval folder>`. The eval folder holds the prepared samples and stored answers of the 5 December run (not in the repository) and workspaces with `default_model = ""`.
