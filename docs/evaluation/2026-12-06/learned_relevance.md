# Learned tag relevance instead of the overlap formula (6 December 2026)

Offline, nothing in tsel changed, the LLM server was not asked. Same samples, stored tags, splits, model setting and metrics as [the 5 December ablation](../2026-12-05/llm_ablation.md); only the `relevance` column is replaced (the fixed score is recomputed from it; "full" reproduces the stored ablation, 144 of 144 cells). Every learned value uses only commits strictly before the evaluated one. Models: default and 5 seeds (subsample 0.8) for noise. Splits: rolling, single, cold 10 % / 20 %. Code: `tools/learned_relevance.py`, `tools/learned_relevance_report.py`.

Variants: co-occurrence = smoothed failure rate of each (change tag, test tag) pair, combined over the pairs by max, sum of excess over the global rate, mean of top 3 (prior strength 20 runs). IDF = overlap weighted by tag rarity over earlier changes or over earlier failing events (cosine, weighted Jaccard). Embeddings (no labels, no second model): PPMI of how often tags sit on the same change or test, SVD to 16 dimensions; "cosine" = cosine of the pooled change and test vectors; "attention" = one self-attention layer over the tags of the change and of the test, then every test tag attends over the change tags (softmax of 5 x cosine); "failure links" also count change tag - tag of a failed test. Not tuned. Not run: a supervised two-tower. Average mode: no overhead, target 5 % / 1 % of suite time; "share" = mean share per change actually used (compare caught only at similar share).

Reading:
- Nothing is above noise: 0 to 3 of 48 cells per variant, and the control without any relevance column is as good as the formula (mean +3 failures at 5 %). The column adds nothing measurable on these data, so a better one cannot either; the model gets its signal from the history inputs.
- Alone, learned co-occurrence separates failing pairs better than the formula (AUC rtdrive 0.72 vs 0.60, cJSON 0.74 vs 0.68; 0.67-0.72 on pairs sharing no tag, where the formula is 0.5), but the test's own earlier failure rate does better still (0.78 / 0.80), and the model already has it. Training-free embeddings: cJSON 0.72 vs 0.68, rtdrive 0.57-0.62, about the formula; attention is no better than plain cosine; IDF weighting changes nothing.
- Limits: failures are nearly all generated (rtdrive 0 real, cJSON 8), 150-300 failing commits, nothing tuned; co-occurrence variants spend more time in average mode (5.5-6.1 % vs 5.2 %), so they are not better there either. Run: 24 processes in parallel, about 70 min each (about 2.5 h wall clock including a re-run of the control).

### Average mode, target 5 % of suite time (caught, mean share): failures caught

| variant | rtdrive rolling | rtdrive single | rtdrive cold 10 % | rtdrive cold 20 % | cJSON rolling | cJSON single | cJSON cold 10 % | cJSON cold 20 % |
|---|---|---|---|---|---|---|---|---|
| current formula | 603 (5.2%) | 270 (5.2%) | 181 (5.9%) | 166 (6.2%) | 428 (4.8%) | 210 (4.8%) | 216 (4.8%) | 186 (5.5%) |
| no relevance column | 607 (5.2%) | 273 (5.5%) | 182 (6.1%) | 167 (6.0%) | 427 (4.8%) | 208 (4.7%) | 222 (4.6%) | 198 (5.3%) |
| co-occurrence, max | 607 (5.5%) | 257 (6.0%) | 177 (5.6%) | 170 (7.3%) | 422 (4.7%) | 207 (5.2%) | 208 (4.5%) | 186 (4.7%) |
| co-occurrence, sum | 608 (5.5%) | 256 (5.6%) | 175 (6.4%) | 167 (7.9%) | 423 (4.9%) | 210 (5.3%) | 216 (4.7%) | 197 (5.8%) |
| co-occurrence, top-3 mean | 608 (5.6%) | 254 (6.1%) | 180 (5.9%) | 168 (5.3%) | 422 (4.8%) | 207 (4.9%) | 205 (4.6%) | 189 (4.6%) |
| IDF cosine (changes) | 608 (5.1%) | 278 (5.3%) | 182 (6.7%) | 167 (5.8%) | 426 (4.6%) | 210 (4.8%) | 215 (5.3%) | 195 (5.6%) |
| IDF cosine (failing events) | 611 (5.6%) | 271 (5.2%) | 177 (5.8%) | 169 (6.0%) | 432 (4.9%) | 214 (5.1%) | 218 (4.7%) | 186 (5.4%) |
| IDF weighted Jaccard | 605 (5.1%) | 274 (5.2%) | 181 (6.4%) | 165 (6.1%) | 435 (4.9%) | 213 (4.7%) | 216 (4.9%) | 197 (5.6%) |
| IDF cosine + co-occurrence | 612 (5.6%) | 278 (5.6%) | 178 (7.1%) | 167 (6.6%) | 414 (5.0%) | 208 (5.4%) | 216 (5.1%) | 181 (5.0%) |
| embedding, cosine of pooled vectors | 611 (5.4%) | 273 (5.1%) | 182 (5.6%) | 166 (6.3%) | 434 (4.7%) | 208 (4.3%) | 207 (5.4%) | 178 (4.8%) |
| embedding, attention | 608 (5.6%) | 273 (5.0%) | 181 (5.9%) | 167 (6.9%) | 432 (4.7%) | 212 (5.1%) | 219 (5.2%) | 181 (4.8%) |
| embedding + failure links, cosine | 612 (5.4%) | 278 (5.5%) | 181 (5.7%) | 165 (6.7%) | 431 (4.6%) | 214 (5.0%) | 222 (5.2%) | 186 (6.0%) |
| embedding + failure links, attention | 607 (5.3%) | 274 (5.2%) | 179 (6.3%) | 168 (6.3%) | 418 (4.4%) | 205 (5.2%) | 215 (5.1%) | 190 (6.3%) |
| total | 700 | 344 | 205 | 189 | 539 | 259 | 310 | 250 |

