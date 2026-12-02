# Choosing Tests under a Time Limit: prototype

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU).
For a code change in a C project, it estimates how likely each test is to fail and picks the tests that fit a time budget `B`.
It runs offline, as a command-line tool on a workspace folder. The prototype runs on Windows; nothing may block a Linux version.

This README is the plan. File and command names are a proposal.

## Main requirement: modularity

Every part will be replaced or upgraded later: the static analysis, the language model, the risk model, the storage. So:

1. The tool is a set of **modules**. Each module does one job behind a small **interface** (a Python `Protocol` in `ports/`).
2. Modules exchange only **plain data** (`types.py`: dataclasses that can be saved as JSON and carry a `schema_version`; the interfaces are versioned too). No tool-specific object (a tree-sitter node, an XGBoost booster, an HTTP response) ever crosses an interface.
3. **Pipelines** are written only against interfaces, never against an implementation.
4. The implementation of each interface is chosen **by name in `workspace.toml`**. Replacing one means: a new file in `modules/`, one line in the registry, one line in the settings. Nothing else changes.
5. Every interface has a **contract test** that runs against every implementation of it, so a new one is checked the same way as the old one.
6. Each round records the name and version of every module it used, so an old decision can be explained.

## Prototype and production

The prototype assumes a **linear history**: commits reach the main branch one after another, and training and evaluation use them in that order. This is a deliberate simplification and should change for production. The production parts only let the tool run at scale; they do not improve the precision or the time saved, which is what the thesis has to show. A simple prototype demonstrates that better than a system for 1000 developers.

| Prototype (this repository) | Production (needed later) |
|---|---|
| linear history on main | parallel pull requests, each an overlay on its merge-base |
| training and evaluation by replay on main | provisional runs, promoted after the merge; squash and rebase need the API of the review system, one adapter per platform (the NXP platform is not known yet) |
| catalog and tags in the workspace, written by pipeline C | catalog and tags in the analysed repository under `.tsel/`, changed through pull requests (git merges them, an abandoned one discards them): `tsel add-tests` writes a patch, CI checks with `tsel add-tests --check` (test ids only, since the language model may tag differently each time); one catalog file per test file against merge conflicts |
| local YAML / JSONL / JSON files | shared database |
| analysis per commit with the file cache, one machine, one workspace per component | many components and users at once, concurrency and locking, monitoring |

The design keeps room for these (interfaces, immutable cache, provisional flag), but they are not part of the thesis result.

## State and versioning

1. The workspace is the only state of the tool, including the **test catalog and the tag set**.
2. The **dependency graph is a cache** of facts per file. The key is the file content hash, analyzer version and analyzer config. Entries are immutable and written atomically (temporary file, then rename).
3. Unchanged files are found in the cache, so only the changed files of a commit are analysed.
4. The model learns only from commits on the main branch. A run of any other commit has `provisional: true` and is neither training data nor a history input.
5. Only the catalog and the pointer `state.json` (last analysed main commit, current model version) are changed in place. Models are versioned files, never overwritten.

## Modules and interfaces

| Interface | Job | In → Out | First implementation | Could be replaced by |
|---|---|---|---|---|
| `VersionControl` | commits, diffs, files at a commit | commit range → `Diff`, `SourceTree` | `git_cli` | libgit2, Perforce |
| `CodeAnalyzer` | understand the C code and the tests | source file → `FileFacts` (cached); facts → `CodeIndex` (entities, edges, test map); two indexes + `Diff` → changed entities | `c_tree_sitter` (own, raw C, all `#ifdef` branches) | clang-based, ctags, other language |
| `Tagger` | tags from a fixed set | `Diff` or test source + tag set → tags, "no functional change" flag; sources → draft tag set | `local_llama` (Qwen) | Claude / Gemini API, rules, `none` |
| `FeatureProvider` | one input group for the model | change context + tests + history → columns | `history`, `static_graph`, `tags` | any new input group |
| `RiskModel` | risk `r(t)` in [0,1] per test | feature rows → risks; `train` / `predict` on an opaque model blob | `xgboost` (+ `fixed_score`, `switching`) | logistic regression, LightGBM, neural net |
| `CampaignBuilder` | choose tests for the budget | risks, durations, `B`, thresholds → ordered `Campaign` | `threshold_budget` | adaptive-lambda variant |
| `Store` | persist everything | catalog, tag set, runs, rounds, models, cache, pointer | `local_files` (YAML, JSON Lines, JSON) | SQLite, shared database |
| `HistorySource` | read old results | commit → its recorded test runs | `history_json` | CI-specific readers |

