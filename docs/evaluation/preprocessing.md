# Google's per-commit pre-processing, on against off (4 December 2026)

`[modules] input_transform`; on is the default. With simulated changes, single split, budget 20 %. Setup: [summary.md](summary.md).

| method | rtdrive single | cJSON single |
|---|---|---|
| *failures there are* | 344 (220) in 81 commits | 259 (259) in 55 commits |
| pre-processing off, usual thresholds | 308 (192), 26 t, 16% | 200 (200), 12 t, 7% |
| pre-processing on, usual thresholds | 307 (193), 27 t, 15% | 208 (208), 11 t, 6% |
| pre-processing off, ranking only | 309 (193), 117 t, 23% | 200 (200), 101 t, 19% |
| pre-processing on, ranking only | 307 (193), 118 t, 22% | 208 (208), 109 t, 18% |

Differences are small (rtdrive 1 failure, cJSON 8 of 259) and from one split and one seed, so no clear gain or loss. The earlier comparison on the old histories found the same.