### Average mode, target 5 % of suite time (caught, mean share): failing commits caught

| variant | rtdrive rolling | rtdrive single | rtdrive cold 10 % | rtdrive cold 20 % | cJSON rolling | cJSON single | cJSON cold 10 % | cJSON cold 20 % |
|---|---|---|---|---|---|---|---|---|
| current formula | 190 (5.2%) | 74 (5.2%) | 77 (5.9%) | 70 (6.2%) | 135 (4.8%) | 50 (4.8%) | 51 (4.8%) | 53 (5.5%) |
| no relevance column | 190 (5.2%) | 74 (5.5%) | 77 (6.1%) | 70 (6.0%) | 136 (4.8%) | 51 (4.7%) | 52 (4.6%) | 54 (5.3%) |
| co-occurrence, max | 190 (5.5%) | 68 (6.0%) | 75 (5.6%) | 71 (7.3%) | 136 (4.7%) | 51 (5.2%) | 55 (4.5%) | 54 (4.7%) |
| co-occurrence, sum | 191 (5.5%) | 69 (5.6%) | 75 (6.4%) | 70 (7.9%) | 136 (4.9%) | 50 (5.3%) | 53 (4.7%) | 53 (5.8%) |
| co-occurrence, top-3 mean | 191 (5.6%) | 69 (6.1%) | 77 (5.9%) | 70 (5.3%) | 135 (4.8%) | 49 (4.9%) | 55 (4.6%) | 54 (4.6%) |
| IDF cosine (changes) | 190 (5.1%) | 74 (5.3%) | 77 (6.7%) | 70 (5.8%) | 134 (4.6%) | 50 (4.8%) | 53 (5.3%) | 54 (5.6%) |
| IDF cosine (failing events) | 190 (5.6%) | 74 (5.2%) | 77 (5.8%) | 70 (6.0%) | 137 (4.9%) | 51 (5.1%) | 53 (4.7%) | 52 (5.4%) |
| IDF weighted Jaccard | 190 (5.1%) | 74 (5.2%) | 77 (6.4%) | 70 (6.1%) | 136 (4.9%) | 51 (4.7%) | 54 (4.9%) | 54 (5.6%) |
| IDF cosine + co-occurrence | 190 (5.6%) | 74 (5.6%) | 77 (7.1%) | 70 (6.6%) | 134 (5.0%) | 50 (5.4%) | 53 (5.1%) | 52 (5.0%) |
| embedding, cosine of pooled vectors | 190 (5.4%) | 74 (5.1%) | 77 (5.6%) | 70 (6.3%) | 132 (4.7%) | 50 (4.3%) | 52 (5.4%) | 50 (4.8%) |
| embedding, attention | 190 (5.6%) | 74 (5.0%) | 76 (5.9%) | 71 (6.9%) | 135 (4.7%) | 51 (5.1%) | 53 (5.2%) | 52 (4.8%) |
| embedding + failure links, cosine | 190 (5.4%) | 74 (5.5%) | 77 (5.7%) | 70 (6.7%) | 134 (4.6%) | 51 (5.0%) | 53 (5.2%) | 52 (6.0%) |
| embedding + failure links, attention | 190 (5.3%) | 74 (5.2%) | 77 (6.3%) | 70 (6.3%) | 132 (4.4%) | 51 (5.2%) | 54 (5.1%) | 53 (6.3%) |
| total | 196 | 81 | 78 | 71 | 149 | 55 | 56 | 57 |

### Average mode, target 1 % of suite time (caught, mean share): failures caught

