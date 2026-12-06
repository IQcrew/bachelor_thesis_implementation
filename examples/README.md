# Example projects

Two C projects with history and test results for training and evaluating the tool.

| Folder | Content |
|---|---|
| `cjson/` | [cJSON](https://github.com/DaveGamble/cJSON) (MIT), a real C JSON library with Unity tests: real upstream commits with generated bug and fix commits between them |
| `rtdrive/` | generated driver-style library (fixed-point and motor math, GPIO, PIT, PWM, ADC, DMA, audio, register mock, motor model): a finished library, then 800 small pull requests |
| `smoke/` | a tiny C project (5 tests) for `smoke.cmd`, the quick functional check of the tool |
| `history/` | `<name>.history.json` (format: main README "File formats"), simulated changes, build problems |
| `tools/` | generators and the `rtdrive` template |
| `cjson_v1/`, `rtdrive_v1/`, `history/*_v1.*` | archived earlier data |

`cjson/` and `rtdrive/` are separate git repositories, ignored by the outer one.

## Rebuild

From this folder, with `gcc` and `git` on PATH:

```powershell
git clone -c core.autocrlf=false https://github.com/DaveGamble/cJSON.git cjson
```
```powershell
git -C cjson checkout 6d9f244
```
```powershell
python tools\make_rtdrive_steady.py
```
```powershell
python tools\collect_history.py cjson --since d19f3ae
```
```powershell
python tools\show_failures.py rtdrive
```

- `make_rtdrive_steady.py --seed 1` (default) gives the same commit hashes every time; `--force` replaces `rtdrive/`.
- Time: cJSON about 1 h to collect and 2 h to insert bugs; rtdrive about 100 min.
- `make test` inside `rtdrive/` runs its tests.
- `make_rtdrive.py` made `rtdrive_v1` and is also the library `make_rtdrive_steady.py` uses.

## Generated pull requests

| | rtdrive | cJSON |
|---|---|---|
| History entries | 801 | 1279 (711 real, 568 generated) |
| With a failing test | 386 | 300 (16 real, 284 generated) |
| With a newly failing test, on main | 288 | 287 |
| Failing tests per failing commit: 1-2 / 3-5 / 6-15 / 16+ | 300 / 45 / 33 / 8 | 194 / 47 / 30 / 21 (main) |
| Newest 20 % of main: failing commits | 82 of 161 | 55 of 170 |

**rtdrive:** the first commit holds the whole library with tests; then 800 pull requests that change `src/` (8 also add a test). Kinds with seed 1: 288 bug, 288 fix, 185 tidy (same behaviour), 39 change (a fault no test notices).

**cJSON** (`insert_bugs.py`): after real commits of main, a bug commit (one fault in `cJSON.c` or `cJSON_Utils.c`) and a fix commit. Real commits keep files, messages, dates and results; the 282 after the first insertion have new ids (`history/cjson.idmap.json`). Generated entries have a `generated` field. Run on a copy of the collected `cjson/`:

```powershell
python tools\insert_bugs.py --repo <copy of cjson> --history-dir <copy of history>
```

## Simulated failing changes (training only)

```powershell
python tools\simulate_failures.py rtdrive
```
```powershell
python tools\simulate_failures.py cjson
```

Needs `collect_history.py` first. Each change is a commit beside main (under `refs/sim/`), listed in `history/<name>.simulated.json`. History file and branches are not changed.

| Kind | Parent | Head |
|---|---|---|
| `fault` | parent of a real commit F | F with one fault on a line F changed |
| `undone_fix` | F | F with its source change undone, tests kept |

- Kept only if it compiles, a test passing on F fails (the same on a second run), and at most half of the tests fail (`--max-fail-fraction`). `--count`, `--per-commit` limit the pool.
- Use for training only (`[risk] simulated`, `evaluate --simulated`); never as history or evaluation data.
- Durations are left out.
- The `rtdrive` pool is 300 changes, 288 of them `undone_fix`, which mostly bring back bugs the history already holds.

The generated bugs use the same fault operators as the simulated changes, so those match generated failures more closely than real ones. Say so when reporting results.

## Workspace settings

```toml
# rtdrive
sources = ["include/**/*.h", "src/**/*.c", "mock/**/*.c", "mock/**/*.h"]
tests   = ["test/*/test_*.c"]

# cjson
sources = ["cJSON.c", "cJSON.h", "cJSON_Utils.c", "cJSON_Utils.h"]
tests   = ["tests/*.c"]          # tests/unity/ is the test framework
```

Tests take microseconds, so set `[campaign] overhead_s = 0`.

## Reading the data

- Test id: `<test file>::<function>`. rtdrive groups tests in `test/unit`, `driver`, `integration`, `system`.
- Registration macros: `RUN_TEST` (cJSON), `T_RUN` (rtdrive).
- `duration_s` was measured on the collecting PC; microsecond values are noisy.
- cJSON real failures are rare: 35 of 73,332 runs, 16 of 711 commits. A hanging test is stopped after 20 s and recorded as failed.
- cJSON history has branches; commits are listed parents first.
- A commit has runs only for test programs that compiled; otherwise `full_run` is false.
- rtdrive failures sit close to the changed code, so results on it are likely better than on company code. Report it as simulated data.

## Zephyr: planned third example (not built)

Aim: a large real project at the level of single test cases: ZTEST cases of the host-runnable `native_sim` subset, mutations for training, real failing pull requests for evaluation.

**Measured 4 December 2026** (i5-13500H, WSL2 Ubuntu, 16 jobs):

| What | Result |
|---|---|
| All of `tests/kernel`, first run / commit 5 steps older with 98.7 % compiler cache hits | 753 s / 736 s (1981 cases passed) |
| Build and run time summed over jobs | 10652 s and 70 s |
| Configurations that can run: kernel, lib, net, drivers, subsys | 149, 219, 428, 223, 511 |
| `ztest` cases found in `tests/` | 12,087 |
| Parsing 15,045 files, one thread | 108 s |
| 10 random one-line faults, each running only its file's test folders (28 to 62 s each) | 1 made tests fail |

Running all of `tests/kernel` on 300 commits would take about 61 h.

**Plan:** test set `tests/kernel` and `tests/lib`; 100 recent commits of real history for evaluation (about 2 days); simulated faults in `kernel/` and `lib/` on compiled lines only, running only affected test folders, target 500 failing changes (1 to 3 days).

**Done:** `tools/collect_zephyr.py` (run in Linux, resumable) writes `history/zephyr.history.json`; tried on one commit.

**Missing:** fault generator for Zephyr, workspace, time and memory of one dependency graph (shared names may link too much), tagging 12,000 tests (start with the tagger off). Kconfig and devicetree changes are invisible to the parser.

**Setup:** Ubuntu `~/zephyr-ws` (shallow clone, modules without vendor HALs except `hal_nordic`, venv `.venv`); `ZEPHYR_TOOLCHAIN_VARIANT=host`, `scripts/twister -p native_sim`.
