# tsel: choosing tests under a time limit

For a code change in a C project, `tsel` estimates how likely each test is to fail and lists the tests to run within a time limit, most worthwhile first. It does not run tests. It is an offline command-line tool that works on a *workspace* folder; it learns from the test results you give it, and it works from the first change without any.

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU). It runs on Windows; nothing blocks a Linux version. It is built to show what the approach can do on small projects, not for production: see [Prototype and production](#prototype-and-production) and [Known limitations](#known-limitations).

## Quick start

```powershell
scripts\setup.cmd
```
```powershell
.\tsel.cmd init --ws C:\work\ws --repo C:\work\project
```

Edit `C:\work\ws\workspace.toml` (`sources`, `tests`), then:

```powershell
.\tsel.cmd add-tests --ws C:\work\ws
```
```powershell
.\tsel.cmd select --ws C:\work\ws --base <commit> --head <commit> --budget 600 --out C:\work\ws\campaign.json
```

`campaign.json` lists the tests to run, in order. Everything else: [MANUAL.md](MANUAL.md).

| Document | Content |
|---|---|
| this file | the technical documentation: architecture, pipelines, formulas, algorithms, settings |
| [MANUAL.md](MANUAL.md) | how to install and use it, copy-paste commands |
| [HANDBOOK.md](HANDBOOK.md) | all use cases: collecting history, tags, training, evaluating, running it day to day |
| [docs/data_flow.md](docs/data_flow.md) | the data passed between the modules, type by type |
| [examples/README.md](examples/README.md) | example projects and their generators |
| [docs/evaluation/](docs/evaluation/2026-12-05/summary.md) | measured results (this file holds none) |

In all diagrams: blue = stored data; thick arrow = write; dotted arrow = read; thin arrow = order or data passed; orange step = writes stored data.

**Contents:** [Architecture](#architecture) · [Pipelines](#pipelines) · [How a risk is made](#how-a-risk-is-made) · [Static analysis](#static-analysis) · [Tags and relevance](#tags-and-relevance) · [Model inputs](#model-inputs) · [Models and training](#models-and-training) · [Campaign builder](#campaign-builder) · [Exploration slice](#exploration-slice-optional) · [Evaluation](#evaluation) · [Workspace and settings](#workspace) · [All paths](#all-paths) · [Commands](#commands) · [Prototype and production](#prototype-and-production) · [Setup and repository layout](#setup-and-development) · [Known limitations](#known-limitations)

## Architecture

```mermaid
flowchart TD
  USER["Developer or CI"] -->|"tsel commands"| CLI["cli.py<br/>arguments and printing"]
  CLI --> PIPE["pipelines/<br/>A select, B replay, C add-tests,<br/>D update, train, evaluate"]
  CFG[("workspace.toml")] -.-> ASM["assembly.py + registry.py<br/>modules by name"]
  ASM --> PIPE
  PIPE --> PORTS["ports/<br/>interfaces"]
  MOD["modules/<br/>implementations"] -- implement --> PORTS
  MOD --> GIT["git repository<br/>(read only)"]
  MOD --> SRV["model server<br/>llama.cpp, local"]
  MOD --> XGB["XGBoost"]
  MOD ==> STORE[("Workspace data<br/>catalog, runs, rounds, models,<br/>state, cache")]
  HIST[("History file<br/>old results")] -.-> MOD
  RES[("Results file<br/>of one commit")] -.-> CLI
  DEF[("Default model<br/>models/default_c.bin")] -.-> MOD
  PIPE ==>|"campaign JSON"| OUT[("reports/")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class CFG,STORE,HIST,RES,DEF,OUT store
```

What happens for one change, in four layers:

| Layer | Question it answers | Section |
|---|---|---|
| static analysis | which tests use the code that changed, and how closely? | [Static analysis](#static-analysis) |
| tags (optional, language model) | which features does the change touch, which does each test check? | [Tags and relevance](#tags-and-relevance) |
| risk | how likely does each test fail? | [How a risk is made](#how-a-risk-is-made), [Models and training](#models-and-training) |
| campaign | which tests fit the time limit, in what order? | [Campaign builder](#campaign-builder) |

### Life of a project

```mermaid
flowchart LR
  INIT["init<br/>make workspace"] --> AT["add-tests<br/>catalog and tags"]
  AT --> START{"old results?"}
  START -- yes --> RP["replay<br/>predict + update<br/>over history"]
  START -- no --> SEL
  RP --> SEL["select<br/>campaign for a change"]
  SEL --> CI["CI runs the tests<br/>(outside tsel)"]
  CI -->|"results file"| UP["update<br/>record, retrain"]
  UP --> SEL
  UP -.-> TR["train<br/>nightly, with update --no-train"]
  SEL ==> RO[("Rounds")]
  RP ==> RO & RU[("Runs")] & MO[("Models")]
  UP ==> RO & RU & MO
  AT ==> CA[("Catalog")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class RO,RU,MO,CA store
```

### Design rules

Every part will be replaced later (static analysis, language model, risk model, storage), so:

1. Each **module** does one job behind a small **interface** (a `Protocol` in `ports/`).
2. Modules exchange only **plain data** (`types.py`: JSON-able dataclasses with `schema_version`). No tool-specific object (tree node, booster, HTTP response) crosses an interface.
3. **Pipelines** use interfaces only and have no logic of their own beyond calling modules in order.
4. Implementations are chosen **by name in `workspace.toml`**. Replacing one: a file in `modules/`, a line in `registry.py`, a line in the settings.
5. Every interface has a **contract test** run against every implementation.
6. One interface, one job, done completely. `RiskModel` (train, predict) is a deliberate exception. One adapter class may implement several interfaces.
7. Each round records name and version of every module used.

```mermaid
flowchart TD
  CLI["cli.py<br/>arguments and printing only"] --> PIPE["pipelines/<br/>call modules in order"]
  CFG[("workspace.toml")] -.-> ASM["assembly.py + registry.py<br/>pick implementations by name"]
  ASM --> PIPE
  PIPE --> PORTS["ports/<br/>interfaces"]
  MOD["modules/<br/>implementations"] -- implement --> PORTS
  PORTS -- exchange --> TYPES["types.py<br/>plain data"]
  MOD --> EXT["git, llama.cpp, XGBoost, files"]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class CFG store
```

Inside `pipelines/` the steps that several commands share are one function each:

```mermaid
flowchart TD
  CLI["cli.py"] --> ASM["assembly.py<br/>build_tools, build_history,<br/>build_experiment"]
  CLI --> CMD["select, update_after_merge, replay,<br/>add_tests, import_history, train, evaluate,<br/>explore (estimate)"]
  CLI --> FILES["results.py: results and campaign files<br/>workspace.py: tsel init"]
  CMD --> ANA["analysis.py<br/>analyse a change"]
  CMD --> INP["inputs.py<br/>input rows, LLM mode check"]
  CMD --> RSK["risks.py<br/>predict_risks (own, default or fixed score)"]
  CMD --> DEC["decide.py<br/>decide_campaign: gate, within, average, budget"]
  CMD --> EXP["explore.py<br/>draw, estimate"]
  ANA --> TOOLS["tools.py<br/>Tools: modules behind their interfaces"]
  INP --> TOOLS
  RSK --> TOOLS
  EV["evaluate.py runner"] --> EVS["evaluate_settings.py<br/>Setting, COMPARISONS"]
  EV --> EVF["evaluate_folds.py<br/>split_commits, split_blocks, Data"]
  EV --> SMP["samples.py, simulated.py, fractions.py"]
  EV --> RSK
  EV --> DEC
```

`select` and `evaluate` score the tests with the same `predict_risks` and choose the campaign with the same `decide_campaign`, so the two cannot drift apart.

### Modules and interfaces

| Interface | Job | Implementation |
|---|---|---|
| `VersionControl` | read commits, diffs, files | `git_cli` |
| `FileLister` | say which files are sources and tests | `globs`, `json` |
| `SourceParser` | one file → facts | `c_raw` (own parser of raw C, all `#if` branches), wrapped by `CachedParser` |
| `CodeIndexer` | facts → dependency graph | `graph` |
| `ChangeLocator` | find the changed entities | `by_hash` |
| `LlmClient` | answer a prompt | `local_llama` (any OpenAI-compatible server) |
| `Tagger` | assign tags | `llm_tagger`, wrapped by `CachedTagger` |
| `TagSetDrafter` | propose a tag set | not built (name `llm_drafter` is the registry default) |
| `RelevanceRater` | rate a test for a change with the model | not built |
| `CatalogStore`, `RunStore`, `RoundStore`, `ModelStore`, `CacheStore`, `StateStore` | keep one kind of data each | `local_files` (all six) |
| `HistorySource` | read old results | `history_json` |
| `SimulatedSource` | read simulated failing changes | `simulated_json` |
| `CatalogUpdater` | bring the catalog in line with the parsed tests | `sync` |
| `FeatureProvider` | compute one input group | on: `history`, `static_graph`, `relevance`, `change_scope`; off: `executed`, `change_labels`, `change_shape`, `test_side` |
| `InputBuilder` | join the groups into rows | `join` |
| `InputTransform` | rescale the inputs of one change | `commit_log_zscore`, `none` |
| `DurationProvider` | duration of each test | `run_statistic` |
| `HistoryGate` | split tests by history | `min_runs` |
| `RiskModel` | learn and predict risk | `xgboost`, `logreg` |
| `ColdStartScorer` | risk without a model | `fixed_score` |
| `RiskMerger` | merge the two risk lists | `union` |
| `TrainingSetBuilder` | make training rows | `from_rounds` |
| `ChangeGate` | decide "no functional change" | `entities_and_flag` |
| `CampaignBuilder` | choose tests in order | `threshold_budget` |
| `Evaluator`, `Baseline`, `Report` | measure, compare, present | `metrics`, `baselines` (`run_all`, `static_reach`, `random`, `shortest_first`, `failure_rate`, `recent_failure`), `tables` |
| `RunSnapshots` | keep what each step produced | `json_folder` |

Signatures are in `src/tsel/ports/` (the source of truth); every module also has `name` and `version`. The data types are in [docs/data_flow.md](docs/data_flow.md).

### Terms

| Term | Meaning |
|---|---|
| workspace | folder for one project: settings and, by default, all stored data |
| test case, test run | one test function; one execution of it on one commit |
| round | what the tool did for one change: changed entities, tags, inputs, risks, model version, thresholds, campaign |
| entity | named piece of C code: function, interrupt handler, macro, variable, type, register |
| tag | name of a feature or area of the project, from the workspace's tag set |
| base model | model trained on many components, which the own training continues |
| campaign | the chosen tests for a change, in run order |
| `B` | time budget of one call, in seconds |
| `r`, `d`, `o` | risk of a test (0-1); its duration; `overhead_s` |
| `theta_lo`, `theta_hi` | risk below: never chosen; at or above: always chosen |

## Pipelines

| | Command | Does | Writes |
|---|---|---|---|
| A select | `select` | choose tests for a change | round, caches |
| B replay | `replay` | A + D over old history | everything |
| C catalog | `add-tests`, part of D | update the test catalog | catalog, cache |
| D update | `update` | after a merge: catalog, results, model | everything |
| | `import` | record old results only | runs |
| | `train` | fit the model on the stored runs | models, state |
| | `evaluate` | measure on recorded history | its cache and report only |
| | `exploration` | estimate recall from explored runs | nothing |

### A. Select tests for a change

```mermaid
flowchart TD
  CH["1 Change (base, head)"] --> SA["2a Static analysis<br/>unchanged files from cache"] & LLM["2b Tags (LLM)<br/>skipped if [llm] enabled = false"]
  TR["Tests and their runs"] -- only older runs the tool did not choose --> HI["2c History"]
  SA --> IN["3 Inputs per test"]
  LLM --> IN
  HI --> IN
  IN -- tests with history --> M["4a Risk model<br/>own or default"]
  IN -- tests without history --> FS["4b Fixed score"]
  M --> RL["4 Risk list"]
  FS --> RL
  RL --> CB["5 Campaign: efficiency order,<br/>budget B or average mode"]
  IN -- durations --> CB
  CB --> OUT["Campaign"]
  CACHE[("Cache: file facts, LLM answers<br/>cache/")] <-.-> SA & LLM
  CAT[("Catalog<br/>catalog/")] -.-> LLM & TR
  RUNS[("Test runs<br/>test_runs.jsonl")] -.-> TR
  MODELS[("Models<br/>models/")] -.-> M
  STATE[("State pointer<br/>state.json")] -.-> M
  DEF[("Default model<br/>default_c.bin")] -.-> M
  ROUNDS[("Rounds<br/>rounds/")] -. earlier rounds, average mode .-> CB
  CB ==>|writes the round| ROUNDS
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  class CAT,CACHE,RUNS,MODELS,STATE,DEF,ROUNDS store
```

| # | Step | Modules |
|---|---|---|
| 1 | Diff of `base` to `head` (the two trees, not from the merge base) and the files of both | `VersionControl`, `FileLister` |
| 2a | Facts of the files (unchanged files from the cache), graphs, changed entities | `SourceParser`, `CodeIndexer`, `ChangeLocator`, `FeatureProvider` |
| 2b | Tags of the change; tests not in the catalog are tagged in memory. Skipped without the language model | `Tagger`, `FeatureProvider` |
| 2c | History inputs from runs older than the head commit | `RunStore`, `FeatureProvider` |
| 3 | One row per test found at `head`; duration = `duration_stat` of its recorded runs, else `default_duration_s` | `InputBuilder`, `InputTransform`, `DurationProvider` |
| 4 | Risks, see [How a risk is made](#how-a-risk-is-made) | `HistoryGate`, `RiskModel`, `ColdStartScorer`, `RiskMerger` |
| 5 | Campaign, see [Campaign builder](#campaign-builder) | `ChangeGate`, `CampaignBuilder` |

`select` writes only the round and the caches. The campaign is printed and saved as JSON; `--recall` marks it as prediction only ([Recall mode](#recall-mode)).

### B. Replay of old history

```mermaid
flowchart TD
  HF[("History file<br/>history.json")] -.-> L
  L["Commits of main, oldest first"] --> W["Warm-up: first commits,<br/>update only (as D)"]
  W --> P
  subgraph LOOP["for each commit"]
    P["1 Predict (as A, recall mode)"] --> D["2 Update (as D)"]
  end
  D -- next commit --> P
  D -- none left --> OUT["Trained model, rounds with predictions"]
  P ==>|writes| ROUNDS[("Rounds<br/>rounds/")]
  D ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE[("Cache: file facts, LLM answers<br/>cache/")] & ROUNDS
  D ==>|writes| RUNS[("Test runs<br/>test_runs.jsonl")] & MODELS[("Models<br/>models/")] & STATE[("State pointer<br/>state.json")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  class P,D writes
  class HF,CAT,CACHE,ROUNDS,RUNS,MODELS,STATE store
```

Walks the commits of main from the first to the last one in the history file: **predict (A, recall mode), then update (D)**, so every prediction is on unseen data. Needs a workspace without recorded runs. `--warmup N` only updates the first N commits (history and catalog build-up); commits without runs are never predicted. `--train-every N` trains after every N-th commit with results. It is the way to get a trained model from old results, since training needs rounds with inputs.

`replay` records predictions in the rounds but measures nothing; measuring is `tsel evaluate`. With [`explore_share`](#exploration-slice-optional) above 0 it simulates selection instead: only the results of the chosen and drawn tests are kept.

`import` only stores the results, so failure history and durations are known; it makes no rounds and so no training data.

### C. Update the test catalog

```mermaid
flowchart TD
  CM["Commit (default: tip of main)"] --> P["1 Find test cases<br/>and what each uses"]
  P --> CMP["2 Compare with the catalog"]
  CMP -- new or changed code --> TAG["Tag with the LLM<br/>(not if [llm] enabled = false)"]
  CMP -- tagged_by person --> KEEP["Keep tags"]
  CMP -- not found --> OFF["active: false"]
  TAG --> SAVE["3 Save entries"]
  KEEP --> SAVE
  OFF --> SAVE
  CACHE[("Cache: file facts, LLM answers<br/>cache/")] <-.-> P & TAG
  STATE[("State pointer<br/>state.json")] -.-> CMP
  TAGS[("Tag set<br/>catalog/tags.yaml")] -.-> TAG
  CAT[("Catalog<br/>catalog/tests.yaml")] -.-> CMP
  SAVE ==>|writes| CAT
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  class SAVE writes
  class CACHE,STATE,TAGS,CAT store
```

1. `SourceParser` lists the test cases and what each uses.
2. `CatalogUpdater`: new tests, and tests whose code changed, are tagged. Tags with `tagged_by: person` are never overwritten.
3. Tests not found get `active: false`, reappeared ones `active: true`. Nothing is deleted.

Later (not built): if many tests fit no tag, draft a revised tag set for a person to check.

### D. Update after merge

```mermaid
flowchart TD
  IN["Merged commit, its test results"] --> AN["1a Static analysis"] & C["1b Update test catalog"]
  AN --> REC["2 Record round and results"]
  C --> REC
  REC --> T["3 Train model, set state"]
  AN ==>|writes| CACHE[("Cache: file facts, LLM answers<br/>cache/")]
  C ==>|writes| CAT[("Catalog<br/>catalog/")] & CACHE
  REC ==>|writes| ROUNDS[("Rounds<br/>rounds/")] & RUNS[("Test runs<br/>test_runs.jsonl")] & CACHE
  T ==>|writes| MODELS[("Models<br/>models/")] & STATE[("State pointer<br/>state.json")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  classDef writes fill:#ffd8a8,stroke:#e8590c,color:#000
  class AN,C,REC,T writes
  class CAT,CACHE,ROUNDS,RUNS,MODELS,STATE store
```

| # | Step | Writes |
|---|---|---|
| 1a | Analyse the commit against its first parent | cache |
| 1b | Update the catalog (C) | catalog |
| 2 | Keep the round `select` made for this commit, so training sees the inputs at decision time; else build the inputs now. Record the results | rounds, runs |
| 3 | Train on all rounds and runs; set the state | models, state |

- A run counts as chosen by the tool if the commit's round has a non-recall campaign containing the test and the results are not a full run.
- A commit not on main: results are stored `provisional` and are neither history nor training data; catalog and state do not change.
- Results of a commit older than the last analysed one change neither catalog nor pointer.
- Training happens only if results were recorded for a commit on main (`--no-train` skips it).

## How a risk is made

### Scores

| Score | What it is |
|---|---|
| relevance (language model + arithmetic), 0-1 | how much the tags of the change and of a test overlap. A model input, not a failure probability. Absent [without the language model](#without-the-language-model) |
| risk `r(t)`, 0-1 | estimated probability that test `t` fails on this change. `theta_lo`, `theta_hi` apply to it |
| fixed score, 0-1 | hand-set score from static analysis and relevance (static analysis alone without the language model). Stands in for the risk where no model can be used. Not a probability |
| efficiency (campaign builder) | by default `r / (d + o)`: risk per second. `d` = test duration, `o` = `overhead_s` (default 0.5 s: start, setup, result handling) |

The overhead is used in the score only. Budgets and reported times are real durations.

### From inputs to risk

```mermaid
flowchart TD
  CTX["ChangeContext<br/>diff, entities, index, tags, older runs"] --> G1["history<br/>5 columns"] & G2["static_graph<br/>16 columns"] & G3["relevance<br/>4 columns"] & G4["change_scope<br/>1 column"]
  CTX -.-> G5["opt-in groups:<br/>executed, change_labels,<br/>change_shape, test_side"]
  G1 & G2 & G3 & G4 & G5 --> J["join: one row per test"]
  J --> FS["fixed score<br/>(own formula)"]
  FS -->|"column fixed_score"| T["join + 27 columns"]
  J --> T
  T --> TF["InputTransform<br/>z-score of the graph columns<br/>(the model's own, for the model only)"]
  TF --> GATE{"HistoryGate"}
  GATE -- "model scores" --> MD["default or own model"]
  GATE -- "no history" --> FS
  MD --> RL["risk list"]
  FS --> RL
  RL --> ROUND[("Round: inputs as computed<br/>rounds/")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class ROUND store
```

### Which risk a test gets

```mermaid
flowchart TD
  Q1{"Own model exists and<br/>history has at least<br/>min_failures failures?"}
  Q1 -- no --> Q2{"default model on?"}
  Q2 -- yes --> DEF["Default model<br/>all tests"]
  Q2 -- no --> FIX["Fixed score<br/>all tests"]
  Q1 -- yes --> Q3{"Test has at least<br/>min_runs history runs?"}
  Q3 -- yes --> OWN["Own model"]
  Q3 -- no --> FIX2["Fixed score"]
  DEF --> RL["Risk list"]
  FIX --> RL
  OWN --> RL
  FIX2 --> RL
```

| Situation | Risk comes from |
|---|---|
| no own model yet, or fewer than `min_failures` failures in the history | default model, all tests (fixed score if the default model is off) |
| own model, test with at least `min_runs` history runs | own model |
| own model, test with fewer runs | fixed score |

"Failures in the history" counts failed runs of commits on main that the tool did not choose (`[risk] min_failures`, default 10).

### Cold start and the default model

```mermaid
flowchart LR
  S0["New workspace<br/>no runs, no model"] -->|"select"| R0["default model scores<br/>(fixed score if off or no LLM)"]
  S0 -->|"replay or update<br/>with results"| S1["own model exists,<br/>fewer than min_failures failures"]
  S1 --> R1["default model still scores"]
  S1 -->|"failures reach min_failures"| S2["own model scores tests with<br/>at least min_runs runs;<br/>fixed score the rest"]
  S2 -->|"more results"| S2
  DM[("default_c.bin<br/>+ default_c.json")] -.-> R0 & R1
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class DM store
```

The default model is a small XGBoost model shipped with the tool. It gives a first ranking on a new project before any failure is known.

| | |
|---|---|
| Files | `src/tsel/models/default_c.bin` (XGBoost), `default_c.json` (its metadata) |
| Used | until the workspace has its own model **and** `min_failures` (10) failures |
| Setting | `[risk] default_model`: `"builtin"` (default), path to another `.bin` with a `.json` beside it, `""` = off |
| Trained | with the `cooccurrence` relevance on the older commits of the cJSON and rtdrive examples (`tools/default_model_study.py`); every training row twice, once as it is and once with the history columns blank, each copy at half weight, so it also works without history |
| Inputs | all 27 columns except the history ones (passed as missing); the model's own `input_transform` is applied |
| Not | the base of the own training (that is `[risk] base_model`, empty by default) |
| In rounds and campaigns | `model_version` is `"default"` |
| Retrain | `python tools/default_model_study.py --project NAME WS HISTORY [--project ...] --out DIR --save-default FILE` |

Keep `[relevance] formula = "cooccurrence"` while the shipped model is in use: it was trained with that column.

### Without the language model

`[llm] enabled = false` runs the whole tool without the language model: no server, no tags, faster. It works for the fixed score and for the trained model alike. `true` is the default.

```mermaid
flowchart TD
  SW{"[llm] enabled"}
  SW -- true --> TG["Tagger: tags of tests and changes<br/>needs the model server"]
  TG --> REL["relevance group<br/>4 columns"]
  TG --> FLAG["'no functional change' flag"]
  SW -- false --> NOTAG["no tagger, no server,<br/>no tag columns"]
  NOTAG --> STAT["static_graph, history,<br/>change_scope, fixed_score"]
  REL --> MODEL["Inputs per test"]
  FLAG --> MODEL
  STAT --> MODEL
  MODEL --> FS["Fixed score<br/>static part only if off"]
  MODEL --> XGB["Own model<br/>trained on the columns present"]
  CACHE[("LLM answers<br/>cache/")] <-.-> TG
  CAT[("Catalog: tags<br/>catalog/")] -.-> TG
  XGB ==>|column names recorded| MODELS[("Models<br/>models/")]
  MODEL ==>|inputs and used modules| ROUNDS[("Rounds<br/>rounds/")]
  ROUNDS -. mode of every round checked .-> SW
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class CACHE,CAT,MODELS,ROUNDS store
```

| Part | With `enabled = false` |
|---|---|
| Server | never asked; `tsel llm start` is not needed |
| `add-tests`, `update` | tests get no tags; a person can still edit tags, they are not used |
| Inputs | `relevance` group (columns 22-25) and `change_labels` are left out: 23 columns; the rest of `[modules] features` stays |
| Fixed score | the static part alone: `1 / distance_min`, 0 if not reached |
| "No functional change" | decided by the changed entities only; no flag from the model |
| Default model | `builtin` is off, it reads tag columns. The fixed score scores all tests until the own model and `min_failures`. A `default_model` file that reads tag columns is an error |
| Own model | trained on the columns present; its column names are stored with it |
| `evaluate` | same switch |

**One mode per workspace.** Rounds record whether a tagger was used. `select`, `update` (with training) and `train` stop with an error if a stored round, or the current model, is of the other mode. To switch, use a new workspace (`tsel init`) and import the history again. Models of both modes never mix.

Why it can be used: [llm_ablation.md](docs/evaluation/2026-12-05/llm_ablation.md).

## Static analysis

Own analysis of raw C, before preprocessing, over all build configurations. No compiler, no build system, no coverage run. It answers: which entities changed, and which tests use them?

```mermaid
flowchart TD
  FILES["Source and test files<br/>at a commit (git)"] --> LEX["lexer<br/>tokens, no comments"]
  LEX --> PRE["preprocessor lines<br/>every #if branch kept,<br/>macros recorded, not expanded"]
  PRE --> DECL["declarations<br/>cut into functions, variables,<br/>types, macro invocations"]
  DECL --> ENT["entities: key, kind, hash<br/>mentions: what each uses"]
  FW["test framework adapters"] --> TST["test cases and what<br/>each of them runs"]
  DECL --> TST
  ENT --> FF["FileFacts per file"]
  TST --> FF
  CACHE[("Cache: file facts<br/>cache/")] <-.-> FF
  FF --> GR["graph: link mentions to entities<br/>edge user → used entity"]
  GR --> IDX["CodeIndex: references, referenced_by,<br/>test_map (entity → tests)"]
  OLD["facts of the base commit"] --> LOC
  FF --> LOC["by_hash: changed entities<br/>(hash differs, added, removed)"]
  IDX --> REACH["reverse walk from changed entities<br/>to tests"]
  LOC --> REACH
  REACH --> COLS["static_graph columns"]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class CACHE store
```

**Facts (`c_raw`).** For each file: entities (key, kind, hash of the token text, so moved or reformatted code is unchanged), the names each mentions, the test cases with what they use, warnings. A file that cannot be read gives the facts that could be read and a warning; the parser does not raise.

- **Entity kinds:** function, interrupt handler (`isr`), macro, variable, type, macro invocation, register.
- **Key:** the name; functions add parameter types, `static` ones their file. Parameter names and top-level `const` do not count, array parameters equal pointers.
- **Preprocessor:** conditions are never evaluated (only a literal `#if 0` is dead); every branch counts, so the result is the union of all build configurations. Where a branch is only a fragment (two function heads with one shared body), the file is read once per branch. An entity also mentions the names in the conditions of the blocks around it, since what stands there depends on them. Include guards are ignored.
- **Mentions:** a call, read, write, address-of or type use. Parameters, local variables and member names are not references.
- **Interrupt handlers:** names matching `isr_patterns`, or marked with `__interrupt`, `__irq`, `interrupt`.
- **Registers:** an object-like macro whose body is `((T *)ADDR)` (`cast`) or `(&object)` (`address`), see `register_block_forms`; `REG.member` mentions link to it.

**Graph (`graph`).** Edges point from the user to the used entity; kinds: `calls`, `reads`, `writes`, `refers`, `uses_macro`, `uses_type`. A name resolves to a `static` entity of the same file first, else to every non-static entity of that name (and statics defined in headers); statics of other `.c` files are invisible, except to a test file, which may include a `.c` file. A call is matched by the number of arguments where several functions share a name. A call that resolves to nothing is listed as `unresolved` with the reason. Test code is not part of the graph: what a test file's own code uses is attached to the tests (`test_map`).

**Changed entities (`by_hash`).** Entities of the old and the new files, by key: changed if the hash differs, added, or removed (a removed entity counts as it was). Lines do not matter. Only the files of the diff are compared.

**Tests and what they use.** A test uses what its function and the helpers of its file that it calls use. A test is found by a framework adapter (below); the test → code mapping is rebuilt for every change and nothing about it is stored in the catalog.

**Reach.** From the changed entities the reverse graph is walked breadth first: the changed entity has distance 1, its users 2, and so on. A test's distance is that of the nearest entity it uses; `0` if the test itself changed. The number of paths is counted on the graph with each cycle (strongly connected component, Tarjan) as one node, so it stays finite. The columns derived from it are in [Model inputs](#static_graph-inputs).

**Cosmetic changes.** Before any model call, changed lines that are only comment or blank are dropped, and groups of removed and added lines with the same tokens (differing in whitespace, comments or redundant parentheses around a whole expression) are cosmetic. A change with only such edits in `.c` and `.h` files is "no functional change" without asking the model.

### Source files, test files, test frameworks

`globs` (default) takes `sources` and `tests` of `[project]`; a file matching both is a test. `[modules] files = "json"` reads `[project] file_list` (default `files.json` in the workspace), e.g. written by a script that reads CMake:

```json
{"sources": ["src/pwm.c", "src/pwm.h"], "tests": ["test/test_pwm.c"]}
```

That list is the same for every commit. Test cases are looked for in test files only (`code/c_raw/frameworks/`). A test id is `<file>::<name>`.

| Adapter | Recognises | Name |
|---|---|---|
| `run_macro` | `RUN_TEST(f)` and other `test_run_macros` (Unity, greatest, rtdrive) | `f` |
| `unity` | `TEST_CASE(values)` before a function, `TEST(group, name)`, `IGNORE_TEST`, `TEST_CASE("title", "[tag]")` | function, `group.name`, title |
| `ztest` | `ZTEST`, `ZTEST_USER`, `_F`, `_P`; the functions of `ZTEST_SUITE` count as used | `suite.name` |
| `cunit` | `CU_ADD_TEST`, `CU_add_test`, `CU_TestInfo` tables | function |
| `check` | `START_TEST(name)` | `name` |
| `cmocka` | `cmocka_unit_test*(f)` | `f` |
| `criterion` | `Test`, `ParameterizedTest`, `Theory` | `suite.name` |
| `plain` | functions matching `plain_test_pattern` (default `*`), optionally under `plain_test_folders`, except `main`, set-up hooks and helpers used by other functions; a file with only `main` is one test. Only where no other adapter found a test | function |

`test_frameworks = ["auto"]` (default) is all but `plain`. Not built: acutest and MinUnit tables, C++ frameworks (`c_raw` does not read C++), test names from recorded results (JUnit XML, TAP, CTest).

## Tags and relevance

The language model only assigns tags; arithmetic compares them. Everything in this section is off with `[llm] enabled = false`.

```mermaid
flowchart TD
  DIFF["Diff of the change"] --> F["Cosmetic-hunk filter<br/>no model"]
  F -- nothing left --> NF["No tags,<br/>no functional change"]
  F --> AREA["1 Area question<br/>grouped tag sets only"]
  TAGS[("Tag set<br/>catalog/tags.yaml")] -.-> AREA & Q
  AREA --> Q["2 Tag question<br/>main, slight, no functional change"]
  Q --> SIB["3 Sibling-tags question<br/>added as slight"]
  SIB --> CT["Tags of the change"]
  CT --> OV["Overlap formula<br/>cosine, coverage or cooccurrence"]
  TT[("Tags of each test<br/>catalog/tests.yaml")] -.-> OV
  RUNS[("Earlier runs and<br/>tags of earlier changes")] -.-> OV
  OV --> REL["relevance per test"]
  CACHE[("LLM answers<br/>cache/")] <-.-> AREA & Q & SIB
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class TAGS,TT,CACHE,RUNS store
```

1. **Tests are tagged before any pull request** (`tsel add-tests`, pipeline C). Tags are stored in the catalog.
2. **A change is tagged once** from its diff, with the "no functional change" flag. A test that is new in the change is tagged in memory only.
3. **Strengths:** 0 (not touched), 0.5 (`slight`) or 1 (`main`). The model picks a level by name, never a number. Stored as `tags` (all above 0) and `slight` (those at 0.5).
4. **Only tags of the set count.** On an unknown name or unreadable answer the model is asked again, up to twice, then unknown names are dropped. Two answers are questioned once: a copy of 12 or more neighbouring tags of the list, and no tag for a change said to be functional.
5. **Tags name functionality** (features, areas), not test levels, tooling, build or kinds of change.
6. **A test is tagged from its own code:** its function and the functions of its file that it uses (plus `setUp`, `tearDown`), not the whole file.
7. **New tags need a person.** When tagging a test the model may suggest a tag outside the set; it is stored in the catalog field `suggested_tags` and not used until a developer adds it to `tags.yaml` and to the test's `tags`. Changes never suggest tags.

### Tagger (`llm_tagger`, version 8)

Local model: Qwen3.5 4B (Q4_K_M), temperature 0, thinking off. Answers are cached.

| Step | When |
|---|---|
| Cosmetic-hunk filter (no model), `.c`/`.h` files only | every change |
| 1. Area question: which groups of tags does the code concern? | tag set where every non-general, non-platform tag has a `group`, at least two groups |
| 2. Tag question over those groups plus `general` and `platform` tags (all tags if no groups) | always |
| 3. Sibling-tags question: which of the other tags of the chosen groups does the change also touch? Added as `slight` | changes only, tags with `group` |

So a change costs one model call with a flat tag set and up to three with a grouped one (plus retries). The diff is cut to 16,000 characters; a cut change is never "no functional change".

### Relevance formulas

`[relevance] formula`: [`cooccurrence`](#co-occurrence) (default), `cosine` or `coverage`. Tags of category `general` are left out of all three (they enter through `aspect_risk`). Missing if the tagger is off, or the change or the test has no tags. Notation: `s_C(x)`, `s_T(x)` strengths (0, 0.5, 1) of tag `x` for the change and the test.

**Rarity weight** (`cosine`, `coverage`): `w(x) = ln(1 + N / n(x))`, `N` = tagged tests, `n(x)` = those with tag `x`. A tag most tests carry says little. Change tags that no test carries are left out.

**`cosine`:**

`relevance = Σ s_C s_T w² / (sqrt(Σ (s_C w)²) · sqrt(Σ (s_T w)²))`

**`coverage`:** how much of the change's tags the test has. A test without tag `x` but with another tag of `x`'s `group` counts `s_T(x) = 0.25`; groups of `general` and `platform` tags give no credit.

`covered = Σ w s_C s_T / Σ w s_C` over the change's tags

| Test | relevance |
|---|---|
| has at least one of the change's tags | `0.3 + 0.55 · covered`, plus 0.15 if it has all of them |
| shares only groups | `0.15 ·` (share of `Σ w s_C` whose group it shares) |
| otherwise | 0 |

The constants were set by hand, not fitted.

**`aspect_risk`** (the same for all tests of a change): the number of risky general aspects among the change's tags, a slight one counting 0.5. Risky aspects: `boundaries_limits`, `numeric_precision`, `memory_buffers`, `indexing_iteration`, `state_lifecycle`, `timing`, `interrupts_callbacks`.

### Co-occurrence

`[relevance] formula = "cooccurrence"`. The tags are the same; the comparison is learned from the history instead of set by hand. There is no training step: counting and a lookup.

```mermaid
flowchart LR
  RUNS[("Runs before<br/>the change")] --> CNT["Count per (change tag, test):<br/>runs and failures"]
  RND[("Tags of the earlier<br/>changes, in the rounds")] --> CNT
  CNT --> RATE["Pair rate (a, b)<br/>(fails + 20 p0) / (runs + 20)"]
  CT["Tags a of the change"] & TT[("Tags b of the test")] --> PAIRS["all pairs a x b"]
  RATE --> PAIRS --> TOP["mean of the<br/>3 highest rates"] --> REL["relevance"]
  CNT -. "under 30 failures counted" .-> OV["overlap formula<br/>cosine"] -.-> REL
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class RUNS,RND,TT store
```

1. **What is counted:** for every earlier commit that has tags, every test that ran, and every tag `a` of that commit: one run, and one failure if the test failed. A test tag `b` takes the runs and failures of all tests that carry `b`. Runs the tool chose and runs of commits outside main are not counted (as for the history inputs).
2. **Smoothing:** `rate(a, b) = (failures + 20 · p0) / (runs + 20)`, `p0 = (all failures + 0.1) / (all runs + 10)` over all earlier runs. A pair seen a few times stays near `p0`; a pair never seen is `p0`.
3. **Value:** the mean of the 3 highest rates among the pairs (tag of the change, tag of the test). So one strong pair counts, and a test that shares no tag with the change can still score high if its tags failed under the change's tags before.
4. **Example:** earlier changes tagged `timing` made tests tagged `adc` fail in 6 of 30 runs and `p0` is 0.01: the pair rate is (6 + 0.2) / (30 + 20) = 0.124, far above `p0`. A new `timing` change then gives `adc` tests a high value.
5. **Earlier history only:** the counts use the runs older than the change and the tags of the changes of those runs (stored in their rounds), never the change itself or anything later. The counts are not stored apart; they are counted from the runs and rounds, and a repeated selection only counts the new runs.
6. **Cold start:** until the earlier runs hold 30 failures under tagged changes, the column holds the `cosine` overlap. A change or test without tags has no value, as with the other formulas. Columns 23-25 are unchanged.
7. **Switching:** the column then means something else. Rounds and models made with another formula keep their values (new workspace and `replay`, as for a new tagger).

It needs no hand-set constants and is the only tag score that also ranks tests that share no tag with the change. How it compares with the overlap formulas: [learned_relevance.md](docs/evaluation/2026-12-06/learned_relevance.md).

## Model inputs

One row per (change, test) pair, **27 columns** with the default groups (`src/tsel/modules/features/`). A missing value stays missing; XGBoost handles it. No column names a test, file or tag, so the tag set can be edited at any time. A group is switched off by removing it from `[modules] features`; `[llm] enabled = false` drops the groups that need the language model (`relevance`, `change_labels`).

| # | Column | Group | Meaning |
|---:|---|---|---|
| 1 | `failure_rate_last_20` | `history` | (failures + 1) / (runs + 2) over the last 20 runs of the test; missing without runs |
| 2 | `failure_rate_last_100` | `history` | the same over the last 100 runs |
| 3 | `runs_last_7_days` | `history` | runs of the test in the last 7 days |
| 4 | `runs_last_28_days` | `history` | runs of the test in the last 28 days |
| 5 | `commits_since_failure` | `history` | commits of main since the test last failed; missing if never |
| 6 | `static_path` | `static_graph` | 1 if any changed entity reaches the test in the dependency graph |
| 7-9 | `distance_min`, `_median`, `_max` | `static_graph` | shortest path from changed entity to test (1 = used directly, 0 = the test itself changed) |
| 10-12 | `tree_size_*` | `static_graph` | entities that depend on the changed entity, directly or indirectly |
| 13-15 | `max_outdegree_*` | `static_graph` | most entities used by one entity on a shortest path |
| 16-18 | `paths_*` | `static_graph` | number of different paths to the test (capped at 10^15) |
| 19-21 | `interface_paths_*` | `static_graph` | `paths`, or 0 if the changed entity is `static` |
| 22 | `relevance` | `relevance` | tag overlap of change and test, or its co-occurrence score; see [Relevance formulas](#relevance-formulas) |
| 23 | `tag_change_count` | `relevance` | number of tags of the change (without general aspects) |
| 24 | `tag_test_count` | `relevance` | number of tags of the test (without general aspects) |
| 25 | `aspect_risk` | `relevance` | how many risky general aspects the change has, a slight one counting 0.5 |
| 26 | `change_scope` | `change_scope` | 0 one function, 1 one module (files of one name), 2 more |
| 27 | `fixed_score` | always added | the [fixed score](#fixed-score) |

- The history windows and days are settings (`[[history.variant]]`); columns 1-4 are named after them.
- Columns 7-21 summarise (min, median, max) the changed entities that reach the test; all missing when none does.
- Columns 23, 25, 26 are the same for every test of a change. They shift the risk of the whole change, which average mode turns into more or less test time for it.
- Duration is not an input.
- Rounds store the inputs as computed. The model sees them after its `input_transform`.

### Pre-processing

`[modules] input_transform`, default `commit_log_zscore`, after the Google study (Mehnaz et al., 2026), on columns 7-21: per change and column, over the reached tests,

`x' = (log10(1 + x - min x) - mean) / sd`

(the mean and the population standard deviation of the logs; a constant column becomes 0). `none` switches it off.

- Only the model sees the transformed numbers. Rounds and the fixed score keep the computed ones.
- A model records its transform and is used with it. After changing the setting, run `tsel train`.

### Opt-in input groups

Built, off by default; add the name to `[modules] features` to use one. Changing the groups changes the columns: run `tsel train`, and compare with `tsel evaluate`.

| Group | Columns | Source |
|---|---|---|
| `executed` | `executes_changed_function` (1 / 0, missing without an entry) | function-level coverage measured outside the tool, kept in `coverage.json` beside `workspace.toml`: `{commit sha: {test id: 0 or 1}}` |
| `change_labels` | `kind_<k>` for the 13 kinds (`logic_fix`, `new_behaviour`, `refactor_no_behaviour`, `constant_or_config`, `error_or_validation`, `timing_or_interrupt`, `interface_change`, `memory_or_resource`, `build_or_preprocessor`, `test_only`, `comment_or_format_only`, `other`, `unsure`), `label_behaviour` | one more model call per change; needs the language model |
| `change_shape` | `chg_function`, `chg_macro`, `chg_variable`, `chg_type`, `chg_isr`, `chg_register`, `chg_public`, `chg_static`, `chg_lines_added`, `chg_lines_removed`, `chg_files`, `chg_directories`, `chg_edits_condition`, `chg_edits_constant`, `chg_edits_operator`, `chg_edits_call_or_return` | the diff and the changed entities, no model |
| `test_side` | `test_level` (unit 0, driver 1, integration 2, system 3, from the folder), `test_duration_s`, `test_runs`, `test_failures`, `test_failed_last` | the test's folder and its older runs |

### History inputs

- Computed on demand from `test_runs.jsonl`, only from runs older than the change.
- **History = runs the tool did not choose** (`selected_by_tool: false`), of commits on main. This avoids a feedback loop. `min_runs` and `min_failures` count the same runs.
- Runs chosen by the tool are still training labels and may give durations.
- A test that did not run gets no line.
- `commits_since_failure`: for each earlier failing run, the number of commits of main between its commit and the change (the commit before the change = 1); the smallest. A commit not on main counts as the newest listed commit run before it.

**The tool's history is not the tests' real history.** It knows only results given to it by `tsel update --results`, `tsel import` or `tsel replay`.

**History variants to compare** (starting default above; choose on older commits, report on the rest): failure rate over the last 5, 10, 20, 50, 100, 200 runs, or over 7 and 28 days; runs in the past 7 and 28 days; time since the last failure in commits or days; later raw run count, time since last execution, similarity to past failing changes.

**Tests with little history** (fewer than `min_runs` runs), variants compared by `tsel evaluate` (try 20):

| Variant (`little`) | Such a test | Models |
|---|---|---|
| `bypass` (current rule) | skips the model, gets the fixed score | XGBoost, logistic regression |
| `empty` | goes through the model, failure rates missing | XGBoost |
| `median`, `mean` | goes through the model, failure rates filled from tests with enough history; extra column `history_runs` | XGBoost, logistic regression |

- Aim of the last two: such a test is judged by static analysis and relevance; a few passes on unrelated changes should not make it look safe.
- XGBoost learns which way a missing value goes only if training rows with missing history exist. Logistic regression needs a filled value.
- Filled values come only from the history at the time of the change.

### `static_graph` inputs

Call-graph features of the Google study. An edge goes from user to used entity, so a change is followed backwards (`referenced_by`) to the tests (`test_map`). All edge kinds count. A cycle counts as one point. A removed entity is followed in the graph from before the change.

Per changed entity `e` and reached test `t`:

| Measure | Definition |
|---|---|
| `distance` | entities on the shortest path from `e` to `t` (`e` = 1); 0 if `t` itself is the changed code |
| `tree_size` | entities that depend on `e`, directly or not (without `e`) |
| `max_outdegree` | the largest number of entities used by one entity on any shortest path from `e` to `t` |
| `paths` | number of different paths from `e` to `t`, a cycle counted as one node, at most 10^15 |
| `interface_paths` | `paths` if `e` is not `static`, else 0 ("not `static`" stands in for "public"; header declarations are not recorded) |

Each measure is summarised as minimum, median and maximum over the changed entities that reach `t`.

| Study feature | Here |
|---|---|
| shortest path distance, tree size, max outdegree, path enumeration | built |
| interface sensitivity | built, as above |
| static vs. runtime paths, affectedness, dynamic call intensity, relative call weight | not built: need execution traces, hard on target hardware (the `executed` group is a coarse substitute for the first) |

## Models and training

### Fixed score

A hand-set score that needs no history and no training; it stands in for the risk where there is no model. It is the mean of the parts present:

`fixed = mean( 1 / max(1, distance_min), relevance )`

- The static part is `1 / max(1, distance_min)`, 0 if no changed entity reaches the test, missing if there is no `static_path` value.
- A missing part is left out; with neither the score is 0.
- Without the language model it is the static part alone.
- It is also the last column of the inputs, so the model gets it too.

### Risk models

| | `xgboost` (default) | `logreg` (comparison) |
|---|---|---|
| Kind | gradient-boosted trees | logistic regression, L2 penalty `C = 1` |
| Missing values | handled by the trees | filled with the training median, plus an "is missing" input for columns that had gaps; inputs scaled to mean 0, deviation 1 |
| Parameters | 100 trees per training, depth 4, eta 0.1, `lambda` 1, `min_child_weight` 1, `hist`, one thread, seed 0 | `max_iter` 1000 |
| Base model | the new trees are added on top of `[risk] base_model` | cannot continue; `base_model` must be empty |

Both give `r = 1 / (1 + e^-z)`, `z` the log-odds. XGBoost: `z` = start value `ln((F + 1) / (P + 1))` (`F`, `P` = weights of failed and passed training rows) + the output of the trees; with a base model the stages add up. Logistic regression: `z` = intercept + weighted sum of the scaled inputs. Training with only failures or only passes gives the start value alone. Class weight is `none` (`balanced`, failures weighing as much as passes, is only compared in `tsel evaluate`; the odds are corrected afterwards so `r` stays a probability). A saved model is JSON with the names of the columns each stage reads, so rows are matched by name. The risk of a test is a rough probability, not a calibrated one.

### Training set

`from_rounds`: one row per round and test that ran on that commit; "failed once" = failed. Runs chosen by the tool count (real outcomes). Only commits on main; provisional runs are left out. Columns are those of the newest round. Rows are those of the rounds, with the inputs of decision time, transformed as the model's `input_transform` says.

| Row | Weight |
|---|---|
| a real run | 1 |
| a simulated change's run | `[risk] simulated_weight` (default 0.5) |
| an explored run | `1 / p`, at most `explore_max_weight` (default 20), see [Exploration slice](#exploration-slice-optional) |

**Simulated failing changes** (`[risk] simulated`, off by default) add training rows, up to `simulated_share` (0.25) of real + simulated commits. Only those made from a commit with recorded runs; their runs are never recorded, so they are no history and do not count towards `min_failures`. Their commits must be in the repository.

Training runs after every `update` with results for a commit on main, or with `tsel train`. Each training makes a new model version (`models/0001.bin` + `.json`, never overwritten) and moves the pointer in `state.json`.

## Campaign builder

`threshold_budget`. Input: the risk `r` and the duration `d` of each test, the budget, `theta_lo`, `theta_hi`. Output: the chosen tests in run order (decreasing efficiency).

```mermaid
flowchart TD
  RK["risks, durations"] --> NF{"no functional change?<br/>no changed entity and<br/>(flag, if the tagger is on)"}
  NF -- yes --> GATE["only tests with<br/>r ≥ gate_risk"]
  NF -- no --> MODE{"--budget given?"}
  MODE -- yes --> FIX["fixed budget B"]
  MODE -- no --> AV["average mode"]
  FIX --> BUILD["threshold_budget"]
  AV --> ENOUGH{"at least 10 earlier rounds?"}
  ENOUGH -- no --> SMALL["budget = target_share x<br/>suite time of this change"] --> BUILD
  ENOUGH -- yes --> LAM["tune the threshold λ<br/>on the last window rounds"] --> BUILD
  GATE --> CAMP["Campaign"]
  BUILD --> CAMP
  CAMP --> EXPL{"explore_share > 0 and<br/>not recall, not no-change?"}
  EXPL -- yes --> DRAW["draw random unchosen tests"] --> OUT["Campaign + exploration"]
  EXPL -- no --> OUT
  ROUNDS[("Earlier rounds<br/>rounds/")] -.-> LAM
  OUT ==> ROUND[("Round<br/>rounds/")]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class ROUNDS,ROUND store
```

### Efficiency

With `c = d + o` (`o` = `overhead_s`, default 0.5; used in the score only, never in the budget or reported times):

| `score` | efficiency | `exponent` |
|---|---|---|
| `linear` (default) | `r / c` | not used |
| `duration_power` | `r / c^p` | `p`, 0 to 8 (`p = 0` ranks by risk alone) |
| `risk_power` | `r^k / c` | `k`, 0 to 8 |
| `hazard` | `-ln(1 - r) / c^p` | `p`; `r` is capped at 1 − 10^-6 |

`score`, `exponent` and the stretch settings are not in the template; add them to `[campaign]` to change them.

### Rules (`threshold_budget`)

- Tests with `r ≥ theta_hi` always run; their time comes out of the budget first.
- Tests with `r < theta_lo` never run.
- **Fixed budget** (`--budget B`): `left = B − Σ d` of the always-run tests. Tests with `theta_lo ≤ r < theta_hi` are taken in order of efficiency while they fit in `left` (a test that does not fit is skipped). If the single test of highest risk that fits has a risk above the sum of the risks of those chosen, that single test is taken instead.
- **Stretch** (`stretch`, `stretch_risk`; fixed budget only): a test with `r ≥ stretch_risk` may take the time `stretch · B` past `B`. Default `stretch = 0`: never past the budget.
- **No functional change** (no changed entity, and the model's flag if the tagger is on): only tests with `r ≥ gate_risk` run, as a second line of defence in case the flag is wrong. `gate_risk` above 1 = off.
- Tests run in decreasing efficiency (ties by test id). Smoke tests that must always run belong to the CI pipeline, not to this tool.

### Average mode

No budget per change (default of `select` and `replay` without `--budget`). A threshold `λ` is tuned so that over the changes of the last `window` earlier rounds the tests with `r ≥ theta_lo` and efficiency `≥ λ`, plus the `theta_hi` tests, use on average `target_share` of the suite time:

```mermaid
flowchart LR
  RO[("Last window earlier rounds:<br/>their risks, today's durations")] --> SH["per change: share of the suite time<br/>of the tests with r ≥ theta_hi"]
  SH --> CHK{"mean share<br/>> target_share?"}
  CHK -- yes --> INF["λ = ∞: only the theta_hi tests run"]
  CHK -- no --> SW["add the other tests of all changes<br/>by decreasing efficiency, groups of equal score<br/>together, while the mean share stays ≤ target_share"]
  SW --> LAM["λ = the lowest score added"]
  LAM --> NOW["this change: tests with r ≥ theta_lo<br/>and efficiency ≥ λ, plus theta_hi tests"]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class RO store
```

`mean share = (1 / n) Σ_changes (time of chosen tests / time of all tests of that change)`. A change flagged "no functional change" counts in the window with the risks that would still run (`r ≥ gate_risk`) only. The time of one change follows its risks: a risky change takes more, a harmless one almost nothing.

- With fewer than 10 earlier rounds the budget is `target_share` of this change's suite time.
- `cap_share` > 0: one change takes at most `cap_share · target_share · suite time`; the lowest-efficiency tests go first (`theta_hi` tests stay).
- `window` (default 100): how many earlier rounds tune `λ`.

**Campaign settings** (`[campaign]`):

| Setting | Default | Meaning |
|---|---|---|
| `theta_lo`, `theta_hi` | 0.001, 0.8 | never / always chosen |
| `target_share` | 0.05 | average mode: mean share of the suite time per change (0 to 1) |
| `window` | 100 | average mode: earlier changes that tune λ |
| `cap_share` | 0 | average mode: one change takes at most this many times the target; 0 = off |
| `gate_risk` | 0.8 | see "no functional change"; above 1 = off |
| `overhead_s` | 0.5 | added to a duration in the efficiency score only; for tests of a few milliseconds set 0 |
| `explore_share` | 0 | optional [exploration slice](#exploration-slice-optional): extra time for random unchosen tests, as a share of the budget; 0 = off |
| `explore_seed`, `explore_max_weight` | 1, 20 | seed of the draw; highest training weight (`1 / p`) of an explored run |
| `duration_stat` | `median` | `median` or `mean` of a test's recorded durations |
| `default_duration_s` | 0 | tests without a recorded duration; 0 = median of the known (1 s if none) |
| `score` | `linear` | `linear`, `duration_power`, `risk_power`, `hazard` |
| `exponent` | 1 | `p` or `k`, 0 to 8 |
| `stretch`, `stretch_risk` | 0, 1 | fixed budget: tests with `r ≥ stretch_risk` may exceed `B` by `stretch · B` |

The last four rows are not in the template file.

## Exploration slice (optional)

By default the model trains on the runs that happen: the chosen tests plus whatever else runs (full runs, recall mode). A test the model always rates low is never run, so it never gets a label and the model cannot learn that it was wrong. `explore_share` in `[campaign]` (default 0 = off) spends a little extra time on random unchosen tests to see them.

```mermaid
flowchart TD
  C["Campaign: chosen tests"] --> POOL
  RISKS["All tests of the change"] --> POOL["Unchosen tests"]
  POOL --> DRAW["Draw each with probability p<br/>p = extra time / time of unchosen tests<br/>seed = explore_seed + commit"]
  SET["explore_share x budget<br/>(average mode: target_share x suite time)"] --> DRAW
  DRAW --> EX["Explored tests: run them too"]
  EX ==>|"stored in the round:<br/>p and the drawn tests"| ROUNDS[("Rounds<br/>rounds/")]
  C --> RUN["CI runs chosen + explored"]
  EX --> RUN
  RUN -->|"update (D)"| RUNS[("Test runs<br/>chosen: yes, explored: no")]
  ROUNDS --> TRAIN["Training set"]
  RUNS --> TRAIN
  TRAIN --> W["chosen run: weight 1<br/>explored run: weight 1/p, at most explore_max_weight<br/>not chosen, not drawn: no row, never 'passed'"]
  RUNS -.-> EST["tsel exploration:<br/>estimated recall"]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class ROUNDS,RUNS store
```

| Part | Rule |
|---|---|
| Time | `explore_share` x budget; in average mode `explore_share` x `target_share` x suite time. 0.01 to 0.05 is a sensible range |
| Draw | independent, same probability `p = min(1, extra time / total duration of the unchosen tests)` for every unchosen test with a known duration, so the expected extra time is as asked. Seeded by `explore_seed` and the commit: the same change gives the same draw |
| Output | `select` prints the drawn tests as `explore` lines and writes them under `exploration` in the campaign file. Run them with the campaign |
| Runs | an explored run is **not** marked as chosen, so it counts as unchosen for the history inputs ([Recall mode](#recall-mode)) |
| Training | an explored run weighs `1 / p`, at most `explore_max_weight` (20). Other rows weigh 1. A commit with a full run needs no weights |
| Unlabeled | a test that was neither chosen nor drawn has no run: it is never treated as passed |
| Modes | works with average mode, fixed budget and `[llm] enabled = false`. Not drawn in recall mode or for a change flagged "no functional change" |
| Replay | with `explore_share` above 0, `replay` plays the production loop: the campaign and the draw decide, and only their results are kept from the history file |
| Recall estimate | `tsel exploration`: `recall = C / (C + Σ 1/p over explored failures)`, `C` = failures of chosen tests, over the rounds with an exploration and no full run |

Costs: extra test time. The weights make a few explored runs count for many; a failure found by one run with weight 20 moves the model a lot, so `explore_max_weight` clips it. The estimate is noisy while there are few explored failures.

## Recall mode

The tool only predicts; it does not influence which tests run.

- Ideally all tests run. A subset works if chosen independently of the model (e.g. by Bazel).
- Its runs are runs the tool did not choose. Recorded for a commit of main, they feed the history.
- Only a run of all tests shows every missed failure.

**Open: all tests run through the tool.** Then there are no unchosen runs and the history gets no data. Options:

1. **Exploration slice** (preferred, built, optional, off by default): a small random share of the time also goes to tests the campaign did not choose, so the model sees tests it would never pick.
2. Separate history inputs from chosen runs, accepting the selection bias.
3. Weight each chosen run by its pick probability; needs a random campaign rule.

Full runs on main (for example nightly, recorded with `"full_run": true`) are the unbiased source of labels.

## Evaluation

`tsel evaluate` measures on recorded history without changing the workspace's runs or models (it writes its cache and report).

```mermaid
flowchart TD
  FILE[("History file<br/>JSON")] --> HS["HistorySource"]
  HS -->|"CommitRecord"| SPLIT["Split in time:<br/>older = training, newest test-share = held out<br/>(blocks: each trained on all commits before it)"]
  SIMF[("Simulated changes<br/>JSON")] -.-> TRAIN
  SPLIT -->|"training commits"| TRAIN["TrainingSetBuilder<br/>+ RiskModel"]
  SPLIT -->|"held-out commits"| PRED["Tool settings<br/>and Baselines"]
  TRAIN -->|"model"| PRED
  PRED -->|"Campaign + outcomes"| EV["Evaluator<br/>metrics"]
  EV -->|"MethodResult"| REP["Report<br/>tables"]
  REP ==> OUT[("results.md, results.json<br/>reports/evaluation/")]
  CACHE[("Cache<br/>cache/")] <-.-> SPLIT
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class FILE,SIMF,OUT,CACHE store
```

- Chronological split: the newest `--test-share` of commits with runs (default 0.2) is held out. `--blocks N` cuts it into N blocks, each with a model trained on all commits before it; results are pooled.
- A block's model is trained once. History inputs of a held-out commit use the real runs of all earlier commits.
- Budgets (`--budget`, `--budgets`) are percent of the median full-suite time of the training commits.
- Baselines: random, failure rate (highest `(f + 1) / (n + 2)` first), most recent failure, shortest first, static analysis alone (all reached tests), run all. Each takes tests in its order while they fit the budget.
- Compared settings (one table each): `methods`, `budget`, `average`, `min_failures`, `theta_lo`, `little_history`, `inputs` (groups left out, class weight), `campaign_score`, `preprocessing`, `together`, `simulated`, `fractions`, `exploration`.
- Compared settings are measured on the held-out commits, so a default picked from these tables is tuned on the data it is reported on.
- Not built: base model comparison, history window variants, retraining after every commit, the tool's own run time.

**Measures** per change, over the tests in the campaign that have a recorded outcome (a positive is a test that fails):

| Measure | Definition |
|---|---|
| caught, missed | failing tests in / not in the campaign |
| recall | `caught / failing` |
| precision | `caught / tests run` |
| F1 | `2 · caught / (tests run + failing)` |
| time | sum of the recorded durations of the chosen tests (the campaign's own duration where none was recorded) |
| APFDc | `mean over failing tests of (T_left − t_i / 2) / T`: `T` total time of the tests that ran, `T_left` the time still left when failing test `i` starts, `t_i` its time. Given only when the campaign orders every test that ran |
| new, repeat | failures of tests that did not fail at their previous run, and the others |
| fractions | each method's order cut at 1 to 100 % of the tests and of the time: confusion counts at each cut |

## Workspace

One folder per component, passed with `--ws`. `tsel init --ws <dir> --repo <path>` copies `workspace_template/` and sets `repo`.

```
ws/
├── workspace.toml        settings and module names
├── data/                 [store] path: all stored data
│   ├── state.json        last analysed main commit, current model version
│   ├── catalog/
│   │   ├── tests.yaml    one entry per test, with tags (editable)
│   │   └── tags.yaml     the tag set (editable)
│   ├── test_runs.jsonl   one line per executed test, append-only
│   ├── rounds/           <commit>.json per decision
│   ├── models/           0001.bin + 0001.json, never overwritten
│   └── cache/            file facts and LLM answers (safe to delete)
├── coverage.json         optional: input of the `executed` group
├── reports/              campaigns, evaluation output
└── intermediates/        run snapshots (safe to delete)
```

Rules of the stored data:

1. All of it, including catalog and tag set, is reached only through the store interfaces at `[store]`. No other code assumes a folder.
2. Cache keys: for file facts the content hash, path, parser version and settings; for tags the question, tagger version, `[llm]` url and model name, and tag set. Replacing the model file behind the same url does **not** invalidate cached tags. Entries are immutable and written atomically.
3. The model learns only from commits of main.
4. Only the catalog and `state.json` are changed in place.
5. The cache can always be deleted; models can be rebuilt by training or replay.

### Settings (`workspace.toml`)

Unknown keys are errors; a wrong value stops the tool with a message naming it. Template values, annotated: [workspace_template/workspace.toml](workspace_template/workspace.toml). `[campaign]` is listed under [Campaign builder](#average-mode).

| Setting | Default | Meaning |
|---|---|---|
| `[project] repo` | required | top folder of the git repository |
| `sources`, `tests` | required | file patterns, relative to `repo`; `**` any folders, `*`, `?` inside a name |
| `main_branch` | required (`main` in the template) | commits reachable from it count as merged |
| `test_run_macros` | required (`RUN_TEST`, `T_RUN`) | macros that run a test case |
| `test_frameworks` | `["auto"]` | see [test frameworks](#source-files-test-files-test-frameworks) |
| `plain_test_pattern`, `plain_test_folders` | `*`, `[]` | for the `plain` adapter |
| `isr_patterns` | `["*_IRQHandler"]` | interrupt handler names |
| `register_block_forms` | `["cast"]` | `cast` = `((T *)ADDR)`, `address` = `(&object)` |
| `file_list` | `files.json` | read when `[modules] files = "json"` |
| `[modules] vcs`, `analyzer`, `cold_start`, `campaign`, `history` | required (`git_cli`, `c_raw`, `fixed_score`, `threshold_budget`, `history_json`) | one implementation each |
| `tagger` | required (`llm_tagger`) | `none` = no tags, tag columns stay missing; to switch the model off use `[llm] enabled` |
| `features` | required (`history`, `static_graph`, `relevance`, `change_scope`) | input groups; also `executed`, `change_labels`, `change_shape`, `test_side` |
| `risk` | required (`xgboost`) | or `logreg` |
| `input_transform` | `commit_log_zscore` | or `none` |
| `files`, `indexer`, `locator`, `llm`, `catalog_updater`, `input_builder`, `durations`, `history_gate`, `risk_merger`, `training_set`, `change_gate`, `evaluator`, `report`, `snapshots` (optional) | registry defaults (`globs`, `graph`, `by_hash`, `local_llama`, `sync`, `join`, `run_statistic`, `min_runs`, `union`, `from_rounds`, `entities_and_flag`, `metrics`, `tables`, `json_folder`) | only to change one; `files = "json"` reads a file list |
| `[store] kind`, `path` | required (`local_files`, `data`) | folder relative to `workspace.toml` or absolute |
| `[history] active`, `[[history.variant]]` | required (`default`: windows 20, 100; days 7, 28) | history columns; several variants can be defined, `active` picks one |
| `[risk] base_model` | required (`""`) | model to continue from |
| `min_runs` | required (1) | fewer history runs: fixed score |
| `min_failures` | required (10) | failures needed before the own model is used |
| `default_model` | `builtin` | see [Cold start and the default model](#cold-start-and-the-default-model) |
| `simulated`, `simulated_share`, `simulated_weight` | `""`, 0.25, 0.5 | simulated training changes; `0 ≤ share < 1`, `weight > 0` |
| `[campaign]` | see [Campaign builder](#average-mode) | |
| `[llm] enabled` | `true` | `false` = no language model at all, see [Without the language model](#without-the-language-model) |
| `[llm] url`, `model`, `timeout_s` | `http://127.0.0.1:8080`, `""`, 600 | model server; `model` only for Ollama |
| `[relevance] formula` | `cooccurrence` | or `cosine`, `coverage` |
| `[snapshots] keep`, `path` | 100, `intermediates` | 0 = off |

`[llm]`, `[relevance]`, `[snapshots]` are optional sections. The budget is not a setting.

### Catalog and tag set

`catalog/tags.yaml`. The template holds a flat default set for embedded C. `group` and `category` are optional; they enable the area and sibling questions, `aspect_risk` and group credit.

```yaml
tags:
  - name: pwm
    description: pulse width modulation
    group: drivers          # area the tag belongs to
    category: object        # general | area | object | platform
```

`catalog/tests.yaml`:

```yaml
tests:
  - id: "test/pwm/test_pwm.c::test_duty_cycle"   # <file>::<name>
    name: test_duty_cycle
    file: test/pwm/test_pwm.c
    tags: [timer, gpio]
    slight: [gpio]           # of tags: half strength
    tagged_by: llm           # llm | person (never overwritten)
    requirements: []         # hardware; only stored
    spec: ""                 # only stored
    description: ""          # only stored
    active: true             # false = not found at the last analysed commit
    suggested_tags: []       # proposed new tags, until approved
```

### File formats

History file (`import`, `replay`, `evaluate`):

```json
{"commits": [{"sha": "<full id>", "date": "2025-03-14T10:22:00Z", "full_run": true,
  "runs": [{"test": "test/pwm/test_pwm.c::test_duty_cycle", "outcome": "passed", "duration_s": 12.4}]}]}
```

`date` has a time zone; `outcome` is `passed` or `failed`; `duration_s` and `full_run` may be left out. `full_run`: all tests ran.

Results file (`update --results`): [examples/results.example.json](examples/results.example.json), optional keys `commit`, `full_run`.

Campaign file (`select`): `commit`, `budget_s` (`null` in average mode), `recall`, `model_version` (`"default"`, a number, or `null` = fixed score only), `tests` (each `test`, `risk`, `duration_s`, `efficiency`), and with an exploration slice `exploration` (`probability`, `seed`, `tests`).

### Run snapshots

Every pipeline writes what each step produced as readable JSON, one folder per run in `<ws>/intermediates/` (`<UTC time>-<command>/`: `run.json` with status and error, then `01_<step>.json`, ...). Modules write nothing; the pipeline passes each result through `run.step(name, value)`.

| Command | Steps |
|---|---|
| `select` | `commit`, `diff`, `files`, `facts_old`, `facts_new`, `index`, `index_old`, `changed_entities`, `change_tags`, `tests`, `features_<group>`, `fixed_score`, `inputs`, `history_gate`, `model_inputs`, `model_rows`, `predicted`, `risks`, `durations`, `campaign_inputs`, `average_threshold`, `no_functional_change`, `campaign`, `exploration`, `round` |
| `update` | analysis steps, `catalog_change`, input steps (only without a round), `round`, `results`, `state`, `training_set`, `model_meta`, `state` |
| `train` | `training_set`, `model_meta`, `state` |
| `add-tests` | `commit`, `files`, `found_tests`, `catalog_change` |
| `import` | `import` (counts) |
| `replay` | `summary`, plus a run per inner `select` and `update` |

- Not written: older test runs, whole sources, facts of unchanged files, model bytes.
- Only the newest `keep` runs stay; copy a folder to keep it. `keep = 0` writes nothing.
- A failed run stays with `status: "failed"`. The files hold project code.
- The tool never reads them back; `tsel.serialize.from_dict` loads a step for a retry.

## All paths

| If | Then |
|---|---|
| `[llm] enabled = true` (default), no own model | the default model scores all tests |
| the same, `default_model = ""` | the fixed score (static + relevance) scores all tests |
| `[llm] enabled = false`, no own model | the fixed score, static part only |
| own model, fewer than `min_failures` failures | as without an own model |
| own model and `min_failures` failures | own model for tests with `min_runs` runs, fixed score for the rest |
| `default_model` = a file | that model instead of `builtin` (a file reading tag columns is an error with the model off) |
| `base_model` set | the new XGBoost trees continue that model |
| `risk = "logreg"` | logistic regression instead of XGBoost (no base model) |
| `relevance formula = cooccurrence` | learned from earlier runs and tags; `cosine` overlap until 30 failures under tagged changes |
| `formula = cosine` or `coverage` | the hand-set overlap |
| `input_transform = none` | graph columns raw |
| `select --budget B` | fixed budget |
| `select` without `--budget` | average mode (budget `target_share` of this suite until 10 earlier rounds exist) |
| `select --recall` | prediction only; no exploration, results not counted as chosen |
| change flagged "no functional change" | only tests with `r ≥ gate_risk` |
| `explore_share > 0` | extra random unchosen tests, weighted `1 / p` in training |
| `replay` | predict then update over the history; with `explore_share > 0` only chosen and drawn results are kept |
| `import` + `update` / `select` | results known, rounds built from now on |
| `features` with `executed`, `change_labels`, `change_shape`, `test_side` | more columns; retrain |
| `simulated` set | extra training rows, never history |
| commit not on `main_branch` | results provisional, unused |

## Commands

All options and examples: [MANUAL.md](MANUAL.md).

```
tsel init      --ws <dir> --repo <path>
tsel add-tests --ws <dir> [--commit <sha>]
tsel import    --ws <dir> --history <file>
tsel select    --ws <dir> --base <commit> --head <commit> [--budget <s>] [--recall] [--out <file>]
tsel update    --ws <dir> --commit <sha> [--results <file>] [--no-train]
tsel train     --ws <dir>
tsel exploration --ws <dir>
tsel replay    --ws <dir> --history <file> [--budget <s>] [--warmup N] [--train-every N]
tsel evaluate  --ws <dir> --history <file> [--simulated <file>] [--test-share 0.2] [--blocks 1]
               [--budget 20] [--budgets 5,10,20,50] [--out <dir>]
tsel llm       start|stop|status [--port N] [--cpu] [--foreground] [--dry-run]   (not needed if [llm] enabled = false)
```

`select` prints the campaign and writes it as JSON. The tool does not run tests. Exit code 0 = success, 1 = failure (message on stderr starts with `tsel:`), 2 = wrong arguments. Not built: `tags` (draft a tag set), `base` (train a shared base model).

## Prototype and production

The prototype is small on purpose: it demonstrates the capabilities on example projects, on one Windows machine. It assumes a **linear history** of main. A production version has to be better, above all for large codebases and many users:

| Area | Prototype | A production version needs |
|---|---|---|
| storage | JSON, JSONL and YAML files in a local folder | a database |
| synchronization | one user, one run at a time | locking and handling of concurrent writes |
| large codebases | built and tried on small example projects | faster analysis and storage that scales |
| platform | Windows | Linux support or a Docker image |
| language model | small local model (Qwen3.5 4B) | a stronger model |
| integration | run by hand; test results come in as files | integration with build systems such as Bazel, CI integration, monitoring |

How the pipelines differ between the two:

| | Prototype | Production (later) |
|---|---|---|
| history | linear, on main | parallel pull requests |
| writes shared data | D, plus `select` (round, cache) and `add-tests` | only D, the post-merge pipeline |
| pull request (A) | on commits of main, one after another | parallel, read-only; only changed files re-analysed, rest from main's cache |

- D is the same code in both: replay calls it over history, production after each merge.
- Main's cache may lag behind a pull request's base: entries are keyed by content, missing ones are recomputed.
- Test cases live in git; their catalog entries and runs are written only by D.
- The code of a new test counts as changed in the pull request that adds it, so its fixed score is high there.
- A new test whose risk never gets high enough stays new; nightly full runs on main (the main source of labels) give it its first runs.
- Pull request results do not reach training data. Later: promote them after merge (after squash or rebase this needs the review system's API).
- Rejected: metadata in the analysed repository under `.tsel/`.

## Setup and development

```powershell
scripts\setup.cmd
```
```powershell
.\tsel.cmd llm start
```
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t .
```

- Everything is installed inside the repository (`.venv\`, `llm\`, and `.python\`, `.tools\` if Python had to be fetched; none in git). No admin rights. llama.cpp and model versions and SHA-256 sums are fixed in `scripts/setup.py`.
- Model: Qwen3.5 4B, Apache 2.0, 2.7 GB. With `nvidia-smi` present the CUDA build runs it on the GPU (about 3.5 GB of GPU memory), otherwise CPU. The server runs with a context of 8192 tokens.
- One server (port 8080) is shared by all runs; never start a second one. Not needed with `[llm] enabled = false`.
- Python 3.12 or newer; packages pinned in `pyproject.toml` (`pyyaml`, `numpy`, `scikit-learn`, `xgboost`). The tests need no model server.
- `import xgboost` hides scikit-learn during the import, which makes it much faster.

### Linux

Planned; rules that keep it open: `pathlib` only; stored paths relative with `/` and exact case; programs found with `shutil.which` and started with argument lists; UTF-8, LF, UTC; every dependency exists for both systems; logic in Python, `.cmd` files only as wrappers. `setup.py` downloads llama.cpp for Windows only.

Upgrades that should not touch the pipelines: another `LlmClient` (Claude, Gemini); SQLite or a shared database behind the store interfaces; another `RiskModel`; a parser in another language behind an adapter that exchanges JSON with an external program.

### Repository layout

```
├── scripts/              setup.cmd, setup.py, smoke.py (quick functional check)
├── tsel.cmd              runs the tool without activating .venv
├── smoke.cmd             runs scripts/smoke.py
├── pyproject.toml        package and pinned dependencies
├── workspace_template/   copied by tsel init
├── src/tsel/
│   ├── cli.py  llm_server.py  config.py  registry.py  assembly.py  types.py  workspace.py  runs.py
│   │            serialize.py  hashing.py  patterns.py  times.py
│   ├── ports/            interfaces
│   ├── modules/          vcs, files, code (c_raw parser, graph), llm, store, history, catalog,
│   │                     features, risk, campaign, evaluation, snapshot
│   ├── models/           the default model
│   └── pipelines/        commands: select, update_after_merge, replay, add_tests, import_history, train,
│                         evaluate, explore (exploration estimate)
│                         steps: analysis, inputs, risks, decide, results, tools
│                         evaluate: evaluate (runner), evaluate_settings, evaluate_folds, samples,
│                                   simulated, fractions, experiment
├── tests/                contract/, pipelines/, per-module folders, fixtures/
├── tools/                studies (see docs/evaluation): campaign_study, learning_curve, default_model_study,
│                         feature_importance, ablation_llm + ablation_report, learned_relevance (+ report),
│                         relevance_diagnostics (+ report), sgns_relevance, token_lm_relevance
├── examples/             example projects, history files, generators; smoke/ = tiny project of the smoke check
└── docs/                 data_flow.md, evaluation/
```

Version: `0.1.0` (`pyproject.toml`). The repository holds no license file yet.

## Known limitations

- **Language:** C only. No C++, no build files (Makefile, CMake, Bazel) as changes, no generated code.
- **Flaky tests:** assumed removed from the history beforehand.
- **History:** linear history of main; results of pull requests and side branches are not training data.
- **Tags:** quality depends on a small local model; a missing tag costs more than a wrong one. A tag set or tagger change needs a new workspace and `replay`.
- **Risk:** a rough probability from a small model; not calibrated. Few failures mean a weak model (`min_failures`).
- **Static analysis:** no preprocessing, so macro-generated code is seen only as far as the token text shows it; a call through a function pointer is not followed (counted as `indirect_calls` of the entity); no runtime paths.
- **Scale:** tried on small projects on one machine; storage is files.
- **Not built:** `TagSetDrafter`, `RelevanceRater`, shared base model, acutest/MinUnit tables, test names from recorded results (JUnit XML, TAP, CTest).
- **Open design questions:** whether an approved new tag is offered to already tagged tests; warm-up size; the exact fixed score and `min_failures`; how registers and test cases are written in a target project's sources; whether the 4B model tags well enough; calibration of the fixed score; whether renaming a parameter should count as a change.

Out of scope: running tests, converting CI records to the history JSON, a per-change budget that adapts itself (average mode tunes the mean, not one change).

The approach is demonstrated on public projects: cJSON (real history plus generated bugs), rtdrive (generated), Zephyr (planned), see [examples/README.md](examples/README.md).