| variant | rtdrive rolling | rtdrive single | rtdrive cold 10 % | rtdrive cold 20 % | cJSON rolling | cJSON single | cJSON cold 10 % | cJSON cold 20 % |
|---|---|---|---|---|---|---|---|---|
| current formula | 465 (1.8%) | 150 (2.9%) | 159 (1.4%) | 150 (1.0%) | 349 (1.0%) | 179 (1.0%) | 166 (1.0%) | 159 (1.6%) |
| no relevance column | 456 (1.8%) | 150 (2.9%) | 158 (1.4%) | 149 (1.0%) | 357 (1.0%) | 178 (0.8%) | 161 (1.0%) | 156 (1.4%) |
| co-occurrence, max | 463 (2.4%) | 149 (4.3%) | 160 (1.2%) | 155 (1.5%) | 348 (1.0%) | 167 (1.0%) | 170 (1.5%) | 133 (0.9%) |
| co-occurrence, sum | 455 (2.2%) | 145 (3.9%) | 156 (1.3%) | 155 (1.5%) | 348 (0.9%) | 178 (1.1%) | 164 (1.0%) | 162 (1.8%) |
| co-occurrence, top-3 mean | 460 (2.4%) | 149 (4.4%) | 160 (1.4%) | 141 (1.4%) | 348 (0.9%) | 177 (0.8%) | 168 (1.5%) | 138 (1.0%) |
| IDF cosine (changes) | 459 (1.8%) | 150 (2.9%) | 158 (1.4%) | 148 (1.0%) | 351 (1.1%) | 174 (0.9%) | 179 (1.6%) | 156 (1.5%) |
| IDF cosine (failing events) | 461 (1.8%) | 150 (2.9%) | 157 (1.3%) | 152 (1.0%) | 350 (1.0%) | 180 (0.9%) | 175 (1.3%) | 158 (1.5%) |
| IDF weighted Jaccard | 459 (1.8%) | 150 (2.9%) | 160 (1.4%) | 151 (1.0%) | 352 (1.0%) | 177 (1.0%) | 155 (1.6%) | 159 (1.5%) |
| IDF cosine + co-occurrence | 456 (1.8%) | 151 (2.9%) | 158 (1.3%) | 153 (1.1%) | 349 (0.9%) | 179 (1.1%) | 129 (1.1%) | 151 (1.3%) |
| embedding, cosine of pooled vectors | 457 (1.8%) | 152 (2.9%) | 158 (1.4%) | 154 (1.5%) | 351 (1.1%) | 177 (0.8%) | 166 (1.8%) | 158 (1.3%) |
| embedding, attention | 460 (1.8%) | 151 (2.9%) | 158 (1.3%) | 153 (1.1%) | 350 (1.0%) | 175 (0.8%) | 170 (1.6%) | 157 (1.3%) |
| embedding + failure links, cosine | 463 (1.8%) | 153 (2.9%) | 160 (1.4%) | 151 (1.1%) | 353 (1.0%) | 180 (0.9%) | 163 (1.1%) | 156 (2.0%) |
| embedding + failure links, attention | 462 (1.8%) | 151 (2.9%) | 159 (1.4%) | 154 (1.5%) | 351 (1.1%) | 176 (1.1%) | 161 (1.4%) | 154 (1.6%) |
| total | 700 | 344 | 205 | 189 | 539 | 259 | 310 | 250 |

### Average mode, target 1 % of suite time (caught, mean share): failing commits caught

| variant | rtdrive rolling | rtdrive single | rtdrive cold 10 % | rtdrive cold 20 % | cJSON rolling | cJSON single | cJSON cold 10 % | cJSON cold 20 % |
|---|---|---|---|---|---|---|---|---|
| current formula | 151 (1.8%) | 37 (2.9%) | 72 (1.4%) | 68 (1.0%) | 126 (1.0%) | 47 (1.0%) | 48 (1.0%) | 48 (1.6%) |
| no relevance column | 151 (1.8%) | 37 (2.9%) | 73 (1.4%) | 68 (1.0%) | 126 (1.0%) | 47 (0.8%) | 44 (1.0%) | 48 (1.4%) |
| co-occurrence, max | 148 (2.4%) | 35 (4.3%) | 73 (1.2%) | 65 (1.5%) | 127 (1.0%) | 46 (1.0%) | 50 (1.5%) | 45 (0.9%) |
| co-occurrence, sum | 148 (2.2%) | 35 (3.9%) | 73 (1.3%) | 67 (1.5%) | 125 (0.9%) | 46 (1.1%) | 49 (1.0%) | 48 (1.8%) |
| co-occurrence, top-3 mean | 148 (2.4%) | 35 (4.4%) | 74 (1.4%) | 64 (1.4%) | 126 (0.9%) | 46 (0.8%) | 51 (1.5%) | 47 (1.0%) |
| IDF cosine (changes) | 151 (1.8%) | 37 (2.9%) | 73 (1.4%) | 68 (1.0%) | 127 (1.1%) | 47 (0.9%) | 51 (1.6%) | 49 (1.5%) |
| IDF cosine (failing events) | 150 (1.8%) | 37 (2.9%) | 73 (1.3%) | 68 (1.0%) | 126 (1.0%) | 47 (0.9%) | 51 (1.3%) | 48 (1.5%) |
| IDF weighted Jaccard | 151 (1.8%) | 37 (2.9%) | 73 (1.4%) | 68 (1.0%) | 129 (1.0%) | 47 (1.0%) | 46 (1.6%) | 49 (1.5%) |
| IDF cosine + co-occurrence | 150 (1.8%) | 37 (2.9%) | 74 (1.3%) | 68 (1.1%) | 126 (0.9%) | 46 (1.1%) | 47 (1.1%) | 48 (1.3%) |
| embedding, cosine of pooled vectors | 150 (1.8%) | 37 (2.9%) | 72 (1.4%) | 68 (1.5%) | 126 (1.1%) | 48 (0.8%) | 50 (1.8%) | 48 (1.3%) |
| embedding, attention | 150 (1.8%) | 37 (2.9%) | 73 (1.3%) | 68 (1.1%) | 128 (1.0%) | 47 (0.8%) | 50 (1.6%) | 47 (1.3%) |
| embedding + failure links, cosine | 152 (1.8%) | 38 (2.9%) | 73 (1.4%) | 65 (1.1%) | 126 (1.0%) | 47 (0.9%) | 49 (1.1%) | 49 (2.0%) |
| embedding + failure links, attention | 150 (1.8%) | 37 (2.9%) | 73 (1.4%) | 66 (1.5%) | 125 (1.1%) | 46 (1.1%) | 49 (1.4%) | 48 (1.6%) |
| total | 196 | 81 | 78 | 71 | 149 | 55 | 56 | 57 |

