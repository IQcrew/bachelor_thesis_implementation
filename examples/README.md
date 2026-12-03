# Example projects (simulated data)

Two C projects with history and recorded test results, for training and evaluating the prototype.

| Folder | What it is | History |
|---|---|---|
| `cjson/` | [cJSON](https://github.com/DaveGamble/cJSON), MIT license: a real pure-C JSON library with Unity unit tests | real upstream commits |
| `rtdrive/` | driver-style library: fixed-point and motor-control math, GPIO, PIT, PWM, ADC, DMA and audio drivers with interrupts, a register mock, a motor model | generated, 121 commits, with injected bugs that later commits fix |
| `history/` | `<name>.history.json` in the format of "History file" in the main `README.md`, plus the build problems met while collecting it | |
| `tools/` | scripts and the template that `rtdrive` is generated from | |

`cjson/` and `rtdrive/` are separate git repositories. The outer repository ignores them (`.gitignore`).
They have no remote of ours, so they are not submodules.

## Rebuild

From this folder, with `gcc` and `git` on PATH (Python standard library only):

```powershell
git clone -c core.autocrlf=false https://github.com/DaveGamble/cJSON.git cjson
git -C cjson checkout 6d9f244
python tools\make_rtdrive.py
python tools\collect_history.py rtdrive
python tools\collect_history.py cjson --since d19f3ae
python tools\show_failures.py rtdrive
```

`make_rtdrive.py --seed 1` (the default) gives the same commit hashes every time. `--force` replaces an existing `rtdrive/`.
cJSON takes about an hour, `rtdrive` about two minutes. `make test` inside `rtdrive/` runs its tests at the checked-out commit.

## Simulated failing changes

Real failures are rare, so more failing changes can be made for **training only**:

```powershell
python tools\simulate_failures.py rtdrive
python tools\simulate_failures.py cjson
```

Run `collect_history.py` first. Each simulated change is a git commit beside the main line (kept under
`refs/sim/`), listed in `history/<name>.simulated.json`: the history file format plus a `simulated` entry
per commit. The real history file and the branches are not changed.

| Kind | Parent | Head |
|---|---|---|
| `fault` | parent of a real commit F | F with one fault on a line F changed (a "first attempt" of F) |
| `undone_fix` | F itself | F with its source change taken back, its tests kept |

A change is kept only if it compiles, a test that passes on F fails on it, a second run fails the same
tests, and at most half of the tests fail (`--max-fail-fraction`). `--count` and `--per-commit` limit the pool.

Rules for using it:

- Never evaluate on it, and never add its runs to `test_runs.jsonl` or to any history input.
- `simulated.source_commit` is the real commit it was made from. A model may learn from it only if that
  commit is in its training period.
- `simulate.sample.pick` chooses changes so that they are a given `share` of the training changes.
- Weighting them below real data belongs to the training step, which is not built yet.
- Durations are left out (tests run in parallel here).

## Workspace settings

```toml
# rtdrive
sources = ["include/**/*.h", "src/**/*.c", "mock/**/*.c", "mock/**/*.h"]
tests   = ["test/*/test_*.c"]

# cjson
sources = ["cJSON.c", "cJSON.h", "cJSON_Utils.c", "cJSON_Utils.h"]
tests   = ["tests/*.c"]          # tests/unity/ is the test framework
```

## Reading the data

- A test is one test function, with the id `<test file>::<function>`.
  `rtdrive` groups them as `test/unit`, `test/driver` (mock hardware), `test/integration` and `test/system`.
- cJSON tests are registered with `RUN_TEST(name)`, `rtdrive` tests with `T_RUN(name)`.
- `duration_s` is measured on the PC that collected the data. Most tests take microseconds, so durations
  are noisy and give budgets in milliseconds, not the minutes of a hardware test bench.
- cJSON failures are rare and real: 35 of 73,332 runs, in 16 of 711 commits. A test that hangs is stopped
  after 20 s and recorded as failed with that duration.
- cJSON's history has branches. Commits are listed parents first, and `parent` is the first parent.
- A commit has runs only for the test programs that compiled; `full_run` is false if any did not.
- `rtdrive` was written for this purpose. Its failures sit close to the changed code, so results on it
  are likely better than on real company code. Report it as simulated data in the thesis.
