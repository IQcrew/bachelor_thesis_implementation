# Pipeline timing: one `tsel select` per project (4 December 2026)

Seconds of wall-clock time of the real command line, model server on the GPU.

| | rtdrive | cJSON |
|---|---:|---:|
| cold (empty cache, the change is tagged by the model) | 8.6 | 8.4 |
| warm (same command again, mean of 2) | 6.2 | 6.1 |
| commit | `e07a1ea2` | `78f09c38` |
| past runs in the workspace | 100800 | 101444 |
| tests | 130 | 163 |

- On 3 December, with the CPU model server, a cold run took 161 s (rtdrive) and 68 s (cJSON), warm 7 to 8 s. The workspaces and commits differ, so this is not an exact comparison.
- The model call is about 2 s of a cold run (cold minus warm, inferred). No step breakdown was measured.
- One cold run each. Other evaluation work was running on the PC, so treat the figures as indicative.
- The test catalog was filled before; no new test had to be tagged. The code includes the changes made after 22:15 on 4 December.