### Summary against the current formula (default model, 8 data sets x 6 metrics)

| variant | failures: cells above noise (of 48) | failing commits: above noise (of 48) | cells better / worse (failures) | mean difference per data set: avg 5 % / avg 1 % / budget 1 % |
|---|---|---|---|---|
| no relevance column | 0 | 0 | 15 / 21 | +3.0 / -1.5 / -0.1 |
| co-occurrence, max | 1 | 0 | 15 / 23 | -3.2 / -4.0 / +0.8 |
| co-occurrence, sum | 1 | 0 | 19 / 21 | -1.0 / -1.8 / -1.0 |
| co-occurrence, top-3 mean | 0 | 1 | 19 / 23 | -3.4 / -4.5 / +2.5 |
| IDF cosine (changes) | 0 | 0 | 16 / 21 | +2.6 / -0.2 / -2.1 |
| IDF cosine (failing events) | 0 | 0 | 21 / 14 | +2.2 / +0.8 / +1.0 |
| IDF weighted Jaccard | 0 | 0 | 16 / 16 | +3.2 / -1.8 / +0.9 |
| IDF cosine + co-occurrence | 3 | 0 | 14 / 24 | -0.8 / -6.4 / +1.8 |
| embedding, cosine of pooled vectors | 1 | 1 | 16 / 21 | -0.1 / -0.5 / -1.9 |
| embedding, attention | 0 | 0 | 20 / 19 | +1.6 / -0.4 / +0.6 |
| embedding + failure links, cosine | 1 | 0 | 20 / 15 | +3.6 / +0.2 / +2.4 |
| embedding + failure links, attention | 0 | 0 | 17 / 16 | -0.5 / -1.1 / +2.5 |

### Fixed time budget per change: failures caught (rolling | single: 1 / 5 / 10 / 20 %; cold: 5 %)

| rtdrive | roll 1 | roll 5 | roll 10 | roll 20 | single 1 | single 5 | single 10 | single 20 | cold 10 % (5) | cold 20 % (5) |
|---|---|---|---|---|---|---|---|---|---|---|
| current formula | 483 | 611 | 627 | 636 | 228 | 287 | 300 | 307 | 179 | 165 |
| no relevance column | 488 | 610 | 627 | 636 | 241 | 287 | 300 | 307 | 180 | 165 |
| co-occurrence, max | 492 | 604 | 629 | 638 | 233 | 294 | 302 | 309 | 177 | 169 |
| co-occurrence, sum | 486 | 605 | 627 | 636 | 238 | 288 | 300 | 307 | 177 | 164 |
| co-occurrence, top-3 mean | 502 | 613 | 629 | 638 | 240 | 290 | 302 | 309 | 180 | 168 |
| IDF cosine (changes) | 489 | 610 | 627 | 636 | 230 | 281 | 300 | 307 | 179 | 167 |
| IDF cosine (failing events) | 495 | 609 | 627 | 636 | 232 | 283 | 300 | 307 | 177 | 168 |
| IDF weighted Jaccard | 499 | 610 | 627 | 636 | 240 | 288 | 300 | 307 | 179 | 165 |
| IDF cosine + co-occurrence | 502 | 604 | 627 | 636 | 236 | 286 | 300 | 307 | 177 | 164 |
| embedding, cosine of pooled vectors | 486 | 605 | 627 | 636 | 233 | 289 | 300 | 307 | 181 | 169 |
| embedding, attention | 490 | 608 | 627 | 636 | 239 | 287 | 300 | 307 | 181 | 166 |
| embedding + failure links, cosine | 501 | 613 | 627 | 636 | 239 | 290 | 300 | 307 | 178 | 163 |
| embedding + failure links, attention | 490 | 604 | 627 | 636 | 240 | 287 | 300 | 307 | 178 | 165 |
| total | 700 | 700 | 700 | 700 | 344 | 344 | 344 | 344 | 205 | 189 |

| cJSON | roll 1 | roll 5 | roll 10 | roll 20 | single 1 | single 5 | single 10 | single 20 | cold 10 % (5) | cold 20 % (5) |
|---|---|---|---|---|---|---|---|---|---|---|
| current formula | 331 | 357 | 377 | 419 | 172 | 189 | 168 | 211 | 173 | 149 |
| no relevance column | 331 | 350 | 385 | 424 | 172 | 185 | 188 | 213 | 165 | 146 |
| co-occurrence, max | 329 | 351 | 383 | 422 | 171 | 186 | 167 | 209 | 172 | 146 |
| co-occurrence, sum | 324 | 368 | 370 | 421 | 164 | 187 | 177 | 209 | 178 | 152 |
| co-occurrence, top-3 mean | 330 | 353 | 382 | 426 | 171 | 186 | 169 | 196 | 174 | 143 |
| IDF cosine (changes) | 332 | 354 | 371 | 415 | 172 | 189 | 162 | 188 | 167 | 127 |
| IDF cosine (failing events) | 331 | 358 | 396 | 425 | 172 | 190 | 190 | 198 | 168 | 152 |
| IDF weighted Jaccard | 331 | 353 | 367 | 415 | 172 | 189 | 158 | 188 | 178 | 127 |
| IDF cosine + co-occurrence | 330 | 352 | 380 | 420 | 169 | 187 | 174 | 187 | 178 | 114 |
| embedding, cosine of pooled vectors | 331 | 354 | 379 | 424 | 172 | 188 | 164 | 212 | 170 | 134 |
| embedding, attention | 332 | 353 | 395 | 426 | 172 | 188 | 197 | 211 | 170 | 134 |
| embedding + failure links, cosine | 330 | 352 | 397 | 428 | 172 | 188 | 188 | 199 | 177 | 141 |
| embedding + failure links, attention | 331 | 354 | 398 | 424 | 172 | 189 | 183 | 197 | 177 | 145 |
| total | 539 | 539 | 539 | 539 | 259 | 259 | 259 | 259 | 310 | 250 |

