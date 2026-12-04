# Example projects (simulated data)

Two C projects with history and recorded test results, for training and evaluating the prototype.

| Folder | What it is | History |
|---|---|---|
| `cjson/` | [cJSON](https://github.com/DaveGamble/cJSON), MIT license: a real pure-C JSON library with Unity unit tests | real upstream commits with generated bug and fix commits between them |
| `rtdrive/` | driver-style library: fixed-point and motor-control math, GPIO, PIT, PWM, ADC, DMA and audio drivers with interrupts, a register mock, a motor model | generated: a finished library, then 800 small pull requests (see "Generated pull requests") |
| `history/` | `<name>.history.json` in the format of "History file" in the main `README.md`, plus the build problems met while collecting it | |
| `tools/` | scripts and the template that `rtdrive` is generated from | |

`cjson/` and `rtdrive/` are separate git repositories. The outer repository ignores them (`.gitignore`).
They have no remote of ours, so they are not submodules.

**Planned third example: Zephyr (not built yet).** Individual test cases (about 11,700 ZTEST cases; only the subset that runs on the host, `native_sim`), simulated failures made by mutations for training, and real failing pull requests for evaluation. The aim is to prove the approach on a large public project, since the final training happens inside NXP.

## Rebuild

From this folder, with `gcc` and `git` on PATH (Python standard library only):

```powershell
git clone -c core.autocrlf=false https://github.com/DaveGamble/cJSON.git cjson
git -C cjson checkout 6d9f244
python tools\make_rtdrive_steady.py
python tools\collect_history.py cjson --since d19f3ae
python tools\show_failures.py rtdrive
```

`make_rtdrive_steady.py --seed 1` (the default) is written to give the same commit hashes every time. `--force` replaces an existing `rtdrive/`.
cJSON takes about an hour to collect and two more to insert bugs; `rtdrive` takes about 100 minutes to generate. `make test` inside `rtdrive/` runs its tests at the checked-out commit.

## Generated pull requests

Real failures were too few to learn from, so both projects now have machine-made pull requests with
failing tests (4 December 2026).

| | rtdrive | cJSON |
|---|---|---|
| History entries | 801 | 1279 (711 real, 568 generated) |
| With a failing test | 386 | 300 (16 real, 284 generated) |
| With a newly failing test, on main | 288 | 287 |
| Failing tests per failing commit: 1-2 / 3-5 / 6-15 / 16+ | 300 / 45 / 33 / 8 | 194 / 47 / 30 / 21 (main) |
| Newest 20 % of main: failing commits | 82 of 161 | 55 of 170 |

**rtdrive** (`make_rtdrive_steady.py`): the whole library with its tests is the first commit, then 800
pull requests that change `src/`; 8 of them also add a test. Kinds (seed 1): 288 bug, 288 fix, 185 tidy
(rewrites that behave as before), 39 change (a fault no test notices).

**cJSON** (`insert_bugs.py`): after real commits of main, a bug commit (one fault in `cJSON.c` or
`cJSON_Utils.c`) and a fix commit that restores the files. The real commits keep files, messages, dates
and results, but the 282 after the first insertion have new ids (`history/cjson.idmap.json`, old to
new). Generated history entries have a `generated` field; real ones have none, so results can be
reported for each separately. Run it on a copy of `cjson/` as cloned and collected:

```powershell
python tools\insert_bugs.py --repo <copy of cjson> --history-dir <copy of history>
```

The bugs use the same operators as the simulated failing changes below, so those match the generated
failures more closely than real ones. Say so when reporting results.

The earlier data is archived as `rtdrive_v1/`, `cjson_v1/` and `history/*_v1.*.json`. `make_rtdrive.py`
is the script that made `rtdrive_v1`.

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

The current `rtdrive` pool has 300 changes: 288 `undone_fix` and 12 `fault`. The history has hundreds of
generated "fix" commits, so most `undone_fix` changes bring back a bug the history already holds and add
little new information. Keep this in mind when reading what simulated failures gain on `rtdrive`.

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
- cJSON's real failures are rare: 35 of 73,332 runs, in 16 of 711 commits; the others are generated. A test that hangs is stopped
  after 20 s and recorded as failed with that duration.
- cJSON's history has branches. Commits are listed parents first, and `parent` is the first parent.
- A commit has runs only for the test programs that compiled; `full_run` is false if any did not.
- `rtdrive` was written for this purpose. Its failures sit close to the changed code, so results on it
  are likely better than on real company code. Report it as simulated data in the thesis.
