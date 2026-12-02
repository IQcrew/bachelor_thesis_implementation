# Choosing Tests under a Time Limit: prototype

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU).
For a code change in a C project, it estimates how likely each test is to fail and picks the tests that fit a time budget `B`.
It runs offline on Windows, as a command-line tool on a workspace folder.

This README is the plan. File and command names are a proposal.

## Main requirement: modularity

Every part will be replaced or upgraded later: the static analysis, the language model, the risk model, the storage. So:

1. The tool is a set of **modules**. Each module does one job behind a small **interface** (a Python `Protocol` in `ports/`).
2. Modules exchange only **plain data** (`types.py`: dataclasses that can be saved as JSON). No tool-specific object (a tree-sitter node, an XGBoost booster, an HTTP response) ever crosses an interface.
3. **Pipelines** are written only against interfaces, never against an implementation.
4. The implementation of each interface is chosen **by name in `workspace.toml`**. Replacing one means: a new file in `modules/`, one line in the registry, one line in the settings. Nothing else changes.
5. Every interface has a **contract test** that runs against every implementation of it, so a new one is checked the same way as the old one.
6. Each round records the name and version of every module it used, so an old decision can be explained.

## Modules and interfaces

| Interface | Job | In → Out | First implementation | Could be replaced by |
|---|---|---|---|---|
| `VersionControl` | commits, diffs, files at a commit | commit range → `Diff`, `SourceTree` | `git_cli` | libgit2, Perforce |
| `CodeAnalyzer` | understand the C code and the tests | `SourceTree` → `CodeIndex` (entities, edges, test map); two indexes + `Diff` → changed entities | `c_tree_sitter` (own, raw C, all `#ifdef` branches) | clang-based, ctags, other language |
| `Tagger` | tags from a fixed set | `Diff` or test source + tag set → tags, "no functional change" flag; sources → draft tag set | `local_llama` (Qwen) | Claude / Gemini API, rules, `none` |
| `FeatureProvider` | one input group for the model | change context + tests + history → columns | `history`, `static_graph`, `tags` | any new input group |
| `RiskModel` | risk `r(t)` in [0,1] per test | feature rows → risks; `train` / `predict` on an opaque model blob | `xgboost` (+ `fixed_score`, `switching`) | logistic regression, LightGBM, neural net |
| `CampaignBuilder` | choose tests for the budget | risks, durations, `B`, thresholds → ordered `Campaign` | `threshold_budget` | adaptive-lambda variant |
| `Store` | persist everything | runs, test catalog, tag set, rounds, models, caches | `json_files` | SQLite, shared database |
| `HistorySource` | read old results | commit → its recorded test runs | `history_json` | CI-specific readers |

The interfaces, in short (`ports/`):

```python
class VersionControl(Protocol):
    def commits(self, rev_range: str) -> Iterable[CommitInfo]: ...
    def diff(self, base: str, head: str) -> Diff: ...
    def source_tree(self, commit: str) -> SourceTree: ...

class CodeAnalyzer(Protocol):
    def index(self, tree: SourceTree) -> CodeIndex: ...
    def changed_entities(self, before: CodeIndex, after: CodeIndex, diff: Diff) -> list[Entity]: ...

class Tagger(Protocol):
    def tag_change(self, diff: Diff, tagset: TagSet) -> ChangeTags: ...
    def tag_test(self, test: TestCase, tagset: TagSet) -> list[str]: ...
    def draft_tagset(self, sources: list[SourceFile]) -> TagSet: ...

class FeatureProvider(Protocol):
    name: str
    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable: ...

class RiskModel(Protocol):   # stateless; only the model itself reads the bytes
    def train(self, rows: FeatureTable, labels: list[bool], base: bytes | None = None) -> bytes: ...
    def predict(self, model: bytes, rows: FeatureTable) -> dict[TestId, float]: ...

class CampaignBuilder(Protocol):
    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign: ...

class Store(Protocol):
    def test_runs(self, before: datetime | None = None,
                  test: TestId | None = None) -> list[TestRun]: ...   # point-in-time; one test or all
    def add_test_runs(self, runs: list[TestRun]) -> None: ...
    def tests(self) -> list[TestCase]: ...   # the test catalog
    def put_test(self, test: TestCase) -> None: ...
    def tagset(self) -> TagSet: ...
    def put_tagset(self, tagset: TagSet) -> None: ...
    def put_round(self, rnd: Round) -> None: ...
    def get_round(self, commit: str) -> Round | None: ...
    def rounds(self) -> list[Round]: ...
    def get_model(self) -> bytes | None: ...
    def put_model(self, blob: bytes, meta: dict) -> None: ...
    def cache(self) -> Cache: ...   # key -> value, used by Tagger and CodeAnalyzer

class HistorySource(Protocol):
    def runs(self, commit: str) -> list[TestRun]: ...   # empty if the commit is not in the history
```