### Order of the tests, first 1 / 5 % of suite time: failures caught | failing commits caught

| variant | rtdrive rolling 1 % | rtdrive rolling 5 % | rtdrive single 1 % | rtdrive single 5 % | cJSON rolling 1 % | cJSON rolling 5 % | cJSON single 1 % | cJSON single 5 % |
|---|---|---|---|---|---|---|---|---|
| current formula | 526 \| 190 | 604 \| 191 | 237 \| 76 | 280 \| 78 | 333 \| 124 | 376 \| 133 | 172 \| 45 | 188 \| 49 |
| no relevance column | 521 \| 189 | 605 \| 191 | 236 \| 77 | 283 \| 78 | 333 \| 124 | 375 \| 133 | 172 \| 45 | 190 \| 49 |
| co-occurrence, max | 523 \| 190 | 604 \| 191 | 237 \| 76 | 281 \| 78 | 333 \| 124 | 378 \| 133 | 172 \| 45 | 190 \| 49 |
| co-occurrence, sum | 524 \| 190 | 604 \| 191 | 238 \| 77 | 281 \| 78 | 333 \| 123 | 378 \| 133 | 172 \| 45 | 189 \| 49 |
| co-occurrence, top-3 mean | 522 \| 190 | 606 \| 191 | 238 \| 77 | 282 \| 78 | 333 \| 124 | 375 \| 132 | 172 \| 45 | 189 \| 49 |
| IDF cosine (changes) | 524 \| 190 | 601 \| 191 | 236 \| 76 | 282 \| 78 | 333 \| 124 | 375 \| 133 | 172 \| 45 | 188 \| 49 |
| IDF cosine (failing events) | 525 \| 189 | 604 \| 191 | 238 \| 77 | 281 \| 78 | 333 \| 123 | 374 \| 133 | 172 \| 45 | 188 \| 49 |
| IDF weighted Jaccard | 524 \| 190 | 601 \| 191 | 237 \| 76 | 278 \| 78 | 334 \| 124 | 375 \| 133 | 172 \| 45 | 190 \| 49 |
| IDF cosine + co-occurrence | 526 \| 190 | 605 \| 191 | 239 \| 77 | 282 \| 78 | 332 \| 123 | 374 \| 133 | 172 \| 45 | 188 \| 49 |
| embedding, cosine of pooled vectors | 522 \| 190 | 602 \| 191 | 239 \| 77 | 278 \| 78 | 333 \| 124 | 375 \| 133 | 172 \| 45 | 188 \| 49 |
| embedding, attention | 521 \| 189 | 602 \| 191 | 238 \| 77 | 280 \| 78 | 332 \| 123 | 377 \| 133 | 172 \| 45 | 188 \| 49 |
| embedding + failure links, cosine | 522 \| 189 | 603 \| 191 | 239 \| 77 | 280 \| 78 | 333 \| 123 | 377 \| 133 | 172 \| 45 | 189 \| 49 |
| embedding + failure links, attention | 525 \| 190 | 605 \| 191 | 238 \| 76 | 279 \| 78 | 333 \| 123 | 377 \| 133 | 172 \| 45 | 189 \| 49 |

### Score alone, failing vs passing (change, test) pairs of the held-out commits: AUC (average precision)

| rtdrive | rolling all pairs | single all pairs | rolling pairs sharing no tag | single pairs sharing no tag |
|---|---|---|---|---|
| current formula | 0.599 (0.026) | 0.587 (0.032) | 0.500 (0.012) | 0.500 (0.018) |
| co-occurrence, max | 0.717 (0.042) | 0.681 (0.046) | 0.672 (0.027) | 0.622 (0.035) |
| co-occurrence, sum | 0.716 (0.051) | 0.688 (0.053) | 0.671 (0.034) | 0.632 (0.048) |
| co-occurrence, top-3 mean | 0.728 (0.047) | 0.692 (0.052) | 0.687 (0.030) | 0.636 (0.039) |
| IDF cosine (changes) | 0.599 (0.027) | 0.587 (0.033) | 0.500 (0.012) | 0.500 (0.018) |
| IDF cosine (failing events) | 0.599 (0.027) | 0.587 (0.032) | 0.500 (0.012) | 0.500 (0.018) |
| IDF weighted Jaccard | 0.599 (0.027) | 0.587 (0.031) | 0.500 (0.012) | 0.500 (0.018) |
| IDF cosine + co-occurrence | 0.711 (0.049) | 0.693 (0.060) | 0.662 (0.026) | 0.641 (0.037) |
| embedding, cosine of pooled vectors | 0.587 (0.024) | 0.549 (0.028) | 0.488 (0.012) | 0.448 (0.016) |
| embedding, attention | 0.573 (0.023) | 0.533 (0.025) | 0.467 (0.012) | 0.428 (0.015) |
| embedding + failure links, cosine | 0.618 (0.030) | 0.582 (0.036) | 0.530 (0.018) | 0.491 (0.024) |
| embedding + failure links, attention | 0.601 (0.026) | 0.563 (0.029) | 0.507 (0.014) | 0.467 (0.019) |
| (reference) the test's own earlier failure rate | 0.782 (0.050) | 0.802 (0.065) | 0.790 (0.053) | 0.805 (0.070) |
| pairs (failing) | 51204 (700) | 20682 (344) | 43611 (560) | 17708 (295) |

