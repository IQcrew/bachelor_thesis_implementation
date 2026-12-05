# tsel: user manual

`tsel` looks at a code change in a C project and picks the tests most likely to fail, as many as fit a time budget you give it. It learns from the results of earlier test runs, so it gets better over time. It does not run tests itself.

This manual only says how to install and use the tool. How it works inside and why: [README.md](README.md).

> **State of this manual (2026-12-04).** Written against the code of that day. Other work is changing the code right now, so commands, options and settings may still change. Lines marked **[not verified]** could not be checked in the code or by running the tool.

## 1. Requirements

- Windows 10/11, 64-bit. (Linux scripts do not exist yet.)
- `git` on PATH. The project you test must be a git repository.
- About 6 GB of disk space (Python packages, language model, optional GPU build).
- Optional: an NVIDIA GPU (about 3.5 GB of free GPU memory) makes the language model about 30 to 100 times faster. Without one it runs on the CPU.
- An internet connection for the installation only. The tool itself works offline.

Everything is installed inside the tool's folder. Nothing is installed on the system and PATH is not changed.

## 2. Installation

Open PowerShell or `cmd` in the tool's folder (the one with `README.md`) and run:

```powershell
scripts\setup.cmd
```

No admin rights and no change of the PowerShell execution policy are needed. It installs the Python packages into `.venv\`, and llama.cpp (b12774) and the model (Qwen3.5 4B, 2.7 GB) into `llm\`, and checks the downloads against fixed SHA-256 sums. With `nvidia-smi` present it also gets the CUDA build (about 750 MB). It is safe to run again: what is there is kept.

- It uses Python 3.12 or newer if you have it (then `python scripts\setup.py` does the same). Otherwise it first downloads uv and a Python into `.tools\` and `.python\`.
- Options: `--dry-run` (only show what would happen and which files are needed), `--cpu`, `--gpu`, `--no-llm`.

**Without downloads.** Python 3.12 or newer must be installed. Put these files in one folder and run `scripts\setup.cmd --offline D:\files`:

- the llama.cpp zips and the model (`scripts\setup.cmd --dry-run` prints their addresses);
- a subfolder `wheels\` with the Python packages, made on a computer with internet and the same Python version:

```powershell
python -m pip download -d wheels pyyaml==6.0.3 numpy==2.5.5 scikit-learn==1.9.1 xgboost==3.4.1 "uv_build>=0.13,<0.14"
```

Without `wheels\`, pip uses its configured package index (for example a company mirror).

Check the installation:

```powershell
.\tsel.cmd --help
```

It should list the commands `init`, `add-tests`, `import`, `select`, `update`, `train`, `replay`, `evaluate`, `llm`.

**Calling the tool.** Every `tsel ...` in this manual means `.\tsel.cmd ...` in the tool's folder (from elsewhere, give the path to `tsel.cmd`). There is no need to activate `.venv\`.

After moving the tool's folder, delete `.venv\` and run setup again. If company rules also block batch files or programs in your own folders, ask your IT department; **[not verified]** on such a computer.

## 3. The model server

The tool asks a local language model to label code with tags (section 5). The model runs as a small server that you start once and leave running.

```powershell
.\tsel.cmd llm start      # in the background; GPU if there is one, else CPU
.\tsel.cmd llm status
.\tsel.cmd llm stop
```

- It listens on `http://127.0.0.1:8080` and writes its log to `llm\server.log`.
- `llm start` does not start a second server if one is on the port. `llm stop` stops only a server that `llm start` started.
- Options of `start`: `--cpu`, `--foreground` (stays in the window, stop with Ctrl+C), `--dry-run`, `--port 8090` (then set `url` in the `[llm]` section of `workspace.toml` to match).
- On the GPU one model call takes about 1 to 2 s; on the CPU about 60 to 80 s.

Commands that do not need the model (`train`, `import`, and `select` with `tagger = "none"`) work without the server. **[not verified]** which commands skip the model when the tags are already cached; assume `add-tests`, `select`, `update` and `replay` need it.

## 4. Create a workspace

A workspace is one folder per project. It holds the settings and everything the tool stores. It can be anywhere; it is given with `--ws`.

```powershell
tsel init --ws C:\work\ws_motor --repo C:\work\motor_control
```

This copies the template and writes the repository path into `workspace.toml`. It refuses if the workspace already has a `workspace.toml`. `--repo` must be the top folder of the git repository.

Now open `C:\work\ws_motor\workspace.toml` and fix at least these lines in `[project]` (paths are relative to the repository, `**` means any subfolder):