`FeatureProvider` is how input groups stay switchable: the model gets the columns of whichever providers are listed in `workspace.toml`, so the evaluation can turn each group on and off without code changes. A `Round` keeps its `FeatureTable`, so retraining uses the inputs as they were at decision time. The model name comes from `[modules] risk` and is stored in the model metadata (`put_model`), not guessed from the bytes.

## Folder structure

```
bachelor_thesis_implementation/
├── README.md
├── pyproject.toml
├── scripts/                      setup_python.ps1, setup_llm.ps1, start_llm.ps1
├── workspace_template/           copied to start a new workspace
│   ├── workspace.toml            all settings with default values
│   ├── catalog/
│   │   ├── tests.yaml            empty test catalog with a commented template
│   │   └── tags.yaml             default tag set, to be edited
│   ├── data/                     empty test_runs.jsonl, empty rounds/
│   ├── models/                   empty
│   ├── cache/                    empty
│   └── reports/                  empty
├── examples/                     history.example.json, results.example.json
│
├── src/tsel/
│   ├── cli.py                    commands, call the pipelines
│   ├── types.py                  plain data classes shared by every module
│   ├── registry.py               settings name -> implementation
│   │
│   ├── ports/                    interfaces only, one file each
│   │   ├── vcs.py  analyzer.py  tagger.py  features.py
│   │   └── risk.py  campaign.py  store.py  history.py
│   │
│   ├── modules/                  implementations, one folder per interface
│   │   ├── vcs/        git_cli.py
│   │   ├── analyzer/   c_tree_sitter.py
│   │   ├── tagger/     local_llama.py  api.py  none.py  cached.py
│   │   ├── features/   history.py  static_graph.py  tags.py
│   │   ├── risk/       xgboost_model.py  logreg_model.py  fixed_score.py  switching.py
│   │   ├── campaign/   threshold_budget.py
│   │   ├── store/      json_files.py
│   │   └── history/    history_json.py
│   │
│   ├── pipelines/                use only ports and types
│   │   ├── select.py             pipeline A
│   │   ├── replay.py             pipeline B
│   │   ├── add_tests.py          pipeline C
│   │   └── train.py              refit the model from stored runs
│   │
│   └── eval/                     metrics.py, baselines.py, report.py
│
└── tests/
    ├── contract/                 one file per interface, run against every implementation
    ├── pipelines/                the three pipelines with fake modules
    └── fixtures/                 mini C project (#ifdef, registers, ISR, tests), small history JSON
```

`c_tree_sitter.py` is the only place that knows about tree-sitter. It keeps every `#if` branch, so the index covers the union of build configurations, and fills `CodeIndex` with entities (function, macro, global variable, register, interrupt handler), edges between them, and the test map (entity → tests that use it). Everything after it works on `CodeIndex` alone.

## Workspace

One folder per project (component), passed with `--ws`. It is the only state of the tool and is not part of the repository.

A workspace is a copy of `workspace_template/`: copy it next to the project (outside this repository), edit `workspace.toml` (paths, thresholds, module names), then `catalog/tags.yaml`, then run `tsel add-tests`. The template ships with every file below, empty or with default values. `tsel init --ws <dir> --repo <path>` is only a shortcut that makes this copy and fills in the repository path. A copied workspace in use:

```
ws_motor_control/
├── workspace.toml      settings and the module names to use
├── catalog/
│   ├── tests.yaml      test catalog: one entry per test, with its tags
│   └── tags.yaml       fixed tag set: name and one-line description
├── data/
│   ├── test_runs.jsonl history: one line per executed test
│   └── rounds/         one <commit>.json per decision of the tool
├── models/             current model, metadata, archive of older ones
├── cache/              parse results, LLM answers (safe to delete)
└── reports/            evaluation output
```

`workspace.toml` of the template:

```toml
[project]
repo = "CHANGE_ME"                       # path to the git repository, e.g. "C:/work/motor_control"
sources = ["CHANGE_ME/**/*.c", "CHANGE_ME/**/*.h"]   # source files, relative to repo
tests = ["CHANGE_ME/**/*.c"]             # test files, relative to repo

[modules]                                # implementation per interface
vcs = "git_cli"                          # reads commits, diffs and files
analyzer = "c_tree_sitter"               # static analysis of the code and tests
tagger = "local_llama"                   # local_llama | api | none
features = ["history", "static_graph", "tags"]   # input groups; remove one to switch it off
risk = "xgboost"                         # risk model
campaign = "threshold_budget"            # chooses the tests
store = "json_files"                     # where data is kept
history = "history_json"                 # reads old test results

[risk]
base_model = ""                          # shared base model to continue from; empty = from scratch
min_failures = 0                         # failures needed before the model replaces the fixed score

[campaign]
theta_lo = 0.01                          # tests below this risk are not chosen
theta_hi = 0.8                           # tests at or above this risk are always chosen
default_duration_s = 0                   # for tests without a duration; 0 = median of the known tests
```

The budget `B` is not a setting: it is given with every call (`--budget`).

**Tags** (`catalog/tags.yaml`). The template comes with a default tag set for embedded C (`gpio`, `uart`, `timer`, `interrupts`, `memory`, ...). The language model only assigns tags from this list. Edit it freely, or let `tsel tags` draft one for the project, then check it by hand:

```yaml
tags:
  - name: timer
    description: timers, counters, PWM and delays
```

**Test catalog** (`catalog/tests.yaml`), one entry per test, read and written by the first `Store` implementation (`json_files`; the interface hides the format). The template has an empty list and this entry as a comment:

```yaml
tests:
  - id: "test/pwm/test_pwm.c::test_duty_cycle"   # required, <file>::<name>
    name: test_duty_cycle                        # required
    file: test/pwm/test_pwm.c                    # required
    tags: [timer, gpio]                          # required, names from tags.yaml, may be empty
    tagged_by: llm                               # llm | person; tags set by a person are never overwritten
    tagged_at: "2026-12-02T17:00:00Z"
    line: 42
    requirements: []                             # optional, hardware, e.g. [board_a]
    spec: ""                                     # optional, path or link to the test specification
    description: ""                              # optional
    content_hash: ""                             # written by the tool
    uses: []                                     # written by the tool, code entities the test uses
    first_seen_commit: ""                        # written by the tool
    active: true                                 # false = test no longer exists
```

- Required: `id`, `name`, `file`, `tags` (may be empty). Optional: `requirements` (hardware), `spec` (path or link to the test specification), `description`. The rest is filled in by the tool; `line` and `uses` may be missing.
- The file can be edited by hand. Set `tagged_by` to `person` when changing tags: the language model never overwrites those.
- `requirements` is only stored for now and does not change the selection.

**History** (`data/test_runs.jsonl`), one line per executed test:

```json
{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z", "outcome": "passed", "duration_s": 12.4, "source": "imported"}
```

It is the only copy. The history of one test (failure rate, last failure, durations) is computed from it on demand by the `history` `FeatureProvider`, so nothing is stored twice.

## Pipelines

Three pipelines, built from the same modules.

### A. Select tests for a pull request

Runs on every change. Needs milliseconds plus one language-model call per change (cached).