| cJSON | rolling all pairs | single all pairs | rolling pairs sharing no tag | single pairs sharing no tag |
|---|---|---|---|---|
| current formula | 0.682 (0.043) | 0.681 (0.041) | 0.500 (0.005) | 0.500 (0.007) |
| co-occurrence, max | 0.742 (0.031) | 0.713 (0.045) | 0.703 (0.022) | 0.646 (0.034) |
| co-occurrence, sum | 0.729 (0.036) | 0.682 (0.040) | 0.721 (0.035) | 0.667 (0.045) |
| co-occurrence, top-3 mean | 0.744 (0.031) | 0.705 (0.038) | 0.720 (0.025) | 0.661 (0.033) |
| IDF cosine (changes) | 0.683 (0.043) | 0.682 (0.044) | 0.500 (0.005) | 0.500 (0.007) |
| IDF cosine (failing events) | 0.682 (0.044) | 0.681 (0.041) | 0.500 (0.005) | 0.500 (0.007) |
| IDF weighted Jaccard | 0.682 (0.043) | 0.681 (0.042) | 0.500 (0.005) | 0.500 (0.007) |
| IDF cosine + co-occurrence | 0.786 (0.050) | 0.757 (0.049) | 0.708 (0.024) | 0.649 (0.037) |
| embedding, cosine of pooled vectors | 0.726 (0.033) | 0.735 (0.045) | 0.607 (0.009) | 0.616 (0.013) |
| embedding, attention | 0.717 (0.028) | 0.728 (0.032) | 0.599 (0.009) | 0.611 (0.012) |
| embedding + failure links, cosine | 0.714 (0.031) | 0.717 (0.033) | 0.586 (0.008) | 0.586 (0.011) |
| embedding + failure links, attention | 0.704 (0.027) | 0.710 (0.036) | 0.579 (0.008) | 0.582 (0.010) |
| (reference) the test's own earlier failure rate | 0.803 (0.045) | 0.806 (0.044) | 0.834 (0.039) | 0.815 (0.038) |
| pairs (failing) | 63963 (539) | 26720 (259) | 54568 (326) | 22997 (166) |

### Training noise of the current formula (5 seeds, subsample 0.8): min-max of failures caught

| data | average 5 | average 1 | budget 1 | budget 5 | time 1 | time 5 |
|---|---|---|---|---|---|---|
| rtdrive rolling | 605-611 | 450-459 | 485-498 | 604-610 | 521-524 | 600-603 |
| rtdrive single | 255-274 | 144-152 | 225-245 | 283-288 | 237-240 | 279-282 |
| rtdrive cold 10 % | 175-178 | 156-160 | 134-151 | 177-180 | 150-156 | 181-181 |
| rtdrive cold 20 % | 165-168 | 149-154 | 138-143 | 163-167 | 148-150 | 167-168 |
| cJSON rolling | 433-438 | 350-356 | 330-332 | 351-355 | 332-335 | 375-376 |
| cJSON single | 210-213 | 176-182 | 171-172 | 187-190 | 172-172 | 188-190 |
| cJSON cold 10 % | 208-221 | 163-173 | 159-160 | 165-179 | 160-160 | 174-177 |
| cJSON cold 20 % | 186-200 | 152-164 | 133-136 | 133-146 | 137-137 | 151-153 |

## Each score alone against faults (later run, no XGBoost)

Failing vs passing (change, test) pairs. Time split: first 25 % of commits history only, 25-50 % validation (hyper-parameters chosen here, by AUC within test-failure-rate groups), 50-100 % test. Every learned score is trained on earlier commits only (two-tower refit every 60 commits). No XGBoost. "no tag" = the pairs that share no tag under the current formula. Percentile: of the failing tests among the tests of the same change (1 = ranked first); hit@k: share of failing commits with a failing test in the first k. "within rate": AUC inside 10 groups of tests with similar earlier failure rate. "rate -> rate+score": test AUC of a logistic model on the rate alone and on rate + score (fitted on the validation slice).

### rtdrive: 51330 test pairs, 713 failing (573 of them in 43724 pairs with no shared tag), 197 failing commits