```toml
sources = ["src/**/*.c", "include/**/*.h"]   # the code under test
tests   = ["test/**/test_*.c"]               # the test files
main_branch = "main"                          # commits reachable from it count as merged
test_run_macros = ["RUN_TEST", "T_RUN"]       # how a test case is started in your test files
isr_patterns = ["*_IRQHandler"]               # names of interrupt handlers
```

The template contains `CHANGE_ME` placeholders for `sources` and `tests`; replace them.

A test is one test function, named `<test file>::<function>`, for example `test/pwm/test_pwm.c::test_duty_cycle`. Tests are found in the files matched by `tests`. Unity, ZTEST, CUnit, Check, CMocka, Criterion and your `test_run_macros` are recognised automatically. If your tests are plain functions, add `test_frameworks = ["auto", "plain"]` and, to leave helper functions out, `plain_test_pattern = "test_*"`.

## 5. Tags and the test catalog

The tool decides which tests relate to a change by comparing **tags**: short labels such as `timer` or `uart`. You control the tag list; the language model only picks from it.

### Tags (`data\catalog\tags.yaml`)

The template has a default list for embedded C. Edit it to fit your project:

```yaml
tags:
  - name: timer
    description: timers, counters, PWM and delays
```

Use tags that name features or areas of the code. Do not add tags for test levels, the build or kinds of change: they sit on many tests and tell the tool nothing. Do this **before** the first `add-tests`; changing the tag list later does not re-tag the tests that are already in the catalog.

### Build the catalog

```powershell
tsel add-tests --ws C:\work\ws_motor
```

This finds all test functions at the tip of `main_branch`, asks the model to tag each one, and writes `data\catalog\tests.yaml`. The first run is the slow one (one model call per test). Add `--commit <sha>` to use another commit. Example output:

```
170 active tests (170 new or changed, 0 now inactive)
```

### What you check and may edit (`data\catalog\tests.yaml`)

One entry per test:

```yaml
- id: "test/pwm/test_pwm.c::test_duty_cycle"
  name: test_duty_cycle
  file: test/pwm/test_pwm.c
  tags: [timer, gpio]
  tagged_by: llm
  suggested_tags: []
  active: true
```

- **Check the tags** of a sample of tests. Wrong tags give wrong rankings.
- **Fix a tag by hand:** edit `tags` and set `tagged_by: person`. A test tagged by a person is never overwritten by the tool.
- `tagged_by: llm` entries are re-tagged automatically when the test's code changes.
- `slight:` (if present) lists the tags that only slightly apply; the others are main tags. You can leave it alone.
- **Suggested tags.** For a new test the model may propose a tag that is not in `tags.yaml`. It is kept in `suggested_tags` (name and description) and is **not used** until you approve it. To approve: add it to `tags.yaml` and to the test's `tags`. There is no command for this; it is done by hand. **[not verified]** that the code never writes suggestions anywhere else; the README says approving is not built yet.
- A test that disappears from the code gets `active: false`. Do not delete entries.
- `requirements`, `spec`, `description` are optional notes; the tool stores them and does not use them.

The tool does not draft a tag list for you (`tsel tags` is planned, not built).

## 6. Daily use

The tool does not run tests. Your CI does. The flow for each pull request:

1. `tsel select` gives the list of tests to run.
2. CI runs them and writes the results to a JSON file.
3. After the merge, `tsel update` records the results and retrains the model.

### 6.1 First: give it history

A new workspace has no test results. Give it old ones, if you have them, in this JSON format (`sha` is the full commit id, `date` has a time zone, `outcome` is `passed` or `failed`, `duration_s` may be left out, `full_run: true` means every test ran on that commit):

```json
{
  "commits": [
    {
      "sha": "a1b2c3d4e5f6...",
      "date": "2025-03-14T10:22:00Z",
      "full_run": true,
      "runs": [
        { "test": "test/pwm/test_pwm.c::test_duty_cycle", "outcome": "passed", "duration_s": 12.4 },
        { "test": "test/adc/test_adc.c::test_dma_read",   "outcome": "failed", "duration_s": 48.0 }
      ]
    }
  ]
}
```

Choose one:

```powershell
# a) just store the results, then train once
tsel import --ws C:\work\ws_motor --history history.json
tsel train  --ws C:\work\ws_motor

# b) walk through the old commits as if they were happening now (slow, uses the model server)
tsel replay --ws C:\work\ws_motor --history history.json --budget 900 --warmup 20
```