The interfaces, in short (`ports/`):

```python
class VersionControl(Protocol):
    def commits(self, rev_range: str) -> Iterable[CommitInfo]: ...
    def diff(self, base: str, head: str) -> Diff: ...
    def source_tree(self, commit: str) -> SourceTree: ...

class CodeAnalyzer(Protocol):
    def analyze_file(self, file: SourceFile) -> FileFacts: ...   # cached by content, version, config
    def index(self, facts: Iterable[FileFacts]) -> CodeIndex: ...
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
    def tests(self) -> list[TestCase]: ...   # the test catalog
    def put_tests(self, tests: list[TestCase]) -> None: ...
    def tagset(self) -> TagSet: ...
    def put_tagset(self, tagset: TagSet) -> None: ...
    def test_runs(self, before: datetime | None = None, test: TestId | None = None,
                  provisional: bool = False) -> list[TestRun]: ...   # point-in-time; merged runs by default
    def add_test_runs(self, runs: list[TestRun]) -> None: ...
    def put_round(self, rnd: Round) -> None: ...
    def get_round(self, commit: str) -> Round | None: ...
    def rounds(self) -> list[Round]: ...
    def get_model(self, version: str) -> bytes | None: ...
    def put_model(self, blob: bytes, meta: dict) -> str: ...   # new version
    def get(self, key: str) -> bytes | None: ...               # cache
    def put(self, key: str, value: bytes) -> None: ...         # cache, immutable
    def pointer(self) -> Pointer: ...
    def set_pointer(self, pointer: Pointer) -> None: ...

class HistorySource(Protocol):
    def runs(self, commit: str) -> list[TestRun]: ...   # empty if the commit is not in the history
```

`FeatureProvider` is how input groups stay switchable: the model gets the columns of whichever providers are listed in `workspace.toml`, so the evaluation can turn each group on and off without code changes. A `Round` keeps its `FeatureTable`, so retraining uses the inputs as they were at decision time. The model name comes from `[modules] risk` and is stored in the model metadata (`put_model`), not guessed from the bytes.

## Upgrades and Linux

Linux is planned, not a goal of the prototype, but nothing may block it. If the concept proves useful, these upgrades should not touch the pipelines:

| Upgrade | What changes |
|---|---|
| Qwen → Claude, Gemini | another `Tagger` |
| local files → SQLite, shared database | another `Store`, plus a one-time copy of the data |
| another risk model | another `RiskModel` |
| parser in Rust or Go | adapter `modules/analyzer/external_process.py` starts the program and exchanges the plain data as JSON over stdin/stdout |

Because all interface data is plain, any module can become an external program or a service in the same way.

Rules that keep Linux open:

- `pathlib` only; no hard-coded backslashes or drive letters, no Windows-only libraries, no PowerShell in Python code.
- Paths in stored data and patterns in settings are relative to the project, with `/`, and match the case of the files exactly. Machine paths are only in `workspace.toml`, also with `/`.
- Programs (git, llama-server) are found with `shutil.which` or a configured path, without assuming `.exe`, and started with argument lists.
- Text files are UTF-8 with LF line ends (`.gitattributes`); times are stored in UTC.
- Every dependency exists for both systems. `.ps1` scripts are the Windows entry points; `.sh` scripts with the same steps are planned.

## Folder structure

```
bachelor_thesis_implementation/
├── README.md
├── pyproject.toml
├── scripts/                      setup_python.ps1, setup_llm.ps1, start_llm.ps1 (planned for Linux: the same as .sh)
├── workspace_template/           copied to start a new workspace
│   ├── workspace.toml            all settings with default values
│   ├── state.json                empty pointer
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
│   │   ├── analyzer/   c_tree_sitter.py  (later: external_process.py)
│   │   ├── tagger/     local_llama.py  api.py  none.py  cached.py
│   │   ├── features/   history.py  static_graph.py  tags.py
│   │   ├── risk/       xgboost_model.py  logreg_model.py  fixed_score.py  switching.py
│   │   ├── campaign/   threshold_budget.py
│   │   ├── store/      local_files.py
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

To start:

1. Copy `workspace_template/` next to the project (outside this repository).
2. Edit `workspace.toml` (paths, thresholds, module names), then `catalog/tags.yaml`.
3. Run `tsel add-tests`.

`tsel init --ws <dir> --repo <path>` is a shortcut for the copy and fills in the repository path. A workspace in use:

```
ws_motor_control/
├── workspace.toml      settings and the module names to use
├── state.json          pointer: last analysed main commit, current model version
├── catalog/
│   ├── tests.yaml      test catalog: one entry per test, with its tags
│   └── tags.yaml       fixed tag set: name and one-line description
├── data/
│   ├── test_runs.jsonl history: one line per executed test, append-only
│   └── rounds/         one <commit>.json per decision of the tool
├── models/             one file per model version, with metadata
├── cache/              file facts, LLM answers (safe to delete)
└── reports/            evaluation output
```

`workspace.toml` of the template:

```toml
[project]
repo = "CHANGE_ME"                       # path to the git repository, e.g. "C:/work/motor_control"
sources = ["CHANGE_ME/**/*.c", "CHANGE_ME/**/*.h"]   # source files, relative to repo
tests = ["CHANGE_ME/**/*.c"]             # test files, relative to repo
main_branch = "main"                     # commits reachable from it count as merged

