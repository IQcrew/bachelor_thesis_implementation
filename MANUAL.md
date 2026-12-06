# tsel: user manual

`tsel` takes a code change in a C project (two git commits) and lists the tests to run, most worthwhile first. **It does not run tests.** You (or CI) run them and give the results back. How it works inside: [README.md](README.md).

All commands are PowerShell, run in the tool's folder (the one with `tsel.cmd`). `.\tsel.cmd` and `scripts\setup.cmd` are batch files: no change of the script execution policy is needed. Replace the paths in `$ws` and `$repo`.

## Rules for an AI agent or script

- Run commands from the tool's folder; `--ws` goes after the command name.
- Exit code 0 = success. 1 = failure, the message on stderr starts with `tsel:`. 2 = wrong arguments.
- Read the campaign from the JSON file, not from the printed text.
- Run the listed tests yourself, in the listed order.
- Commits must exist in the repository; uncommitted changes are not seen.
- An empty test list is a valid answer, not an error ([why](#7-reading-a-campaign)).
- After changing the tool, run `.\smoke.cmd` ([section 11](#11-quick-check-after-a-change-to-the-tool)): about 2 minutes, every line must say `OK`.
- Never start a second model server; `llm start` is safe to repeat.
- Do not edit anything in `data\` except `data\catalog\`. Do not run `replay` on a workspace in use.

## 1. Quick start

Once per computer (needs Windows 10/11 64-bit, `git` on PATH, about 6 GB of disk, internet):

```powershell
scripts\setup.cmd
```
```powershell
.\tsel.cmd llm start
```

Once per project:

```powershell
$ws = "C:\work\ws_motor"; $repo = "C:\work\motor_control"
```
```powershell
.\tsel.cmd init --ws $ws --repo $repo
```

Edit `$ws\workspace.toml`: `sources`, `tests` and `main_branch` ([section 3](#3-set-up-a-workspace)). Then:

```powershell
.\tsel.cmd add-tests --ws $ws
```

For every change (with the branch of the change checked out and committed):

```powershell
.\tsel.cmd select --ws $ws --base (git -C $repo merge-base main HEAD) --head (git -C $repo rev-parse HEAD) --budget 600 --out "$ws\campaign.json"
```
```powershell
(Get-Content "$ws\campaign.json" | ConvertFrom-Json).tests.test
```

`--budget` is seconds of test time. This works without any test history. To make it learn, record results ([section 4](#4-daily-use)).

## 2. Installation

`scripts\setup.cmd` installs everything inside the tool's folder: Python packages (`.venv\`), llama.cpp and the model Qwen3.5 4B (2.7 GB, `llm\`). No admin rights, nothing system-wide. It uses Python 3.12 or newer if present, else downloads one into the folder. Safe to run again.

| Option | Effect |
|---|---|
| `--dry-run` | only show what would be done and which files are needed |
| `--cpu` / `--gpu` | force CPU-only / CUDA build (default: CUDA if `nvidia-smi` exists) |
| `--no-llm` | Python packages only |
| `--offline <folder>` | take files from the folder instead of the internet |

For `--offline` (Python 3.12+ required): put the llama.cpp zips and the model there (`--dry-run` prints their addresses) and a subfolder `wheels\`, made on a computer with internet and the same Python version:

```powershell
python -m pip download -d wheels pyyaml==6.0.3 numpy==2.5.5 scikit-learn==1.9.1 xgboost==3.4.1 "uv_build>=0.13,<0.14"
```

Check:

```powershell
.\tsel.cmd --help
```

After moving the folder, delete `.venv\` and run setup again. Linux: only the Python part works so far.

### Model server

The language model labels code with tags. Start it once; all workspaces share it.

```powershell
.\tsel.cmd llm start
```
```powershell
.\tsel.cmd llm status
```
```powershell
.\tsel.cmd llm stop
```

- Address `http://127.0.0.1:8080`, log `llm\server.log`. GPU if available (about 3.5 GB GPU memory), else CPU. One call takes seconds on a GPU, about a minute on a CPU.
- `status` exits 0 only when the server answers. `stop` stops only a server that `start` started.
- `start` options: `--cpu`, `--foreground`, `--dry-run`, `--port 8090` (then set `[llm] url` to match).

| Needs the server | Does not |
|---|---|
| `add-tests`, `select`, `update`, `replay`, `evaluate` (answers already cached are reused) | `init`, `import`, `train` |

### Without the model (faster)

In `workspace.toml`:

```toml
[llm]
enabled = false
```

- No server, no tags, no `tags.yaml` needed. `scripts\setup.cmd --no-llm` is enough.
- Works for the fixed score and for the trained model. The model uses only the columns that need no tags (static graph, history, change scope); the fixed score uses the static part alone.
- The shipped default model reads tag columns, so it is off: until your own model exists (`min_failures` failures), the fixed score ranks all tests.
- **One mode per workspace.** Set it before the first `add-tests`. Changing it later makes `select`, `update` and `train` stop with `tsel:` and a message; use a new workspace (`init`, then `import` the history again).

## 3. Set up a workspace

A workspace is a folder holding the settings and all data of one project.

```powershell
.\tsel.cmd init --ws $ws --repo $repo
```

`$repo` must be the top folder of the git repository. `init` refuses an existing `workspace.toml`.

In `$ws\workspace.toml`, `[project]` (patterns relative to the repository; `**` = any folders; case-sensitive; always `/`):

```toml
sources = ["src/**/*.c", "include/**/*.h"]   # replace CHANGE_ME
tests   = ["test/**/test_*.c"]               # replace CHANGE_ME
main_branch = "main"                          # your main branch
test_run_macros = ["RUN_TEST", "T_RUN"]       # macros that run a test case
isr_patterns = ["*_IRQHandler"]               # interrupt handler names
```

A test is one test function, id `<test file>::<name>`. Unity, ZTEST, CUnit, Check, CMocka, Criterion and your `test_run_macros` are recognised. For plain functions add:

```toml
test_frameworks = ["auto", "plain"]
plain_test_pattern = "test_*"
```

### Tags (before the first `add-tests`)

Skip this section and the next tag notes with `[llm] enabled = false`.

`$ws\data\catalog\tags.yaml` lists the features of your project; the model only picks from it. The template has a general embedded C list.

```yaml
tags:
  - name: timer
    description: timers, counters, PWM and delays
```

- Name features and areas of the code. No test levels, build or kinds of change.
- Optional for larger lists: `group:` (area name) and `category:` (`general`, `area`, `object`, `platform`) on every tag make the model choose in steps.
- Changing the list does not re-tag existing tests. To re-tag all, delete `data\catalog\tests.yaml` and run `add-tests` (hand-set tags are lost).

### Test catalog

```powershell
.\tsel.cmd add-tests --ws $ws
```

Finds the tests at the tip of `main_branch` (or `--commit <sha>`), tags each (one or two model calls per test) and writes `data\catalog\tests.yaml`. Prints e.g. `170 active tests (170 new or changed, 0 now inactive)`. **`0 active tests` means `tests` or the test macros are wrong.**

In `tests.yaml`:

- Check a sample of `tags`; wrong tags give wrong rankings.
- To fix tags: edit `tags` and set `tagged_by: person` (then never overwritten).
- `slight:` lists those of `tags` that apply only slightly.
- `suggested_tags` are the model's proposals for missing tags. To accept one, add it to `tags.yaml` and to the test's `tags`.
- Do not delete entries; removed tests get `active: false`.

## 4. Daily use

1. `select` → list of tests.
2. CI runs them and writes a results file.
3. After the merge, `update` records results and retrains.

### 4.1 `select`

```powershell
.\tsel.cmd select --ws $ws --base (git -C $repo merge-base main my-branch) --head (git -C $repo rev-parse my-branch)
```

| Option | Meaning |
|---|---|
| `--base`, `--head` | required; any git name or sha. The diff is taken from `base` to `head` directly, so use the merge base for a branch |
| `--budget <seconds>` | fixed time limit for this change |
| no `--budget` | average mode: over many changes use `[campaign] target_share` (5 %) of the full suite time; single changes get more or less |
| `--out <file>` | default `$ws\reports\campaign-<12 characters of head>.json` |
| `--recall` | prediction only (all tests run anyway) |

**New workspace or small test suite:** until 10 earlier rounds exist (made by `select` or `replay`), average mode allows only 5 % of this change's suite time, which may select nothing. Use `--budget` then.

Output:

```
12 of 170 tests, 842.310 s (budget 900 s), model 0003
  risk 0.912     31.200 s  test/adc/test_adc.c::test_dma_read
  risk 0.644      4.100 s  test/pwm/test_pwm.c::test_duty_cycle
written to C:\work\ws_motor\reports\campaign-3fa91c0d2e51.json
```

`model default` = the shipped model (your workspace has no own model yet, or fewer than 10 recorded failures). `model none: fixed score only` = no model at all.

### 4.2 Results file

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

- `outcome`: `passed` or `failed`. `duration_s` may be left out.
- `full_run: true` only if **all** tests ran.
- If `commit` is given it must equal `--commit` of `update`.
- Only tests that ran get a line.

### 4.3 `update`

```powershell
.\tsel.cmd update --ws $ws --commit <merged-sha> --results results.json
```

Prints e.g. `3fa91c0d2e51: 12 runs recorded, model 0004`.

- Run it for commits of main, in order.
- `--no-train` skips training (train nightly with `train`). Without `--results` only the catalog is updated.
- A commit not on `main_branch`: results are kept as *provisional* and used for nothing; the output says `(not on main: provisional)`.
- The tool treats results as "chosen by the tool" (not counted as history) only if `--commit` equals the `--head` of an earlier non-recall `select`.
- Do not run `update` twice with the same results: they are stored twice.

### 4.4 Full runs (important)

Run all tests regularly (e.g. nightly on main) and record them with `update` and `"full_run": true`. Without them the failure history gets little new data and missed failures stay unseen.

### 4.5 Exploration slice (optional)

If only the tool's campaigns run, tests it never chooses never get a result. Set `explore_share` in `[campaign]` (0.01 to 0.05; default 0 = off) and `select` also prints random tests it did not choose (`explore` lines, and `exploration` in the campaign file). **Run them with the campaign** and record their results as usual with `update`. The model learns from them with extra weight, and `tsel exploration --ws <dir>` shows the estimated recall of your campaigns.

## 5. Learning from old results

History file:

```json
{
  "commits": [
    { "sha": "<full commit id>", "date": "2025-03-14T10:22:00Z", "full_run": true,
      "runs": [ { "test": "test/pwm/test_pwm.c::test_duty_cycle", "outcome": "passed", "duration_s": 12.4 } ] }
  ]
}
```

`date` needs a time zone.

**A. Replay (gives a trained model).** Needs a workspace with no recorded results, set up as in section 3.

```powershell
.\tsel.cmd replay --ws $ws --history history.json --warmup 20
```

- Goes through main oldest first: predicts each commit that has results, then records them and trains.
- `--warmup N`: do not predict the first N commits. `--train-every N`: train less often (faster). `--budget <s>` as in `select`.
- Slow: hours for hundreds of commits (analysis and model calls).
- Prints per commit `37/400 3fa91c0d2e runs 170 model 0012`.

**B. Import only (fast, no model server).**

```powershell
.\tsel.cmd import --ws $ws --history history.json
```

Stores results: failure history and durations become known. It does **not** create training data, so `train` right after prints `no model: no round has results yet`. The own model is trained from commits later recorded with `update` or seen by `select`.

## 6. Other commands

### `train`

```powershell
.\tsel.cmd train --ws $ws
```

Refits on everything recorded. Needed after changing `input_transform`, `features`, `risk` or the history variant.

### `evaluate`: how good would it have been?

```powershell
.\tsel.cmd evaluate --ws $ws --history history.json --blocks 5 --test-share 0.5
```

Trains on older commits, measures on newer ones, writes `results.md` and `results.json` into `$ws\reports\evaluation\`. Runs and models of the workspace are not changed. Takes long.

| Option | Default | Meaning |
|---|---|---|
| `--test-share` | 0.2 | share of newest commits held out |
| `--blocks` | 1 | consecutive held-out blocks, each with its own model |
| `--budget` | 20 | percent of full-suite time for the comparison tables |
| `--budgets` | 5,10,20,50 | percents of the budget sweep |
| `--simulated` | - | simulated failing changes, training only |
| `--out` | `reports\evaluation` | report folder |

## 7. Reading a campaign

```json
{
  "commit": "full sha of the head",
  "budget_s": 900.0,
  "recall": false,
  "model_version": "0003",
  "tests": [
    { "test": "test/adc/test_adc.c::test_dma_read", "risk": 0.912, "duration_s": 31.2, "efficiency": 0.029 }
  ]
}
```

Entries also carry `schema_version`. With `explore_share` above 0 the file also holds `exploration` (`probability`, `seed`, `tests`): the extra tests to run with the campaign ([4.5](#45-exploration-slice-optional)).

| Field | Meaning |
|---|---|
| `tests` | run these, **in this order** |
| `risk` | estimated chance 0-1 that the test fails; a ranking and rough chance |
| `duration_s` | usual duration from past results (1 s if nothing is known) |
| `efficiency` | ranking number, risk per second |
| `budget_s` | `null` in average mode |
| `model_version` | `"default"`, a number, or `null` (fixed score only) |

- **Empty list:** only comments or formatting changed, or all risks are below `theta_lo`, or nothing fits the budget.
- Tests with risk ≥ `theta_hi` (0.8) are always listed, even beyond the budget.
- Tests your CI must always run (smoke tests) are not the tool's business.

## 8. Settings

In `workspace.toml`. A wrong key or value stops the tool with a message naming it. All settings: [README](README.md#settings-workspacetoml).

| Setting | Default | Change it when |
|---|---|---|
| `[campaign] target_share` | 0.05 | average mode should use more or less time |
| `[campaign] cap_share` | 0 | no single change may take more than N × the target |
| `[campaign] theta_lo` | 0.001 | lower = more tests may be chosen |
| `[campaign] theta_hi` | 0.8 | lower = more tests run regardless of budget |
| `[campaign] overhead_s` | 0.5 | seconds per test for start and setup, used in ranking only; **set 0 if tests take milliseconds** |
| `[campaign] gate_risk` | 0.8 | threshold for running tests although the change looks non-functional; above 1 = never |
| `[campaign] explore_share` | 0 | extra time for random unchosen tests, as a share of the budget ([4.5](#45-exploration-slice-optional)); 0 = off |
| `[campaign] default_duration_s` | 0 | duration of tests never run (0 = median of known) |
| `[llm] enabled` | `true` | `false` = no language model at all, faster ([section 2](#without-the-model-faster)); fix before the first `add-tests` |
| `[modules] tagger` | `llm_tagger` | leave it; `none` only drops the tags, use `[llm] enabled` instead |
| `[modules] features` | `history`, `static_graph`, `relevance`, `change_scope` | switch an input group off, or add an opt-in one (`executed`, `change_labels`, `change_shape`, `test_side`, [README](README.md#opt-in-input-groups)); then run `train` |
| `[risk] min_failures` | 10 | failures needed before your own model replaces the shipped one |
| `[risk] default_model` | `builtin` | `""` = no shipped model |
| `[relevance] formula` | `cooccurrence` | `cosine` = tag overlap of the change and the test; `coverage` = share of the change's tags a test has; the default `cooccurrence` = how often the change's tags went with failures of the test's tags in the earlier runs (cosine until 30 such failures; needs the language model; see README). Change it only in a new workspace |
| `[llm] url`, `timeout_s` | port 8080, 600 | server elsewhere or slow |
| `[snapshots] keep` | 100 | runs whose step files are kept; 0 = off |
| `[store] path` | `data` | keep data elsewhere |

## 9. Files in a workspace

| Path | Content | Edit? |
|---|---|---|
| `workspace.toml` | settings | yes |
| `data\catalog\tags.yaml`, `tests.yaml` | tags, test catalog | yes |
| `data\test_runs.jsonl` | every recorded result | no |
| `data\rounds\`, `data\models\`, `data\state.json` | decisions, models, pointer | no |
| `data\cache\` | analysis and model answers | may delete (next run slower) |
| `coverage.json` | optional input of the `executed` group: `{commit: {test id: 0 or 1}}` | yes |
| `reports\` | campaigns, evaluation | read |
| `intermediates\<time>-<command>\` | one JSON file per processing step, `run.json` with status and error | read to debug; may delete |

Back up `data\` (without `cache\`).

## 10. Troubleshooting

| Message or symptom | Do |
|---|---|
| `no answer (...); is the model server running (tsel llm start)?` | `.\tsel.cmd llm start`; check `[llm] url`; or work without it: `[llm] enabled = false` in a new workspace |
| `[llm] enabled is ..., but this workspace was used with ...` | the mode was changed; set it back, or use a new workspace |
| `... not found; run scripts/setup.py first` | `scripts\setup.cmd` |
| model runs on CPU despite a GPU | `scripts\setup.cmd --gpu`, then `llm stop`, `llm start` |
| `0 active tests` | fix `tests`, `test_run_macros`, `test_frameworks` |
| `... is inside a repository, give its top folder` | set `repo` to the top folder |
| `git rev-parse ... Needed a single revision` | the commit or branch does not exist in `repo` |
| `0 of N tests` | see section 7; try `--budget` |
| `no model: no round has results yet` | nothing to learn from yet; `replay`, or `update --results` |
| `the model ... is not in the store; run tsel train` | `.\tsel.cmd train --ws $ws` |
| `replay needs a workspace without runs` | `init` a new workspace |
| `... holds results of X, not of Y` | `commit` in the results file differs from `--commit` |
| `... exists already` (from `init`) | the workspace is set up; keep using it |
| result looks odd | open the newest folder in `intermediates\`; the numbered files show each step |

## 11. Quick check after a change to the tool

```powershell
.\smoke.cmd
```

About 2 minutes, no model server, no network, nothing outside a temp folder. One line `OK` or `FAIL name (seconds)` per check (a failing one is followed by the reason), then a summary; exit code 0 = all passed, 1 = a failure. `--fast` skips the slowest, `--only cli/select*` runs checks by name, `--list` names them all. It checks that the tool works, not how well. The unit tests are separate (README, "Setup"); `examples/smoke/README.md` lists what is covered.

## 12. All commands

```
tsel init      --ws <dir> --repo <git folder>
tsel add-tests --ws <dir> [--commit <sha>]
tsel select    --ws <dir> --base <commit> --head <commit> [--budget <s>] [--recall] [--out <file>]
tsel update    --ws <dir> --commit <sha> [--results <file>] [--no-train]
tsel train     --ws <dir>
tsel exploration --ws <dir>
tsel import    --ws <dir> --history <file>
tsel replay    --ws <dir> --history <file> [--budget <s>] [--warmup N] [--train-every N]
tsel evaluate  --ws <dir> --history <file> [--simulated <file>] [--test-share 0.2] [--blocks 1]
               [--budget 20] [--budgets 5,10,20,50] [--out <dir>]
tsel llm       start|stop|status [--port N] [--cpu] [--foreground] [--dry-run]
```

Here `tsel` means `.\tsel.cmd`.