- `import` prints `N commits imported, M already there`. It records the results only; it does not look at the code.
- `replay` goes through the commits of `main_branch` oldest first. For each commit that has results it predicts, then updates the catalog, the runs and the model. `--warmup N` skips predicting the first N commits (they only build history). `--train-every N` trains after every N-th commit with results (default 1; a larger number is faster). It needs a workspace with **no recorded runs yet**. Progress goes to the screen: `37/400 3fa91c0d2e runs 170 model m-0012`. A replay of a long history takes hours on the CPU.
- `train` fits the model on everything stored. It prints `model <version>`, or `no model: no round has results yet`.

Without any history the tool still works: every test gets a score from the code analysis and the tags alone, until enough failures have been recorded (the `min_failures` setting, default 10).

### 6.2 For a pull request: `tsel select`

```powershell
tsel select --ws C:\work\ws_motor --base origin/main --head my-branch
```

By default there is no time limit for the single change: the tool aims at an **average share of the suite time over many changes** (`[campaign] target_share`, 5 % unless you set it). One change may take 1 %, another 9 %. Add `--budget 900` for a fixed number of seconds for this one change instead.

- `--base` and `--head`: the two commits (any git name or sha) that bound the change.
- `--budget`: optional. Seconds of test time you can afford for this change. Without it the average mode described above is used.
- `--recall`: only predict; the result does not decide what runs (use it when all tests run anyway, to collect data without selection).
- `--out file.json`: where to write the campaign. Default: `<ws>\reports\campaign-<12 characters of the head sha>.json`.

