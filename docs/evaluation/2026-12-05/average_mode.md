# Campaign builder: average mode (5 December 2026)

New builder, model without simulated changes, same held-out commits as [comparison.md](comparison.md). In average mode the percentage is the target for the average share of suite time per change; in the fixed mode it is the budget of every change. Score overhead 0 unless said. Cells: failures caught | mean share per change | 90th percentile | maximum. No old values: the average mode did not exist in the 4 December run.

## Target 5 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 617 | 4.7% | 5.5% | 92% |
| average mode | 596 | 4.8% | 5.9% | 94% |
| average mode, overhead 0.5 s | 237 | 4.1% | 0.5% | 95% |
| average mode, at most 3 x the target per change | 596 | 4.2% | 5.4% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 617 | 4.7% | 5.5% | 92% |

## Target 5 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 367 | 1.8% | 4.5% | 10% |
| average mode | 432 | 5.5% | 23.9% | 91% |
| average mode, overhead 0.5 s | 200 | 5.0% | 22.7% | 91% |
| average mode, at most 3 x the target per change | 389 | 2.7% | 8.9% | 29% |
| fixed budget + stretch 1.0 from risk 0.3 | 373 | 2.0% | 5.1% | 10% |

## Target 5 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 292 | 6.1% | 5.6% | 92% |
| average mode | 270 | 5.2% | 5.4% | 92% |
| average mode, overhead 0.5 s | 143 | 6.2% | 4.5% | 94% |
| average mode, at most 3 x the target per change | 270 | 4.9% | 5.2% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 292 | 6.1% | 5.6% | 92% |

## Target 5 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 189 | 2.1% | 5.3% | 10% |
| average mode | 210 | 4.8% | 12.7% | 76% |
| average mode, overhead 0.5 s | 70 | 4.4% | 20.1% | 83% |
| average mode, at most 3 x the target per change | 195 | 2.6% | 7.3% | 29% |
| fixed budget + stretch 1.0 from risk 0.3 | 191 | 2.3% | 5.7% | 10% |

## Target 1 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 544 | 2.0% | 1.4% | 92% |
| average mode | 421 | 1.6% | 1.4% | 92% |
| average mode, overhead 0.5 s | 183 | 1.4% | 0.1% | 92% |
| average mode, at most 3 x the target per change | 417 | 1.5% | 1.4% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 544 | 2.0% | 1.5% | 92% |

## Target 1 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 331 | 0.2% | 0.7% | 2% |
| average mode | 350 | 1.2% | 3.1% | 43% |
| average mode, overhead 0.5 s | 61 | 1.2% | 0.0% | 90% |
| average mode, at most 3 x the target per change | 335 | 0.5% | 1.8% | 6% |
| fixed budget + stretch 1.0 from risk 0.3 | 331 | 0.2% | 0.7% | 2% |

## Target 1 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 260 | 3.6% | 1.6% | 92% |
| average mode | 150 | 2.9% | 1.4% | 92% |
| average mode, overhead 0.5 s | 117 | 2.7% | 0.4% | 92% |
| average mode, at most 3 x the target per change | 150 | 2.9% | 1.4% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 260 | 3.6% | 1.8% | 92% |

## Target 1 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 171 | 0.2% | 0.7% | 2% |
| average mode | 179 | 1.0% | 2.1% | 35% |
| average mode, overhead 0.5 s | 21 | 0.8% | 0.0% | 26% |
| average mode, at most 3 x the target per change | 171 | 0.4% | 1.7% | 6% |
| fixed budget + stretch 1.0 from risk 0.3 | 171 | 0.2% | 0.7% | 2% |

## Target 2 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 571 | 2.8% | 2.7% | 92% |
| average mode | 479 | 2.3% | 3.7% | 92% |
| average mode, overhead 0.5 s | 190 | 1.4% | 0.2% | 92% |
| average mode, at most 3 x the target per change | 477 | 2.3% | 3.7% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 571 | 2.8% | 2.7% | 92% |

## Target 2 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 331 | 0.2% | 0.9% | 2% |
| average mode | 380 | 2.1% | 5.5% | 44% |
| average mode, overhead 0.5 s | 93 | 2.5% | 0.1% | 91% |
| average mode, at most 3 x the target per change | 361 | 1.2% | 5.1% | 10% |
| fixed budget + stretch 1.0 from risk 0.3 | 338 | 0.5% | 1.5% | 6% |

## Target 2 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 272 | 4.4% | 2.8% | 92% |
| average mode | 163 | 3.2% | 2.8% | 92% |
| average mode, overhead 0.5 s | 121 | 2.7% | 0.4% | 92% |
| average mode, at most 3 x the target per change | 163 | 3.2% | 2.8% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 272 | 4.4% | 2.8% | 92% |

## Target 2 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 172 | 0.2% | 0.7% | 2% |
| average mode | 200 | 2.0% | 5.4% | 39% |
| average mode, overhead 0.5 s | 29 | 1.6% | 0.1% | 68% |
| average mode, at most 3 x the target per change | 188 | 1.2% | 5.1% | 10% |
| fixed budget + stretch 1.0 from risk 0.3 | 173 | 0.5% | 1.5% | 6% |