| score | AUC | AP | AUC no tag | percentile | percentile no tag | hit@1 | hit@3 | hit@10 | AUC within rate | rate -> rate+score |
|---|---|---|---|---|---|---|---|---|---|---|
| current formula | 0.598 | 0.028 | 0.500 | 0.601 | 0.537 | 0.05 | 0.20 | 0.30 | 0.556 | 0.779 -> 0.800 |
| coverage formula | 0.588 | 0.027 | 0.486 | 0.596 | 0.530 | 0.04 | 0.19 | 0.34 | 0.550 | 0.779 -> 0.797 |
| co-occurrence, max | 0.712 | 0.042 | 0.666 | 0.705 | 0.678 | 0.03 | 0.18 | 0.33 | 0.628 | 0.779 -> 0.796 |
| co-occurrence, sum | 0.715 | 0.051 | 0.670 | 0.679 | 0.654 | 0.16 | 0.25 | 0.37 | 0.647 | 0.779 -> 0.793 |
| co-occurrence, top-3 mean | 0.724 | 0.047 | 0.682 | 0.706 | 0.681 | 0.08 | 0.24 | 0.35 | 0.639 | 0.779 -> 0.796 |
| IDF cosine | 0.598 | 0.028 | 0.500 | 0.602 | 0.537 | 0.06 | 0.21 | 0.30 | 0.556 | 0.779 -> 0.801 |
| embedding, cosine | 0.583 | 0.024 | 0.485 | 0.598 | 0.537 | 0.04 | 0.17 | 0.30 | 0.555 | 0.779 -> 0.774 |
| embedding, attention | 0.579 | 0.023 | 0.478 | 0.598 | 0.537 | 0.05 | 0.18 | 0.30 | 0.549 | 0.779 -> 0.773 |
| embedding + failure links, cosine | 0.613 | 0.030 | 0.524 | 0.636 | 0.586 | 0.05 | 0.19 | 0.30 | 0.574 | 0.779 -> 0.777 |
| embedding + failure links, attention | 0.606 | 0.028 | 0.515 | 0.633 | 0.581 | 0.04 | 0.19 | 0.30 | 0.568 | 0.779 -> 0.776 |
| two-tower, mean pooling (supervised) | 0.533 | 0.016 | 0.479 | 0.621 | 0.599 | 0.02 | 0.09 | 0.19 | 0.485 | 0.779 -> 0.776 |
| two-tower, cross attention (supervised) | 0.531 | 0.016 | 0.479 | 0.611 | 0.593 | 0.02 | 0.07 | 0.19 | 0.484 | 0.779 -> 0.776 |
| word2vec (skip-gram, negative sampling), cosine | 0.538 | 0.023 | 0.419 | 0.578 | 0.517 | 0.04 | 0.17 | 0.28 | 0.496 | 0.779 -> 0.736 |
| word2vec + failure links, cosine | 0.578 | 0.028 | 0.472 | 0.629 | 0.573 | 0.05 | 0.21 | 0.34 | 0.529 | 0.779 -> 0.748 |
| small language model over tags, learned attention (contextual PMI) | 0.587 | 0.016 | 0.570 | 0.576 | 0.583 | 0.01 | 0.04 | 0.10 | 0.549 | 0.779 -> 0.778 |
| same, uniform attention (bag of tags) | 0.655 | 0.021 | 0.645 | 0.639 | 0.618 | 0.00 | 0.06 | 0.22 | 0.619 | 0.779 -> 0.800 |
| (reference) test's own earlier failure rate | 0.779 | 0.051 | 0.785 | 0.777 | 0.802 | 0.20 | 0.25 | 0.44 | 0.538 | 0.779 -> 0.779 |

Chosen on the validation slice: co-occurrence prior 20 runs; embedding cosine dim/tau (16, 1.0), attention (16, 1.0); two-tower pooled dim/sharpness/L2 (32, 1.0, 0.001), cross (32, 1.0, 0.001); tag language model (dim, attention, steps) None. Grid:

Tag language model, chosen on validation (dim, learned attention?, steps): (16, True, 1500) learned, (16, False, 300) uniform.

| group | settings tried | validation AUC within rate, min - max |
|---|---|---|
| cooc_top3 | 3 | 0.618 - 0.620 |
| emb_cos | 9 | 0.602 - 0.614 |
| emb_attn | 9 | 0.595 - 0.615 |
| tt_pool | 6 | 0.514 - 0.537 |
| tt_cross | 12 | 0.521 - 0.538 |
| lm | 8 | 0.492 - 0.566 |
| sgns | 4 | 0.564 - 0.632 |
| sgns_fail | 4 | 0.615 - 0.655 |

### cJSON: 63963 test pairs, 539 failing (326 of them in 54568 pairs with no shared tag), 149 failing commits