Example output (the numbers are made up, the format is the tool's):

```
12 of 170 tests, 842.310 s (budget 900 s), model m-0012
  risk 0.912     31.200 s  test/adc/test_adc.c::test_dma_read
  risk 0.644      4.100 s  test/pwm/test_pwm.c::test_duty_cycle
  risk 0.071      0.050 s  test/unit/test_fixed.c::test_mul
  ...
written to C:\work\ws_motor\reports\campaign-3fa91c0d2e51.json
```

CI should run the listed tests and save the results (6.3). If the line says `model none: fixed score only`, there is no trained model yet; the ranking then comes from the code analysis and tags only.

`select` stores a record of its decision in `data\rounds\`. It does not change the catalog, the history or the model.

### 6.3 Results file

After CI has run the campaign, write what happened:

```json
{
  "commit": "full sha of the head (optional)",
  "full_run": false,
  "runs": [
    { "test": "test/pwm/test_pwm.c::test_duty_cycle", "outcome": "passed", "duration_s": 4.2 },
    { "test": "test/adc/test_adc.c::test_dma_read",   "outcome": "failed", "duration_s": 31.9 }
  ]
}
```

Set `"full_run": true` only if **all** tests ran. An example is `examples\results.example.json`. If you give `commit`, it must be the commit you pass to `update`.

### 6.4 After a merge: `tsel update`

```powershell
tsel update --ws C:\work\ws_motor --commit <merge-commit-sha> --results results.json
```

It updates the catalog (new tests are tagged), records the results and retrains the model. Example output:

```
3fa91c0d2e51: 12 runs recorded, model m-0013
```

- Without `--results` only the catalog and the state are updated.
- `--no-train` skips retraining (for example, train nightly instead with `tsel train`).
- If the commit is not on `main_branch`, the results are stored as *provisional*: they do not enter the history or the training. The output then says `(not on main: provisional)`.
- Run `update` for the commits of main in order. Results for an older commit than the last one analysed are recorded but do not move the catalog back.

### 6.5 Nightly or occasional full runs

If you run all tests regularly (for example nightly), record those results with `update --results` and `"full_run": true`. Full runs are the only way the tool sees failures it would have missed, and they feed the failure history.

### 6.6 `tsel evaluate`

Measures how well the tool would have done on old data. It trains on the older commits and tests on the newest.

```powershell
tsel evaluate --ws C:\work\ws_motor --history history.json
```

Options: `--simulated file.json` (made-up failing changes, used for training only), `--test-share 0.2` (share of newest commits held out), `--blocks N` (several consecutive held-out blocks), `--budget 20` (percent of the full-suite time), `--budgets 5,10,20,50` (budget sweep), `--out folder`. It writes `results.md` and `results.json` into `<ws>\reports\evaluation\` and does not change the workspace's runs or models.

## 7. Settings you may change

All in `workspace.toml`. A typo in a key name, or a value out of range, stops the tool with an error that names the file.

| Setting | Default | Meaning |
|---|---|---|
| `[campaign] target_share` | 0.05 | average mode (`select` without `--budget`): the average share of the full-suite time that the changes use. It holds over many changes, not for each one |
| `[campaign] window` | 100 | average mode: how many earlier rounds tune the threshold. Until 10 rounds exist, the budget of a change is `target_share` of its own suite time |
| `[campaign] cap_share` | 0 | average mode: one change may use at most this many times `target_share` (3 = three times). 0 = no cap, the plain average target. With a cap the average falls below the target |
| `[campaign] gate_risk` | 0.8 | a change that the tool judges to have no functional effect runs no tests, except those with risk at or above this. A second line of defence in case that judgment is wrong. Above 1 = never |
| `[campaign] theta_lo` | 0.001 | tests with risk below this are never chosen |
| `[campaign] theta_hi` | 0.8 | tests with risk at or above this are always chosen, even if they use up the budget. Must be between `theta_lo` and 1 |
| `[campaign] overhead_s` | 0.5 | seconds added to each test's duration **when ranking only** (start, setup, results). The budget and all printed times use real durations. 0 = off. Raise it if your tests have a big fixed cost; this favours fewer, longer tests less. It needs realistic test durations: on the example projects (tests of milliseconds) it hides the durations and the ranking becomes almost "risk only", so their workspaces set 0 |
| `[campaign] duration_stat` | `"median"` | how a test's duration is taken from its past runs: `median` or `mean` |
| `[campaign] default_duration_s` | 0 | duration for a test with no recorded run. 0 = median of the known tests |
| `[campaign] score`, `exponent`, `stretch`, `stretch_risk` | `linear`, 1, 0, 1 | how risk and time are weighed (`linear`, `duration_power`, `risk_power`, `hazard`) and whether very risky tests may go over the budget. Leave as is unless you know why. **[not verified]** that these keys are in the template: they are in the code but not in `workspace_template\workspace.toml` |
| `[modules] input_transform` | `"commit_log_zscore"` | pre-processing of the code-graph numbers before the model sees them. `"none"` switches it off. **After changing it, run `tsel train`.** |
| `[modules] features` | `["history", "static_graph", "relevance", "change_scope"]` | input groups. Remove one to switch it off |
| `[modules] tagger` | `"llm_tagger"` | `"none"` works without the language model (no tags, so no relevance score) |
| `[risk] min_failures` | 10 | failures needed in the stored history before the trained model is used instead of the starting score |
| `[risk] min_runs` | 1 | a test with fewer recorded runs than this skips the model |
| `[risk] simulated` | `""` | file of made-up failing changes for training; empty = none |
| `[llm] url` | `http://127.0.0.1:8080` | where the model server is |
| `[llm] timeout_s` | 600 | longest wait for one model answer |
| `[snapshots] keep` | 100 | how many runs keep their step-by-step files (section 8). 0 = off |
| `[store] path` | `"data"` | where all stored data is |

Do not change the `[modules]` names other than the ones above, unless you are told to.

**Budget.** A fixed budget is not a setting. The default is the average mode (`target_share`); for a fixed number of seconds give `--budget` with `select`.

## 8. Files the tool writes

Inside the workspace folder:

| Path | What it is | Edit? |
|---|---|---|
| `workspace.toml` | settings | yes |
| `data\catalog\tags.yaml` | tag list | yes |
| `data\catalog\tests.yaml` | test catalog with tags | yes, carefully (section 5) |
| `data\test_runs.jsonl` | every recorded test result, one line each | no |
| `data\rounds\<commit>.json` | what the tool decided and saw for one commit | no |
| `data\models\` | trained models, one file per version | no |
| `data\state.json` | the last analysed commit and the current model version | no |
| `data\cache\` | stored analysis and model answers | safe to delete; the next run is slower |
| `reports\campaign-<sha>.json` | campaign written by `select` | read only |
| `reports\evaluation\results.md` | tables written by `evaluate` | read only |
| `intermediates\<time>-<command>\` | one JSON file per processing step of a run, plus `run.json` with status and error. The newest `keep` runs are kept | read to find out why a result looks odd; safe to delete |

Back up `data\` (except `cache\`) if the history matters to you.

## 9. Reading a campaign

`reports\campaign-<sha>.json`:

```json
{
  "commit": "full sha of the head",
  "budget_s": 900.0,
  "recall": false,
  "model_version": "m-0012",
  "tests": [
    { "test": "test/adc/test_adc.c::test_dma_read", "risk": 0.912, "duration_s": 31.2, "efficiency": 1.4 }
  ]
}
```

- `tests` is the list to run, **in the order to run it**: the most worthwhile first (risk per second of test time, see `overhead_s`).
- `risk` is the estimated chance, 0 to 1, that the test fails on this change. Treat it as a ranking and a rough chance, not a promise.
- `duration_s` is the test's usual run time from past results.
- `efficiency` is the number the order is based on; compare it between tests, not between runs.
- `model_version` is null when there is no model yet.
- `recall: true` means the file is only a prediction.
- An **empty list** means the tool found no reason to run any test: no code entity changed, or the change was judged to have no functional effect (comments, formatting), or all risks are below `theta_lo`. For a change judged to have no functional effect the list is not always empty: tests with risk at or above `gate_risk` still run. Your CI's own always-run smoke tests are not the tool's business.
- In the average mode the time of a single change is not limited; it follows from the risks. The cap (`cap_share`) can limit it.
- With `--budget`, the total time of the list stays within the budget, except tests with risk at or above `theta_hi`, which are always included. If these alone exceed the budget, the list is longer than the budget. The first line of `select`'s output shows the total.

## 10. Troubleshooting

**`no answer (...); is the model server running (tsel llm start)?`**
The model server is not running, or `[llm] url` does not match. Start it with `tsel llm start` (section 3) and run the command again. Check with `tsel llm status`.

**`... not found; run scripts/setup.py first`**
llama.cpp or the model was never installed. Run `scripts\setup.cmd`.

**The model runs on the CPU although there is a GPU.**
Without the CUDA build or without `nvidia-smi` on PATH the server uses the CPU. Run `scripts\setup.cmd --gpu`, then `tsel llm stop` and `tsel llm start`.

**`select` says `model none: fixed score only`**
No model is trained. Either there are no recorded results yet (import them, or run `update` for some merged commits) or `train` has not been run. Check `data\test_runs.jsonl` is not empty, then `tsel train`. Even with a model, tests with no history, and all tests while there are fewer than `min_failures` recorded failures, are ranked by the fixed score.

**`no model: no round has results yet`** (from `train`)
There is nothing to learn from. Record results first (`tsel import`, or `tsel update --results`).

**`the model m-... of the state is not in the store; run tsel train`**
The model file is missing from `data\models\` (deleted or not copied). Run `tsel train`.

**Stale model.** The model only learns when you run `update` (with results) or `train`. If you changed `input_transform`, `features`, the tag list or the history variant, or edited many tags by hand, run `tsel train`. If the code changed a lot since the last `update`, update the missed merges in order.

**`replay needs a workspace without runs`**
`replay` writes the history itself. Use a fresh workspace (`init` again, new folder) or delete `data\test_runs.jsonl`, `data\rounds\`, `data\models\` and reset `data\state.json` **[not verified]** that deleting these is enough; a new workspace is safer.

**`... holds results of X, not of Y`**
The `commit` inside your results file is not the commit you passed to `update --commit`. Fix one of them.

**`... needs a duration above 0`**
A chosen test has no recorded duration and `default_duration_s` is 0 with no known durations to take the median from. Import some results with `duration_s`, or set `default_duration_s` to a small number such as 1.

**`... is inside a repository, give its top folder`** (from `init` or any command)
`--repo` / `repo` must be the top folder of the git repository, not a subfolder.

**`[campaign] needs 0 <= theta_lo <= theta_hi <= 1`** and similar
A setting is out of range. The message names the key.

**Slow first run.**
The first `add-tests` or `replay` analyses all files and asks the model about every test. This is stored in `data\cache\`, so later runs only handle what changed. On the CPU one model call takes about a minute; use the GPU (section 3). Do not delete `data\cache\` unless you must.

**Something looks wrong and you do not know why.**
Open the newest folder in `<ws>\intermediates\`. `run.json` shows the status and the error; the numbered files show what each step produced, in order.

**Exit codes.** 0 = success. 1 = the tool stopped with an error; the message starts with `tsel:` on the error output. 2 = wrong command-line arguments (the usage text is printed). **[not verified]** that no other code is used; this is from reading the command-line code, not from running it.

## 11. Command summary

```
tsel init      --ws <dir> --repo <git folder>
tsel add-tests --ws <dir> [--commit <sha>]
tsel import    --ws <dir> --history <history.json>
tsel train     --ws <dir>
tsel select    --ws <dir> --base <commit> --head <commit> [--budget <seconds>] [--recall] [--out <file>]
tsel update    --ws <dir> --commit <sha> [--results <results.json>] [--no-train]
tsel replay    --ws <dir> --history <history.json> [--budget <seconds>] [--warmup N] [--train-every N]
tsel llm       start|stop|status [--port N] [--cpu] [--foreground] [--dry-run]
tsel evaluate  --ws <dir> --history <history.json> [--simulated <file>] [--test-share 0.2] [--blocks N]
               [--budget <percent>] [--budgets 5,10,20,50] [--out <folder>]
```

`--ws` is required by every command but `llm`, and goes after the command name.