## Target 3 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 586 | 3.5% | 3.6% | 92% |
| average mode | 543 | 3.1% | 4.7% | 92% |
| average mode, overhead 0.5 s | 203 | 2.4% | 0.2% | 92% |
| average mode, at most 3 x the target per change | 542 | 3.0% | 4.7% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 586 | 3.5% | 3.6% | 92% |

## Target 3 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 353 | 1.2% | 2.9% | 6% |
| average mode | 398 | 3.1% | 5.8% | 44% |
| average mode, overhead 0.5 s | 144 | 3.4% | 10.2% | 91% |
| average mode, at most 3 x the target per change | 374 | 1.7% | 5.7% | 10% |
| fixed budget + stretch 1.0 from risk 0.3 | 360 | 1.4% | 3.4% | 10% |

## Target 3 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 282 | 5.2% | 4.0% | 92% |
| average mode | 199 | 3.6% | 3.8% | 92% |
| average mode, overhead 0.5 s | 125 | 2.8% | 0.5% | 92% |
| average mode, at most 3 x the target per change | 199 | 3.6% | 3.8% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 282 | 5.2% | 4.0% | 92% |

## Target 3 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 178 | 1.2% | 2.9% | 6% |
| average mode | 202 | 3.0% | 5.7% | 44% |
| average mode, overhead 0.5 s | 45 | 2.7% | 4.3% | 68% |
| average mode, at most 3 x the target per change | 191 | 1.7% | 5.7% | 10% |
| fixed budget + stretch 1.0 from risk 0.3 | 180 | 1.4% | 3.4% | 10% |

## Target 10 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 627 | 5.0% | 6.9% | 92% |
| average mode | 633 | 9.6% | 16.7% | 100% |
| average mode, overhead 0.5 s | 319 | 10.4% | 66.9% | 98% |
| average mode, at most 3 x the target per change | 626 | 6.7% | 15.9% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 628 | 5.0% | 7.2% | 92% |

## Target 10 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 397 | 3.5% | 9.3% | 12% |
| average mode | 474 | 10.0% | 31.4% | 92% |
| average mode, overhead 0.5 s | 335 | 9.6% | 27.2% | 91% |
| average mode, at most 3 x the target per change | 464 | 7.8% | 28.3% | 49% |
| fixed budget + stretch 1.0 from risk 0.3 | 398 | 3.6% | 9.5% | 20% |

## Target 10 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 300 | 6.5% | 7.9% | 92% |
| average mode | 308 | 11.7% | 22.7% | 100% |
| average mode, overhead 0.5 s | 189 | 15.2% | 87.7% | 98% |
| average mode, at most 3 x the target per change | 299 | 7.9% | 16.0% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 301 | 6.7% | 8.0% | 92% |

## Target 10 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 200 | 3.6% | 9.6% | 11% |
| average mode | 231 | 9.6% | 28.5% | 92% |
| average mode, overhead 0.5 s | 135 | 9.7% | 26.8% | 91% |
| average mode, at most 3 x the target per change | 226 | 7.4% | 27.8% | 47% |
| fixed budget + stretch 1.0 from risk 0.3 | 201 | 3.7% | 9.9% | 20% |

## Target 20 %: rtdrive rolling (700 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 636 | 14.9% | 20.0% | 92% |
| average mode | 650 | 20.2% | 93.6% | 100% |
| average mode, overhead 0.5 s | 382 | 20.6% | 93.7% | 99% |
| average mode, at most 3 x the target per change | 642 | 15.1% | 51.7% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 640 | 15.1% | 20.2% | 92% |

## Target 20 %: cJSON rolling (539 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 424 | 5.6% | 19.0% | 37% |
| average mode | 510 | 19.6% | 87.1% | 94% |
| average mode, overhead 0.5 s | 468 | 19.8% | 87.1% | 94% |
| average mode, at most 3 x the target per change | 500 | 15.0% | 52.7% | 69% |
| fixed budget + stretch 1.0 from risk 0.3 | 449 | 7.4% | 22.0% | 43% |

## Target 20 %: rtdrive single (344 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 307 | 16.2% | 21.7% | 92% |
| average mode | 318 | 24.0% | 94.5% | 100% |
| average mode, overhead 0.5 s | 220 | 27.3% | 94.4% | 99% |
| average mode, at most 3 x the target per change | 313 | 18.6% | 52.1% | 92% |
| fixed budget + stretch 1.0 from risk 0.3 | 311 | 17.0% | 23.1% | 92% |

## Target 20 %: cJSON single (259 failures)

| mode | caught | mean share | p90 | max |
|---|---|---|---|---|
| fixed budget per change | 212 | 5.7% | 19.2% | 37% |
| average mode | 251 | 19.1% | 85.6% | 94% |
| average mode, overhead 0.5 s | 204 | 19.3% | 85.5% | 94% |
| average mode, at most 3 x the target per change | 247 | 14.6% | 51.7% | 69% |
| fixed budget + stretch 1.0 from risk 0.3 | 224 | 8.0% | 24.7% | 40% |

