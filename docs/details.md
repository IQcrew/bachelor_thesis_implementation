# Details

Reference for the [README](../README.md): scope, terms, formats, settings, commands, inputs and evaluation.

## Scope of the prototype

In scope:

- Windows command-line tool working on a workspace folder. Runs offline on an ordinary computer.
- Own static analysis of raw C sources, before preprocessing, over the union of all build configurations, without build flags. Kythe and Joern are not used (see the thesis, "Why an own analysis").
- Test-to-code mapping built statically by parsing the test code. No test has to run and no coverage is measured.
- XGBoost risk model per workspace, continued from a shared base model. Logistic regression as a comparison.
- Local language model (Qwen) by default, Claude or Gemini through the same interface.
- Replay training on recorded history, which is also the evaluation.

Out of scope:

- Flaky tests. They are assumed found and excluded before the history reaches the tool.
- Changes to build files (Makefile, CMake, Bazel).
- Converting CI records into the history JSON. A small script per CI system; the tool assumes the JSON exists.
- The adaptive campaign mode (average time near `B` with a moving `lambda`). Future work.
- Running the tests. The tool chooses them; the CI pipeline runs them and gives the results back.

## Terms

| Term | Meaning |
|---|---|
| workspace | A folder for one project (component): settings, tags, history, caches and model. |
| test run | One execution of one test on one change: change, test, date, outcome (passed / failed), duration. Training data. |
| round | What the tool did for one change: changed entities, tags, inputs, risks, model version, thresholds, campaign. Explains a past decision. |
| entity | A named piece of C code: function, macro, global variable, register, interrupt handler. |
| tag | A name of a feature or area of the project (a driver, a protocol). Each workspace has a fixed tag set. |
| base model | XGBoost model trained on the history of many components, using only inputs that mean the same in every project. |
| campaign | The chosen tests for a change, in run order. |
| `B` | Time budget for one call, in seconds. Given on the command line, not stored in the workspace. |
| `theta_lo`, `theta_hi` | Lower and upper risk thresholds, workspace settings. |

## Workspace

One workspace per project (component). It is a plain folder:

```
ws_motor_control/
├── workspace.toml          settings (see below)
├── tags.yaml               fixed tag set: name and one-line description per tag; drafted by the LLM, checked by a person
├── data/
│   ├── test_runs.jsonl     one line per test run: commit, test, date, outcome, duration_s, source (imported | recorded)
│   ├── tests.jsonl         known tests: id, file, test case name, first seen commit, tags
│   └── rounds/
│       └── <commit>.json   one round per change: changed entities, tags, inputs, risks, mode, model version, thresholds, campaign
├── cache/
│   ├── parse/<hash>.json   parse result per source file content hash
│   ├── graph/<commit>.json entity graph and test map for a commit
│   └── llm/<hash>.json     language model answers, keyed by the hash of the prompt input
├── models/
│   ├── current.ubj         workspace XGBoost model in use
│   ├── current.meta.json   version, base model it started from, last trained commit, input groups, feature list
│   └── archive/            older versions, so an old round can be explained with the model it used
└── reports/                evaluation output: CSV, plots, logs of replay runs
```

`workspace.toml` example:

```toml
[project]
repo = "C:/work/motor_control"           # git repository of the project
sources = ["src/**/*.c", "src/**/*.h"]   # files given to the static analysis
tests = ["test/**/*.c"]                  # test files, parsed for test cases

[inputs]
history = true
static = true
llm = false                               # optional extra

[llm]
backend = "local"                         # none | local (llama-server in llm\) | api
url = "http://127.0.0.1:8080"

[model]
kind = "xgboost"                          # xgboost | logreg
base = "C:/work/tsel_base/base.ubj"       # shared base model, empty = start from scratch
min_failures = 0                          # failures needed before the model replaces the fixed score; set during evaluation

[campaign]
theta_lo = 0.01
theta_hi = 0.8
cap_s = 0                                 # optional cap on step 2, 0 = off
```

The workspace is the only state. Everything the tool learns is in it, and every command reads and writes only it and the repository. Deleting `cache/` is always safe; it is rebuilt. `data/` is the source of truth. `models/` can be rebuilt from `data/` by training or replay.