[modules]                                # implementation per interface
vcs = "git_cli"                          # reads commits, diffs and files
analyzer = "c_tree_sitter"               # static analysis of the code and tests
tagger = "local_llama"                   # local_llama | api | none
features = ["history", "static_graph", "tags"]   # input groups; remove one to switch it off
risk = "xgboost"                         # risk model
campaign = "threshold_budget"            # chooses the tests
store = "local_files"                    # catalog, runs, rounds, models, cache, pointer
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

**Tags** (`catalog/tags.yaml`). The template has a default tag set for embedded C (`gpio`, `uart`, `timer`, `interrupts`, `memory`, ...). The language model only assigns tags from this list. Edit it freely, or let `tsel tags` draft one, then check it by hand:

```yaml
tags:
  - name: timer
    description: timers, counters, PWM and delays
```

**Test catalog** (`catalog/tests.yaml`), one entry per test, sorted by `id`:

```yaml
tests:
  - id: "test/pwm/test_pwm.c::test_duty_cycle"   # required, <file>::<name>
    name: test_duty_cycle                        # required
    file: test/pwm/test_pwm.c                    # required
    tags: [timer, gpio]                          # required, names from tags.yaml, may be empty
    tagged_by: llm                               # llm | person; tags set by a person are never overwritten
    requirements: []                             # optional, hardware, e.g. [board_a]; only stored for now
    spec: ""                                     # optional, path or link to the test specification
    description: ""                              # optional
    active: true                                 # false = not found at the last analysed commit
```

The file can be edited by hand. A test that is not found gets `active: false` and becomes active again if it reappears; entries and tags set by a person are never deleted. Content hashes and used entities are in the cache.

**History** (`data/test_runs.jsonl`), one line per executed test:

```json
{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z", "outcome": "passed", "duration_s": 12.4, "source": "imported", "provisional": false}
```

This is the only copy. The history of one test (failure rate, last failure, durations) is computed from it on demand by the `history` `FeatureProvider`, so nothing is stored twice.

## Pipelines

Three pipelines, built from the same modules.

### A. Select tests for a pull request

Runs on every change. The model prediction takes milliseconds; re-linking the graph from the cached facts and the optional language-model call (one per change, cached) take longer, to be measured.

```mermaid
flowchart TD
  IN["base and head commit, budget B"] --> C["0 Update the tests<br/>Pipeline C"]
  C --> V["1 Diff and sources<br/>VersionControl"]
  V --> AN["2 Analyse new files, changed entities<br/>CodeAnalyzer"]
  AN --> TG["3 Tag the change<br/>Tagger"]
  TG --> F["4 One row per test<br/>FeatureProvider"]
  F --> Q{"Enough failures<br/>in history?"}
  Q -- no --> R1["5 Fixed score<br/>RiskModel"]
  Q -- yes --> R2["5 Fitted model<br/>RiskModel"]
  R1 --> NF{"No functional<br/>change?"}
  R2 --> NF
  NF -- yes --> E["6 Empty campaign<br/>CampaignBuilder"]
  NF -- no --> CB["6 Choose tests within B<br/>CampaignBuilder"]
  E --> SR["7 Save the round<br/>Store"]
  CB --> SR
  SR --> CI["CI runs the campaign"]
  CI --> REC["8 tsel record"]
  C ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE[("Cache: graph, LLM answers<br/>cache/")]
  AN ==>|writes| CACHE
  TG ==>|writes| CACHE
  SR ==>|writes| ROUNDS[("Rounds<br/>data/rounds/")]
  REC ==>|writes| RUNS[("Test runs<br/>data/test_runs.jsonl")]
  CACHE -.-> AN
  CAT & RUNS -.-> F
  MODELS[("Models<br/>models/")] -.-> R2
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class C,AN,TG,SR,REC writes
  class CAT,CACHE,RUNS,ROUNDS,MODELS store
```

