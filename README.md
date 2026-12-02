# Choosing Tests under a Time Limit: prototype

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU).
For a code change in a C project, it estimates how likely each test is to fail and picks the tests that fit a time budget `B`.
It runs offline, as a command-line tool on a workspace folder. The prototype runs on Windows; nothing may block a Linux version.

This README is the plan. File and command names are a proposal.

## Scores

Relevance → risk → efficiency:

- **Relevance score** (language model), 0-1: how likely the change affects a test. An input of the model, not a failure probability. Mechanism open: (a) tag overlap: one call per change plus one per new test, recommended first; (b) direct rating of every test: more precise, one call per test.
- **Risk score** `r(t)` (ML model), 0-1: estimated probability that the test fails on this change; `theta_lo` and `theta_hi` apply to it. For a test without history the **fixed score** (static analysis and relevance) plays this role.
- **Efficiency score** `r(t)/d(t)` (campaign builder): failure probability per second of test time; gives the order and fills the budget.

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

| | Prototype (this repository) | Production (needed later) |
|---|---|---|
| history | linear, on main | parallel pull requests |
| writes shared data | pipeline D, plus `tsel select` (round, cache) and `tsel add-tests` | only D, the **post-merge pipeline** on main (or develop) |
| pull request (A) | runs on commits of main, one after another | parallel and read-only: only the changed files are analysed again; the rest comes from the cache of main |
| learning | replay (B) calls D once per commit on main | D after each merge, on runs from main (e.g. nightly) |
| storage | local files, one machine, one component | shared database, many components and users, locking, monitoring |

D is the same code in both: the replay calls it over history, production after each merge. Pull requests write nothing shared, so they cannot conflict.

- Main's cache may lag behind the base of a pull request: entries are keyed by file content, missing ones are recomputed.
- Test cases follow the same rule: their code is in git, their catalog entries, tags and runs are written only by D. A test deleted in a pull request becomes inactive only after the merge.
- A test without history (fewer than `min_runs` runs that the tool did not choose) does not go through the model, since running it on unrelated changes would teach little. `ColdStartScorer` gives it the fixed score from static analysis and relevance as its risk score, in one list with the model's, and thresholds and budget apply to all. The fixed score is scaled to 0-1 but is not a probability (calibration is open). In a pull request its tags are not stored. This differs from the thesis text, which switches per project; thesis to be adjusted.
- The code of a brand-new test counts as a changed entity in the pull request that adds it, so the static part of its fixed score is high there.
- A new test whose risk score is never high enough never runs and stays new; the nightly full runs on main (the main source of training labels) give it its first runs.
- Results of pull requests do not reach the training data. Later: promoting them after the merge; after a squash or rebase this needs the API of the review system (NXP platform not known yet).
- Rejected alternative: metadata in the analysed repository under `.tsel/`, changed in the pull request (merge conflicts, abandoned pull requests, CI needs write access). The thesis text still describes it as the production design; thesis to be adjusted.

The design keeps room for these (interfaces, immutable cache, provisional flag), but they are not part of the thesis result.

## State and versioning

1. All stored data, including the **test catalog and the tag set**, is reached only through `Store` and lives at the location set in `[store]` of `workspace.toml`. No other code assumes a folder.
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
| `FeatureProvider` | one input group for the model | change context + tests + history → columns | `history`, `static_graph`, `relevance` | any new input group |
| `RiskModel` | risk score `r(t)` in [0,1] per test | feature rows → risks; `train` / `predict` on an opaque model blob | `xgboost` | logistic regression, LightGBM, neural net |
| `ColdStartScorer` | risk score of a test without history | static and relevance columns → risks in [0,1], no model | `fixed_score` | another formula |
| `CampaignBuilder` | choose tests for the budget | risks, durations (median by default), `B`, thresholds → efficiency scores, ordered `Campaign` | `threshold_budget` | adaptive-lambda variant |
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

class ColdStartScorer(Protocol):
    def risk(self, rows: FeatureTable) -> dict[TestId, float]: ...   # fixed score as risk; no training