## Commands

```
tsel init     --ws <dir> --repo <path>                    create a workspace
tsel tags     --ws <dir>                                  draft tags.yaml with the LLM for review
tsel import   --ws <dir> --history history.json           store old results as test runs (no rounds yet)
tsel index    --ws <dir> --commit <sha>                   static analysis of one commit (normally called by others)
tsel add-tests --ws <dir> --commit <sha>                  register and tag new tests
tsel select   --ws <dir> --base <sha> --head <sha> --budget 900   choose tests for a change
tsel record   --ws <dir> --commit <sha> --results results.json    store outcomes of the campaign that ran
tsel train    --ws <dir>                                  retrain the model, for example nightly
tsel replay   --ws <dir> [--from-base] [--evaluate]       replay imported history oldest -> newest
tsel base     --ws <dir> --ws <dir> ... --out base.ubj    train the shared base model
tsel evaluate --ws <dir> --budgets 5:50                   80/20 split, budget sweep, baselines, ablation
```

`select` prints the campaign and writes it as JSON, so a CI job can read it.

## Algorithms

**Static analysis.** The parser reads each source and test file as it is, without the preprocessor. Code inside every `#if` / `#ifdef` branch is kept, so the graph covers the union of all configurations. From the syntax tree it collects entities and their kinds, and edges: function calls, uses of globals, macro uses by name, register accesses. Interrupt handlers are recognised by name pattern or vector table. Function pointers are linked where the assignment is visible, otherwise left out; the history corrects the gaps. Each test case is parsed the same way and linked to the entities it uses. The reverse index answers "which tests use this entity".

**Changed entities.** Lines changed by the diff are mapped to the entities that contain them, in both the old and the new version (so removed and renamed entities count). If no entity changed, the change has no functional effect for the analysis.

**Tags.** The language model gets the diff and returns tags from the fixed set, or "no functional change". New tests are tagged once, when first seen. Answers are cached by input hash, so a repeated call costs nothing.

**Inputs.** For each test:
- history: computed from test runs strictly older than the change; missing values stay missing (XGBoost handles them);
- graph: shortest path from a changed entity to the test, number of distinct paths, size of the reachable graph, largest fan-out on the path, each as min, median and max over the changed entities;
- tags: overlap between change tags and test tags;
- fixed score: a hand-set formula from the graph features and tag overlap.
Only inputs that mean the same in every project go to the base model: no test names, no file ids.

**Risk.** While the workspace history holds fewer than `min_failures` failures, `r(t)` is the fixed score. After that, the XGBoost model predicts `r(t)`, with the fixed score as one of its inputs.

**Campaign builder.**
1. No functional change (no changed entity and, if the LLM is on, tagged as no functional change): empty campaign.
2. Likely failures: every test with `r >= theta_hi`, whatever the time.
3. Best within budget: of tests with `r >= theta_lo`, take by decreasing `r/d` until `B` is used; compare with the single most valuable test that fits and keep the better.

Campaign = union of 2 and 3, run in decreasing `r/d`. If every risk is below `theta_lo`, no test runs. Smoke tests that must always run belong to the CI pipeline, not here.

**Record.** Outcomes of tests that ran become test runs with `source = recorded`. Tests that did not run get no row; "not run" says nothing about failure.

**Train.** The workspace model continues from the base model on all stored test runs. Run periodically, for example nightly. At pull-request time the model only predicts.

## History JSON

```json
{
  "commits": [
    {
      "sha": "a1b2c3d",
      "parent": "9f8e7d6",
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

`full_run` marks runs of all tests (for example nightly), the only ones that show what every test would have done.

## Evaluation

`tsel evaluate` adds what the replay does not:

- chronological split: train on the oldest 80 % of commits, test on the newest 20 %;
- budget sweep: the same mean time per change for every method, over 5 to 50 % of the full-suite time, giving a curve;
- baselines: random, failure rate, most recent failure, shortest first, static analysis alone; running all tests as the reference;
- ablation: input groups switched on and off;
- base model: each workspace replayed from scratch and from a base model trained without that component, recall compared, mainly early in the history;
- measures: failures caught and missed, change recall, test recall, precision, F1, mean and max time per change, APFDc, time the tool itself takes.