Orange step = writes stored data; thick arrow = write; dotted arrow = read; thin arrow = order of the steps.

| # | Step | Module | Output | Writes |
|---|---|---|---|---|
| 0 | Run pipeline C | pipeline C | updated catalog and test map | catalog, cache |
| 1 | Diff and sources of both commits | `VersionControl` | `Diff`, `SourceTree` | - |
| 2 | Analyse files not in the cache, re-link the graph, find changed entities | `CodeAnalyzer`, `Store` | `CodeIndex`, changed entities | cache |
| 3 | Tag the change; "no functional change" flag | `Tagger` | change tags | cache |
| 4 | Build the inputs for every active test | `FeatureProvider`s, history from `Store` (merged runs older than the change only) | `FeatureTable` | - |
| 5 | Risk per test: fixed score while history has too few failures, fitted model after | `RiskModel` (`switching`) | `r(t)` | - |
| 6 | Choose tests: no functional change → none; `r ≥ theta_hi` always; the rest by `r/d` within `B`; a test without a duration uses `default_duration_s` (default: median duration of the known tests) | `CampaignBuilder` | `Campaign` | - |
| 7 | Save what was decided | `Store` | `Round` | rounds |
| 8 | After the CI run, `tsel record`: save the outcomes | `Store` | test runs | test runs |

Runs are provisional unless the commit is on the main branch; `tsel train` (for example nightly) refits the model on the others and writes models and state.

### B. Replay of old history (training and evaluation)

Trains a new workspace on recorded history of commits on the main branch, and is also the evaluation. Slow (the language model), but done once.

```mermaid
flowchart TD
  L["0 List the merged commits<br/>VersionControl"] --> C
  subgraph LOOP["for each merged commit, oldest first"]
    C["1 Update the tests<br/>Pipeline C"] --> Q{"Commit has test runs?<br/>HistorySource"}
    Q -- yes --> P["2 Predict, creates the round<br/>Pipeline A, steps 1 to 7"]
    P --> E["3 Score against recorded outcomes<br/>eval/metrics"]
    E --> S["4 Save the runs<br/>Store"]
    S --> T["5 Train on them<br/>RiskModel"]
    Q -- no --> N["Next commit"]
    T --> N
    N -- more commits --> C
  end
  N -- none left --> OUT["Trained model and scores"]
  C ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE[("Cache: graph, LLM answers<br/>cache/")]
  P ==>|writes| CACHE & ROUNDS[("Rounds<br/>data/rounds/")]
  S ==>|writes| RUNS[("Test runs<br/>data/test_runs.jsonl")]
  T ==>|writes| MODELS[("Models<br/>models/")] & STATE[("State pointer<br/>state.json")]
  CAT & RUNS & MODELS -.-> P
  ROUNDS -.-> T
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class C,P,S,T writes
  class CAT,CACHE,RUNS,ROUNDS,MODELS,STATE store
```

Colours and arrows as in A.

| # | Step | Module | Writes |
|---|---|---|---|
| 0 | List the merged commits, oldest first | `VersionControl` | - |
| 1 | Run pipeline C on each, then get its test runs; commits missing from the history have none and get no prediction | pipeline C, `HistorySource` | catalog, cache |
| 2 | Pipeline A on each commit that has test runs | as in A | cache, rounds |
| 3 | Score: failures caught and missed, recall, precision, F1, time; chosen tests with no recorded outcome are left out | `eval/metrics` | - |
| 4 | Save the runs of the commit | `Store` | test runs |
| 5 | Update the model (labels only from tests that ran; recent runs may weigh more) | `RiskModel`, `Store` | models, state |

The replay builds up the catalog as it walks the commits, with the tag set of the workspace.

Predict first, train after, so every prediction is on unseen data (walk-forward). `tsel evaluate` adds the 80/20 chronological split, the budget sweep, the baselines (random, failure rate, most recent failure, shortest first, static analysis alone, all tests), input-group ablation (change `features` in the settings) and the base-model comparison.

### C. Add test cases

Compares the test cases found at a commit with the catalog and updates it. It is step 0 of pipelines A and B; `tsel add-tests` runs it on its own, the first time over all tests. A new test must get tags and a place in the test map before it can be selected.

