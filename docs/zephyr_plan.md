# Zephyr as the third example: first plan (2026-12-04)

Aim: show the approach on a large real project, at the level of single test cases, with hundreds of failing commits.

## Measured on this PC (i5-13500H, WSL2 Ubuntu 26.04, 16 jobs, 7.6 GB RAM)

| What | Result |
|---|---|
| `tests/kernel/mutex`, first run / repeat | 55 s / 24 s |
| All of `tests/kernel` on `native_sim`, first run | 753 s |
| The same on a commit 5 steps older, compiler cache hit rate 98.7 % | 736 s |
| Outcome of both full runs | 1981 cases passed, none failed |
| Kernel configurations | 118 built and run |
| Build time and run time summed over all jobs (first run) | 10652 s and 70 s |
| C parser, 15,045 files, one thread | 108 s |
| Test cases found in `tests/` by the `ztest` adapter | 12,087 |

The compiler cache does not shorten a run. The time is in building each configuration (probably CMake and Kconfig steps, not measured separately).

Size of the whole host subset (dry run, configurations that can run): kernel 149, lib 219, net 428, drivers 223, subsys 511.

## What follows (estimates)

| Choice | 300 commits | 
|---|---|
| All of `tests/kernel` on every commit | about 61 h (300 × 12.3 min) |
| All five folders on every commit | about 25 days (about 10 times the configurations) |
| Only the configurations a commit can affect | much less for most commits, unknown until built and measured |

## Proposed first version

1. Test set: `tests/kernel` and `tests/lib`.
2. Real history: 100 recent commits first (estimate: 2 days of running, resumable), kept for evaluation. Expect few or no real failures.
3. Training failures: simulated faults (off-by-one, inverted condition, removed check, wrong constant, changed argument, missing initialisation) in `kernel/` and `lib/`. Run only the test folders that use the changed file. Target 500 failing changes.
4. Done: 10 simulated faults measured, see below.

## 10 simulated faults (measured 2026-12-04)

One random one-line fault in each of 10 files (`kernel/` mutex, sem, msg_q, pipe, timer, queue, mem_slab, stack, work; `lib/heap`), running only that file's test folders (6 to 57 cases).

- Run time with the fault: 28 to 62 s; the unchanged run takes about the same.
- 1 of 10 made tests fail (heap: 2 failed, 3 more not run after the crash; the same on a second run). None failed to build.
- Why the other 9 survived was not checked. Some lines may not be compiled in these configurations.

Estimate for 500 failing changes: at 10 % about 5,000 tries, roughly 2 to 3 days of running; at 30 % about 1 day. A sample of 10 does not fix the rate. A generator should take only lines that are compiled in the test configurations.

## Still to build

- Done: `examples/tools/collect_zephyr.py` (run in Linux, resumable) writes `history/zephyr.history.json`. Tried on one commit and four test folders: 103 cases passed. One case in several configurations is failed if any failed; durations are summed.
- A Zephyr fault generator that keeps the failing changes (the existing one builds with plain gcc).
- A workspace `ws_zephyr`.
- Not measured: time and memory of linking Zephyr into one dependency graph. Many test programs share function names, so the graph may link too much.
- Tagging 12,000 tests with the local model would take hours (estimate); start with the tagger off.
- Kconfig and devicetree changes are invisible to the parser.

## Setup

Workspace in Ubuntu: `~/zephyr-ws` (Zephyr, shallow clone of 600 commits, modules without the vendor HALs except `hal_nordic`, Python venv `.venv`). Run with `ZEPHYR_TOOLCHAIN_VARIANT=host` and `scripts/twister -p native_sim`.