| score | AUC | AP | AUC no tag | percentile | percentile no tag | hit@1 | hit@3 | hit@10 | AUC within rate | rate -> rate+score |
|---|---|---|---|---|---|---|---|---|---|---|
| current formula | 0.682 | 0.043 | 0.500 | 0.673 | 0.531 | 0.17 | 0.45 | 0.50 | 0.635 | 0.803 -> 0.855 |
| coverage formula | 0.730 | 0.048 | 0.591 | 0.710 | 0.592 | 0.05 | 0.28 | 0.52 | 0.685 | 0.803 -> 0.867 |
| co-occurrence, max | 0.742 | 0.031 | 0.703 | 0.740 | 0.696 | 0.05 | 0.38 | 0.62 | 0.663 | 0.803 -> 0.824 |
| co-occurrence, sum | 0.729 | 0.036 | 0.721 | 0.686 | 0.666 | 0.26 | 0.42 | 0.60 | 0.693 | 0.803 -> 0.814 |
| co-occurrence, top-3 mean | 0.744 | 0.031 | 0.720 | 0.727 | 0.681 | 0.17 | 0.48 | 0.60 | 0.676 | 0.803 -> 0.824 |
| IDF cosine | 0.683 | 0.043 | 0.500 | 0.674 | 0.531 | 0.18 | 0.44 | 0.51 | 0.636 | 0.803 -> 0.856 |
| embedding, cosine | 0.713 | 0.033 | 0.578 | 0.699 | 0.598 | 0.18 | 0.46 | 0.54 | 0.671 | 0.803 -> 0.841 |
| embedding, attention | 0.708 | 0.030 | 0.574 | 0.691 | 0.596 | 0.19 | 0.47 | 0.54 | 0.666 | 0.803 -> 0.839 |
| embedding + failure links, cosine | 0.726 | 0.031 | 0.605 | 0.700 | 0.615 | 0.15 | 0.44 | 0.56 | 0.693 | 0.803 -> 0.847 |
| embedding + failure links, attention | 0.722 | 0.027 | 0.605 | 0.696 | 0.616 | 0.17 | 0.43 | 0.58 | 0.690 | 0.803 -> 0.845 |
| two-tower, mean pooling (supervised) | 0.724 | 0.027 | 0.734 | 0.686 | 0.677 | 0.12 | 0.29 | 0.48 | 0.667 | 0.803 -> 0.814 |
| two-tower, cross attention (supervised) | 0.717 | 0.026 | 0.723 | 0.680 | 0.673 | 0.11 | 0.28 | 0.48 | 0.663 | 0.803 -> 0.813 |
| word2vec (skip-gram, negative sampling), cosine | 0.701 | 0.037 | 0.559 | 0.728 | 0.634 | 0.10 | 0.42 | 0.56 | 0.652 | 0.803 -> 0.813 |
| word2vec + failure links, cosine | 0.699 | 0.037 | 0.565 | 0.718 | 0.628 | 0.19 | 0.46 | 0.62 | 0.661 | 0.803 -> 0.826 |
| small language model over tags, learned attention (contextual PMI) | 0.606 | 0.012 | 0.585 | 0.602 | 0.625 | 0.00 | 0.06 | 0.21 | 0.560 | 0.803 -> 0.814 |
| same, uniform attention (bag of tags) | 0.648 | 0.015 | 0.665 | 0.682 | 0.664 | 0.02 | 0.19 | 0.36 | 0.585 | 0.803 -> 0.809 |
| (reference) test's own earlier failure rate | 0.803 | 0.045 | 0.834 | 0.809 | 0.846 | 0.36 | 0.52 | 0.53 | 0.557 | 0.803 -> 0.803 |

Chosen on the validation slice: co-occurrence prior 20 runs; embedding cosine dim/tau (32, 1.0), attention (32, 1.0); two-tower pooled dim/sharpness/L2 (16, 1.0, 0.001), cross (16, 1.0, 0.001); tag language model (dim, attention, steps) None. Grid:

Tag language model, chosen on validation (dim, learned attention?, steps): (32, True, 1500) learned, (16, False, 1500) uniform.

| group | settings tried | validation AUC within rate, min - max |
|---|---|---|
| cooc_top3 | 3 | 0.853 - 0.858 |
| emb_cos | 9 | 0.780 - 0.821 |
| emb_attn | 9 | 0.778 - 0.819 |
| tt_pool | 6 | 0.617 - 0.829 |
| tt_cross | 12 | 0.617 - 0.824 |
| lm | 8 | 0.443 - 0.570 |
| sgns | 4 | 0.773 - 0.796 |
| sgns_fail | 4 | 0.768 - 0.780 |

Reading:
- Alone, learned co-occurrence ranks failing pairs best of the tag scores (AUC 0.71-0.72 rtdrive, 0.73-0.74 cJSON; formula 0.60 / 0.68, coverage formula 0.59 / 0.73) and is the only one clearly above 0.5 on the failing pairs without a shared tag (0.67-0.72; 80 % of failing pairs in rtdrive, 60 % in cJSON). Per change, nobody finds the failing test first: hit@1 is 0.00-0.26 for tag scores, 0.20 / 0.36 for the test's own failure rate, which beats every tag score on AUC (0.78 / 0.80).
- Beyond the failure rate: within groups of equal rate the tags still separate (up to 0.65 rtdrive, 0.69 cJSON), but added to the rate in a logistic model the gain is small: rtdrive 0.779 -> 0.80 (formula), 0.79-0.80 (co-occurrence), nothing for embeddings, towers and the language model; cJSON 0.803 -> 0.855 (formula), 0.867 (coverage), 0.81-0.82 (co-occurrence, towers, language model), 0.84-0.85 (embeddings). The hand-written overlap adds more beyond the rate than any learned score.
- Token-system methods (PPMI embeddings, word2vec with negative sampling, a supervised two-tower, a one-layer transformer over tag sets trained to predict hidden tags): none beats plain co-occurrence. The transformer (learned Q/K/V attention) is worse than its bag-of-tags version (AUC 0.59 / 0.61 vs 0.66 / 0.65): the histories hold only a few hundred failing events and ~100 tags, too little to train attention. Validation tuning transfers badly (cJSON within-rate AUC 0.82-0.86 on validation, 0.66-0.69 on test), so tuned values are weak evidence.
- Code: `tools/relevance_diagnostics.py`, `tools/token_lm_relevance.py`, `tools/relevance_diagnostics_report.py` (the eval folder's common.py must match the refactored src to run them).