```mermaid
flowchart TD
  IN["1 Test cases and entities they use<br/>VersionControl, CodeAnalyzer"] --> Q{"2 Compare with<br/>the catalog"}
  Q -- unchanged --> U["Nothing to do"]
  Q -- new or changed --> P{"Tagged by<br/>a person?"}
  P -- no --> T["3 Tag the test<br/>Tagger"]
  P -- yes, keep tags --> U
  T --> S["4 Save the entries<br/>Store"]
  Q -- removed --> X["4 Set inactive<br/>Store"]
  Q -- reappeared --> Y["4 Set active<br/>Store"]
  IN ==>|writes| CACHE[("Cache: graph, LLM answers<br/>cache/")]
  T ==>|writes| CACHE
  S ==>|writes| CAT[("Catalog<br/>catalog/")]
  X ==>|writes| CAT
  Y ==>|writes| CAT
  CACHE -.-> IN
  CAT & STATE[("State pointer<br/>state.json")] -.-> Q
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class IN,T,S,X,Y writes
  class CAT,CACHE,STATE store
```

Colours and arrows as in A.

| # | Step | Module | Output | Writes |
|---|---|---|---|---|
| 1 | Analyse files not in the cache, list all test cases and the functions, globals and registers each uses | `VersionControl`, `CodeAnalyzer`, cache | `TestCase`s, test map | cache |
| 2 | Compare: new = not in the catalog, changed = other content hash than at the last analysed commit, removed = only in the catalog, reappeared = inactive but found again | `Store`, cache | new, changed, removed, reappeared tests | - |
| 3 | Tag each new or changed test from the tag set; skip tests tagged by a person | `Tagger` | tags | cache |
| 4 | Save new and changed entries, set removed ones inactive and reappeared ones active; new tests use the fixed score until they have history | `Store` | updated catalog | catalog |
| 5 | Optional: if many tests fit no tag, propose a revised tag set for a person to check | `Tagger.draft_tagset` | `catalog/tags.yaml` draft | draft only |

## Commands

```
tsel init     --ws <dir> --repo <path>                      copy workspace_template and set repo
tsel tags     --ws <dir>                                    optional: draft catalog/tags.yaml
tsel add-tests --ws <dir> [--commit <sha>]                  pipeline C
tsel import   --ws <dir> --history history.json
tsel select   --ws <dir> --base <sha> --head <sha> --budget 900     pipeline A
tsel record   --ws <dir> --commit <sha> --results results.json
tsel train    --ws <dir>                                    refit on merged runs, advance pointer
tsel replay   --ws <dir> [--evaluate]                       pipeline B
tsel base     --ws <dir> ... --out base.ubj                 shared base model
tsel evaluate --ws <dir> --budgets 5:50
```

## Setup (Windows; Linux scripts come later)

Everything lives inside the repository; nothing is installed on the system.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_python.ps1   # Python 3.12 + XGBoost etc. into .python\ and .venv\
powershell -ExecutionPolicy Bypass -File scripts\setup_llm.ps1      # llama.cpp + Qwen3.5 4B (Apache 2.0, 2.7 GB) into llm\
powershell -ExecutionPolicy Bypass -File scripts\start_llm.ps1      # model server on http://127.0.0.1:8080
```

`.python\`, `.venv\`, `.tools\` and `llm\` are not in git. After moving the repository, delete `.venv\` and run `setup_python.ps1` again. The language model is a workspace setting; any other model, or the Claude / Gemini API, is another `Tagger` implementation.

## Scope

See "Prototype and production" for what is left for production. Out of scope: flaky tests (assumed excluded), changes to build files, converting CI records to the history JSON, running the tests, the adaptive campaign mode (future work).

Open: the exact fixed score and `min_failures`; how registers and test cases are written in the NXP sources, which decides the `CodeAnalyzer` details; whether Qwen 4B tags well enough, which the replay will show; tags are assigned once per test in the thesis; the prototype re-tags a test when its code changes - decide whether to adjust the thesis or the tool.

## Build order

1. `types.py`, `ports/`, `registry.py`, `local_files`, `history_json`, contract tests for them.
2. `c_tree_sitter` on the mini C project; pipeline C.
3. `threshold_budget` and `fixed_score`; pipeline A end to end.
4. `history` and `static_graph` features, `xgboost`; `train`.
5. Pipeline B with metrics and baselines.
6. Base model, then `local_llama` and the `tags` feature.

## Changed from the earlier plan

To be removed once settled.

- `tagged_at`, `first_seen_commit`, `content_hash`, `line` and `uses` dropped from the catalog.
- `CodeAnalyzer` works per file, with an immutable cache; models are versioned files.
- Runs have a `provisional` flag; promotion is for production.