```mermaid
flowchart TD
  IN["base and head commit, budget B"] --> C["0 Update the tests<br/>Pipeline C"]
  C --> V["1 Diff and sources<br/>VersionControl"]
  V --> AN["2 Changed entities<br/>CodeAnalyzer"]
  AN --> TG["3 Tag the change<br/>Tagger"]
  TG --> F["4 One row per test<br/>FeatureProvider"]
  H[("Store: earlier test runs")] --> F
  F --> Q{"Enough failures<br/>in history?"}
  Q -- no --> R1["5 Fixed score<br/>RiskModel"]
  Q -- yes --> R2["5 Fitted model<br/>RiskModel"]
  M[("Store: model")] --> R2
  R1 --> NF{"No functional<br/>change?"}
  R2 --> NF
  NF -- yes --> E["6 Empty campaign<br/>CampaignBuilder"]
  NF -- no --> CB["6 Choose tests within B<br/>CampaignBuilder"]
  E --> RD[("7 Store: round")]
  CB --> RD
  RD --> CI["CI runs the campaign"]
  CI -. "tsel record" .-> TR[("Store: test runs")]
```

| # | Step | Module | Output |
|---|---|---|---|
| 0 | Run pipeline C | pipeline C | updated tests and test map |
| 1 | Diff and sources of both commits | `VersionControl` | `Diff`, `SourceTree` |
| 2 | Index the code, find changed entities | `CodeAnalyzer` | `CodeIndex`, changed entities |
| 3 | Tag the change; "no functional change" flag | `Tagger` | change tags |
| 4 | Build the inputs for every known test | `FeatureProvider`s, history from `Store` (runs older than the change only) | `FeatureTable` |
| 5 | Risk per test: fixed score while history has too few failures, fitted model after | `RiskModel` (`switching`) | `r(t)` |
| 6 | Choose tests: no functional change → none; `r ≥ theta_hi` always; the rest by `r/d` within `B`; a test without a duration uses `default_duration_s` (default: median duration of the known tests) | `CampaignBuilder` | `Campaign` |
| 7 | Save what was decided | `Store` | `Round` |

After the CI run, `tsel record` stores the outcomes as test runs. `tsel train` (for example nightly) refits the model on all stored runs.

### B. Replay of old history (training and evaluation)

Trains a new workspace on recorded history, and is also the evaluation. Slow (the language model), but done once.

```mermaid
flowchart TD
  L["0 List the commits<br/>VersionControl"] --> C
  subgraph LOOP["for each commit, oldest first"]
    C["1 Update the tests<br/>Pipeline C"] --> Q{"Commit has test runs?<br/>HistorySource"}
    Q -- yes --> P["2 Predict, creates the round<br/>Pipeline A"]
    P --> E["3 Score against recorded outcomes<br/>eval/metrics"]
    E --> S[("4 Store: test runs")]
    S --> T["4 Train on them<br/>RiskModel"]
    T --> M[("Store: model")]
    Q -- no --> N["Next commit"]
    M --> N
    N -- more commits --> C
  end
  N -- none left --> OUT["Trained model and scores"]
```

| # | Step | Module |
|---|---|---|
| 0 | List the commits, oldest first | `VersionControl` |
| 1 | Run pipeline C on each, then get its test runs; commits missing from the history have none and get no prediction | pipeline C, `HistorySource` |
| 2 | Pipeline A on each commit that has test runs | as in A |
| 3 | Score: failures caught and missed, recall, precision, F1, time; chosen tests with no recorded outcome are left out | `eval/metrics` |
| 4 | Store the runs, then update the model (labels only from tests that ran; recent runs may weigh more) | `Store`, `RiskModel` |

Predict first, train after, so every prediction is on unseen data (walk-forward). `tsel evaluate` adds the 80/20 chronological split, the budget sweep, the baselines (random, failure rate, most recent failure, shortest first, static analysis alone, all tests), input-group ablation (change `features` in the settings) and the base-model comparison.

### C. Add test cases