class CampaignBuilder(Protocol):   # efficiency = risk / duration; durations from the inputs, median by default
    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign: ...

class Store(Protocol):
    def tests(self) -> list[TestCase]: ...   # the test catalog
    def put_tests(self, tests: list[TestCase]) -> None: ...
    def tagset(self) -> TagSet: ...
    def put_tagset(self, tagset: TagSet) -> None: ...
    def test_runs(self, before: datetime | None = None, test: TestId | None = None,
                  provisional: bool = False,
                  selected_by_tool: bool | None = None) -> list[TestRun]: ...   # point-in-time, merged by default; None = both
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

`FeatureProvider` is how input groups stay switchable: the model gets the columns of whichever providers are listed in `workspace.toml`, so the evaluation can turn each group on and off without code changes. The fixed score is also an input column of the model, so the model learns when to trust it. A `Round` keeps its `FeatureTable`, so retraining uses the inputs as they were at decision time. The model name comes from `[modules] risk` and is stored in the model metadata (`put_model`), not guessed from the bytes.

## Upgrades and Linux

Linux is planned, not a goal of the prototype, but nothing may block it. If the concept proves useful, these upgrades should not touch the pipelines:

| Upgrade | What changes |
|---|---|
| Qwen → Claude, Gemini | another `Tagger` |
| local files → SQLite, shared database | another `Store`, chosen by `[store] kind` and `path`, plus a one-time copy of the data |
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
│   ├── data/                     default location of the store
│   │   ├── state.json            empty pointer
│   │   ├── catalog/              tests.yaml (empty, with a commented template), tags.yaml (default tags)
│   │   ├── test_runs.jsonl       empty
│   │   └── rounds/  models/  cache/   empty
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
│   │   ├── risk.py  cold_start.py  campaign.py
│   │   └── store.py  history.py
│   │
│   ├── modules/                  implementations, one folder per interface
│   │   ├── vcs/        git_cli.py
│   │   ├── analyzer/   c_tree_sitter.py  (later: external_process.py)
│   │   ├── tagger/     local_llama.py  api.py  none.py  cached.py
│   │   ├── features/   history.py  static_graph.py  relevance.py
│   │   ├── risk/       xgboost_model.py  logreg_model.py
│   │   ├── cold_start/ fixed_score.py
│   │   ├── campaign/   threshold_budget.py
│   │   ├── store/      local_files.py
│   │   └── history/    history_json.py
│   │
│   ├── pipelines/                use only ports and types
│   │   ├── select.py             pipeline A
│   │   ├── update_after_merge.py pipeline D
│   │   ├── replay.py             pipeline B
│   │   ├── add_tests.py          C, test catalog update
│   │   └── train.py              refit the model from stored runs
│   │
│   └── eval/                     metrics.py, baselines.py, report.py
│
└── tests/
    ├── contract/                 one file per interface, run against every implementation
    ├── pipelines/                the pipelines with fake modules
    └── fixtures/                 mini C project (#ifdef, registers, ISR, tests), small history JSON
```

`c_tree_sitter.py` is the only place that knows about tree-sitter. It keeps every `#if` branch, so the index covers the union of build configurations, and fills `CodeIndex` with entities (function, macro, global variable, register, interrupt handler), edges between them, and the test map (entity → tests that use it). Everything after it works on `CodeIndex` alone.

## Workspace

One folder per project (component), passed with `--ws`. It holds the settings and, by default, all stored data, and is not part of the repository.

To start:

1. Copy `workspace_template/` next to the project (outside this repository).
2. Edit `workspace.toml` (paths, thresholds, module names), then `data/catalog/tags.yaml`.
3. Run `tsel add-tests`.

`tsel init --ws <dir> --repo <path>` is a shortcut for the copy and fills in the repository path. A workspace in use:

```
ws_motor_control/
├── workspace.toml      settings and the module names to use
├── data/               [store] path: can be anywhere, all stored data is inside
│   ├── state.json      pointer: last analysed main commit, current model version
│   ├── catalog/
│   │   ├── tests.yaml  test catalog: one entry per test, with its tags
│   │   └── tags.yaml   fixed tag set: name and one-line description
│   ├── test_runs.jsonl history: one line per executed test, append-only
│   ├── rounds/         one <commit>.json per decision of the tool
│   ├── models/         one file per model version, with metadata
│   └── cache/          file facts, LLM answers (safe to delete)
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
features = ["history", "static_graph", "relevance"]   # input groups; remove one to switch it off
risk = "xgboost"                         # risk model
cold_start = "fixed_score"               # risk score of tests without history
campaign = "threshold_budget"            # chooses the tests
history = "history_json"                 # reads old test results

[store]                                  # all stored data: catalog, runs, rounds, models, cache, pointer
kind = "local_files"                     # later: a database or another backend
path = "data"                            # folder, relative to this file or absolute; later a database URL

[history]                                # inputs from runs the tool did not choose
active = "default"                       # variant used by select and update

[[history.variant]]                      # starting default; tsel evaluate runs all variants side by side
name = "default"
windows = [20, 100]                      # failure rate over the last N runs
days = [7, 28]                           # activity: number of runs in the last N days

# [[history.variant]]
# name = "short"
# windows = [5, 10, 50]
# days = [7, 28]

[risk]
base_model = ""                          # shared base model to continue from; empty = from scratch
min_runs = 1                             # a test with fewer history runs has no history and skips the model
min_failures = 0                         # failures needed before the model replaces the fixed score

[campaign]
theta_lo = 0.01                          # tests below this risk score are not chosen
theta_hi = 0.8                           # tests at or above this risk score are always chosen
duration_stat = "median"                 # duration of a test from its recorded runs: median | mean
default_duration_s = 0                   # for tests without a duration; 0 = median of the known tests
```

Paths below (`catalog/`, `test_runs.jsonl`, ...) are relative to the store location. The budget `B` is not a setting: it is given with every call (`--budget`).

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

**History** (`test_runs.jsonl`), one line per executed test:

```json
{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z", "outcome": "passed", "duration_s": 12.4, "source": "imported", "selected_by_tool": false, "provisional": false}
```

This is the only copy. The `history` `FeatureProvider` computes its inputs from it on demand, only from runs older than the change. **History comes only from runs the tool did not choose**: runs with `selected_by_tool: true` are stored but left out, to avoid a feedback loop. They may still be training labels (real outcomes of tests that ran), and their durations may be used for the efficiency score.

| Input | Definition (starting default) | Setting (`[[history.variant]]`) |
|---|---|---|
| failure rate | (failures + 1) / (runs + 2) over the last 20 and the last 100 runs of the test, or as many as there are | `windows` |
| activity | number of runs of the test in the past 7 and 28 days | `days` |
| time since the last failure | in commits; missing if it never failed; supported by Elbaum (2014) and Yaraghi (2022) (sources to check in the thesis) | - |

Duration is not a model input; its median (`duration_stat`) is used only for the efficiency score.

**History variants to compare.** The numbers above are only a starting default. After static analysis, relevance and the risk model are built, several variants are tried in parallel on the example projects (`tsel evaluate`, replay), and the best becomes the default. The best variant is chosen on the older commits (or on other projects) and its result is reported on the rest, so the reported result is not tuned on the same data. Candidates:

- failure rate over the last 5, 10, 20, 50, 100, 200 runs, or over 7 and 28 days
- number of runs in the past 7 and 28 days
- time since the last failure in commits, maybe also in days
- later: raw run count, time since the last execution, similarity between the change and past failing changes

## Pipelines

Two pipelines for daily use (A, D) and a replay (B) that repeats them over old history; C is a part of D. All are built from the same modules.

### A. Select tests for a pull request

Read-only. The three inputs are independent and can be switched off in `features` / `tagger`.

```mermaid
flowchart TD
  CH["1 Change (base, head)"] --> SA["2a Static analysis"] & LLM["2b Relevance (LLM)"]
  TR["Tests and their runs"] -- only older runs the tool did not choose --> HI["2c History"]
  SA --> CF["Changed files: re-analysed<br/>in memory, nothing saved"]
  CF --> IN["3 Inputs per test"]
  LLM --> IN
  HI --> IN
  IN -- tests with history --> M["4a Risk model"]
  IN -- tests without history --> FS["4b Fixed score"]
  M --> RL["4 Risk list"]
  FS --> RL
  RL --> CB["5 Campaign: efficiency order, budget B"]
  IN -- durations --> CB
  CB --> OUT["Campaign"]
  CACHE[("Cache: graph, LLM answers<br/>cache/")] -.-> SA & LLM
  CAT[("Catalog<br/>catalog/")] -.-> LLM & TR
  RUNS[("Test runs<br/>test_runs.jsonl")] -.-> TR
  MODELS[("Models<br/>models/")] -.-> M
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  classDef memory stroke-dasharray:6 4,fill:#fff,stroke:#868e96,color:#000
  class CAT,CACHE,RUNS,MODELS store
  class CF memory
```

Orange step = writes stored data (none in A); thick arrow = write; dotted arrow = read; thin arrow = order of the steps.

Prototype: A runs on commits of main, and `tsel select` also stores the round and the new cache entries.

| # | Step | Module/interface | Writes |
|---|---|---|---|
| 1 | Diff, sources and test cases of the change | `VersionControl`, `CodeAnalyzer` | - |
| 2a | Only the changed files are analysed again; the rest comes from the cache of main → changed entities, graph features | `CodeAnalyzer`, `static_graph` | - |
| 2b | Tags of the change, "no functional change" flag, and tags of tests not in the catalog, all in memory → relevance score (with tag overlap) | `Tagger`, `relevance` | - |
| 2c | Input: tests and their runs; the change only sets the cut-off date (merged runs older than it, only those the tool did not choose) → failure rates, activity, time since the last failure | `Store`, `history` | - |
| 3 | One row per active or new test; next to it the duration of each test: median of its recorded runs (`duration_stat`), or `default_duration_s` if it has none | `FeatureProvider`s, `Store` | - |
| 4a | Tests with history: risk score from the fitted model | `RiskModel` | - |
| 4b | Tests without history (all tests while the workspace has fewer than `min_failures` failures) go around the model: fixed score from static analysis and relevance. Both join into one risk list. Whether the model can handle such tests after some preprocessing is checked later | `ColdStartScorer` | - |
| 5 | Input: risk list and durations (not a model input), efficiency = risk / duration. No changed entity and flagged as no functional change (flag only if the language model is on) → none; `r ≥ theta_hi` always; of `r ≥ theta_lo` the highest efficiency score within `B`, or the single most valuable test that fits if better. Run in decreasing efficiency score | `CampaignBuilder` | - |

The model prediction takes milliseconds. Linking the graph and the language model (one call per change and per new test) take longer, to be measured.

### B. Replay of old history (training and evaluation)

Slow (the language model), but done once.

```mermaid
flowchart TD
  L["Commits of main, oldest first"] --> P
  subgraph LOOP["for each commit"]
    P["1 Predict (as A)"] --> E["2 Evaluate"]
    E --> D["3 Update (as D)"]
  end
  D -- next commit --> P
  D -- none left --> OUT["Trained model, evaluation results"]
  D ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE[("Cache: graph, LLM answers<br/>cache/")] & ROUNDS[("Rounds<br/>rounds/")]
  D ==>|writes| RUNS[("Test runs<br/>test_runs.jsonl")] & MODELS[("Models<br/>models/")] & STATE[("State pointer<br/>state.json")]
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class D writes
  class CAT,CACHE,ROUNDS,RUNS,MODELS,STATE store
```

Colours and arrows as in A; the reads are those of A and D and are not drawn again.

| # | Step | Module/interface | Writes |
|---|---|---|---|
| 1 | Predict with steps 1-5 of A (model or fixed score, durations to the campaign); skipped if the commit has no test runs | pipeline A, `HistorySource` | - |
| 2 | Failures caught and missed, recall, precision, F1, time; chosen tests with no recorded outcome are left out | `eval/metrics` | - |
| 3 | Update; without runs only catalog, cache and pointer | pipeline D | all |

Predict first, update after, so every prediction is on unseen data (walk-forward). `tsel evaluate` adds the 80/20 chronological split, the budget sweep, the baselines (random, failure rate, most recent failure, shortest first, static analysis alone, all tests), input-group ablation (change `features` in the settings), the history variants and the base-model comparison.

### D. Update after merge (main)

The only writer of shared data. Runs after each merge, or later when the results of main (for example nightly) are there.

```mermaid
flowchart TD
  IN["Merged commit, its test results"] --> AN["1a Static analysis"] & C["1b Update test catalog"]
  AN --> REC["2 Record results"]
  C --> REC
  REC --> T["3 Train model"]
  AN ==>|writes| CACHE[("Cache: graph, LLM answers<br/>cache/")]
  C ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE
  REC ==>|writes| ROUNDS[("Rounds<br/>rounds/")] & RUNS[("Test runs<br/>test_runs.jsonl")] & CACHE
  T ==>|writes| MODELS[("Models<br/>models/")] & STATE[("State pointer<br/>state.json")]
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class AN,C,REC,T writes
  class CAT,CACHE,ROUNDS,RUNS,MODELS,STATE store
```

Colours and arrows as in A. Reads are not drawn: 1b reads the catalog, cache and pointer, 2 the catalog, cache and test runs, 3 the test runs and rounds.

| # | Step | Module/interface | Writes |
|---|---|---|---|
| 1a | Analyse the changed files | `VersionControl`, `CodeAnalyzer` | cache |
| 1b | Update the test catalog, see C | `CodeAnalyzer`, `Tagger`, `Store` | catalog, cache |
| 2 | Build the inputs as in A from older runs, keep them in the round, then record the results, with `selected_by_tool` set; labels only from tests that ran | `FeatureProvider`s, `Tagger`, `Store` | rounds, test runs, cache |
| 3 | Train on merged runs, then move the pointer; without results only the pointer moves | `RiskModel`, `Store` | models, state |

### C. Update test catalog (step 1b of D)

`tsel add-tests` runs it on its own, the first time over all tests.

1. Parse the test files and record the functions, globals and registers each test uses (cache).
2. Compare with the catalog. New and changed tests get tags from the fixed tag set (language model); tests with `tagged_by: person` are never overwritten.
3. Save the entries: tests not found get `active: false`, reappeared ones `active: true`.
4. Optional: if many tests fit no tag, draft a revised tag set for a person to check.

## Commands

```
tsel init     --ws <dir> --repo <path>                      copy workspace_template and set repo
tsel tags     --ws <dir>                                    optional: draft catalog/tags.yaml
tsel add-tests --ws <dir> [--commit <sha>]                  C, test catalog update
tsel import   --ws <dir> --history history.json
tsel select   --ws <dir> --base <sha> --head <sha> --budget 900     pipeline A
tsel update   --ws <dir> --commit <sha> [--results results.json]    pipeline D, called by replay per commit
tsel train    --ws <dir>                                    refit on all merged runs, new model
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

Open: the relevance mechanism (option b needs a rating method in `Tagger`); the exact fixed score and `min_failures`; how registers and test cases are written in the NXP sources, which decides the `CodeAnalyzer` details; whether Qwen 4B tags well enough, which the replay will show; tags are assigned once per test in the thesis; the prototype re-tags a test when its code changes - decide whether to adjust the thesis or the tool.

## Build order

1. `types.py`, `ports/`, `registry.py`, `local_files`, `history_json`, contract tests for them.
2. `c_tree_sitter` on the mini C project; test catalog update (C).
3. `threshold_budget` and `fixed_score`; pipelines D (without training) and A end to end.
4. `history` and `static_graph` features, `xgboost`; training in D.
5. Pipeline B with metrics and baselines.
6. Base model, then `local_llama` and the `relevance` feature.

## Changed from the earlier plan

To be removed once settled.

- `tagged_at`, `first_seen_commit`, `content_hash`, `line` and `uses` dropped from the catalog.
- `CodeAnalyzer` works per file, with an immutable cache; models are versioned files.
- All stored data moved under one configurable location (`[store]`); runs have a `provisional` flag.