Compares all test cases found at a commit with those known to the `Store`, and processes only the new, changed (by content hash) or missing ones. It is step 0 of pipelines A and B; `tsel add-tests` runs it on its own, the first time over all tests of the repository; it uses the tags in `catalog/tags.yaml`, so the order is `init` (or copy the template), edit the tags (or `tags`), `add-tests`. A new test must get tags and a place in the test map before it can be selected.

```mermaid
flowchart TD
  IN["1 Test cases and entities they use<br/>VersionControl, CodeAnalyzer"] --> Q{"2 Compare with<br/>known tests"}
  K[("Store: test catalog")] --> Q
  Q -- unchanged --> U["Nothing to do"]
  Q -- new or changed --> P{"Tagged by<br/>a person?"}
  P -- no --> T["3 Tag the test<br/>Tagger"]
  T --> S[("4 Store: catalog entry")]
  P -- yes, keep tags --> S
  Q -- missing --> X[("Store: mark inactive")]
```

| # | Step | Module | Output |
|---|---|---|---|
| 1 | List all test cases at the commit and the functions, globals and registers each uses | `VersionControl`, `CodeAnalyzer` | `TestCase`s, updated test map |
| 2 | Compare with the known tests by id and content hash | `Store` | new, changed, missing tests |
| 3 | Tag each new or changed test from the workspace tag set; skip tests tagged by a person | `Tagger` | tags |
| 4 | Save the tests to the test catalog; they start with the fixed score until they have history | `Store` | `TestCase` |
| 5 | Optional: if many tests fit no tag, propose a revised tag set for a person to check | `Tagger.draft_tagset` | `catalog/tags.yaml` draft |

Missing (removed) tests are marked inactive, not deleted, so old runs stay valid.

## Commands

```
tsel init     --ws <dir> --repo <path>                      copy workspace_template and set repo
tsel tags     --ws <dir>                                    optional: draft catalog/tags.yaml
tsel add-tests --ws <dir> [--commit <sha>]                  pipeline C
tsel import   --ws <dir> --history history.json
tsel select   --ws <dir> --base <sha> --head <sha> --budget 900     pipeline A
tsel record   --ws <dir> --commit <sha> --results results.json
tsel train    --ws <dir>
tsel replay   --ws <dir> [--evaluate]                       pipeline B
tsel base     --ws <dir> ... --out base.ubj                 shared base model
tsel evaluate --ws <dir> --budgets 5:50
```

## Setup (Windows)

Everything lives inside the repository; nothing is installed on the system.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_python.ps1   # Python 3.12 + XGBoost etc. into .python\ and .venv\
powershell -ExecutionPolicy Bypass -File scripts\setup_llm.ps1      # llama.cpp + Qwen3.5 4B (Apache 2.0, 2.7 GB) into llm\
powershell -ExecutionPolicy Bypass -File scripts\start_llm.ps1      # model server on http://127.0.0.1:8080
```

`.python\`, `.venv\`, `.tools\` and `llm\` are not in git. After moving the repository, delete `.venv\` and run `setup_python.ps1` again. The language model is a workspace setting; any other model, or the Claude / Gemini API, is another `Tagger` implementation.

## Scope

Out of scope: flaky tests (assumed excluded), changes to build files, converting CI records to the history JSON, running the tests, the adaptive campaign mode (future work).

Open: the exact fixed score and `min_failures`; how registers and test cases are written in the NXP sources, which decides the `CodeAnalyzer` details; whether Qwen 4B tags well enough, which the replay will show; tags are assigned once per test in the thesis; the prototype re-tags a test when its code changes - decide whether to adjust the thesis or the tool.

## Build order

1. `types.py`, `ports/`, `registry.py`, `json_files`, `history_json`, contract tests for the store.
2. `c_tree_sitter` on the mini C project; pipeline C.
3. `threshold_budget` and `fixed_score`; pipeline A end to end.
4. `history` and `static_graph` features, `xgboost`; `train`.
5. Pipeline B with metrics and baselines.
6. Base model, then `local_llama` and the `tags` feature.
