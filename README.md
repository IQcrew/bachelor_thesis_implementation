# tsel: choosing tests under a time limit (prototype)

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU). For a code change in a C project it estimates how likely each test is to fail and picks the tests to run. Offline command-line tool on a workspace folder. Runs on Windows; nothing may block a Linux version.

**This is a small prototype that demonstrates what the approach can do. It is not ready for production use:** see [Prototype and production](#prototype-and-production).

| Document | Content |
|---|---|
| this file | design: what the tool does and how |
| [MANUAL.md](MANUAL.md) | how to install and use it |
| [docs/data_flow.md](docs/data_flow.md) | formats passed between the modules |
| [examples/README.md](examples/README.md) | example projects and their generators |
| [docs/evaluation/](docs/evaluation/2026-12-05/summary.md) | measured results (this file holds none) |

In all diagrams: blue = stored data; thick arrow = write; dotted arrow = read; thin arrow = order or data passed; orange step = writes stored data.

## Scores

| Score | What it is |
|---|---|
| relevance (language model + arithmetic), 0-1 | how much the tags of the change and of a test overlap. A model input, not a failure probability. Absent [without the language model](#without-the-language-model) |
| risk `r(t)`, 0-1 | estimated probability that test `t` fails on this change. `theta_lo`, `theta_hi` apply to it |
| fixed score, 0-1 | hand-set score from static analysis and relevance (static analysis alone without the language model). Stands in for the risk where no model can be used. Not a probability |
| efficiency (campaign builder) | by default `r / (d + o)`: risk per second. `d` = test duration, `o` = `overhead_s` (default 0.5 s: start, setup, result handling) |

The overhead is used in the score only. Budgets and reported times are real durations.

**Which risk a test gets:**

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

## Default model

| | |
|---|---|
| Files | `src/tsel/models/default_c.bin` (XGBoost), `default_c.json` (its metadata) |
| Used | until the workspace has its own model **and** `min_failures` (10) failures |
| Setting | `[risk] default_model`: `"builtin"` (default), path to another `.bin` with a `.json` beside it, `""` = off |
| Trained | 5 December 2026 on the older commits of cJSON and rtdrive; each row also with the history columns blank, so it works without history |
| Inputs | all columns except the history ones (passed as missing); the model's own `input_transform` is applied |
| Not | the base of the own training (that is `[risk] base_model`, empty by default) |
| In rounds and campaigns | `model_version` is `"default"` |
| Retrain | `python tools/default_model_study.py --project NAME WS HISTORY [--project ...] --out DIR --save-default FILE` |

## Without the language model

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

## Model inputs

One row per (change, test) pair, **27 columns** (`src/tsel/modules/features/`). A missing value stays missing; XGBoost handles it. No column names a test, file or tag, so the tag set can be edited at any time. A group is switched off by removing it from `[modules] features`; `[llm] enabled = false` drops the groups that need the language model (`relevance`, `change_labels`).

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
| 22 | `relevance` | `relevance` | tag overlap of change and test, see [Relevance by tags](#relevance-by-tags) |
| 23 | `tag_change_count` | `relevance` | number of tags of the change (without general aspects) |
| 24 | `tag_test_count` | `relevance` | number of tags of the test (without general aspects) |
| 25 | `aspect_risk` | `relevance` | how many risky general aspects the change has, a slight one counting 0.5 |
| 26 | `change_scope` | `change_scope` | 0 one function, 1 one module (files of one name), 2 more |
| 27 | `fixed_score` | always added | mean of 1 / `distance_min` (0 if not reached) and `relevance`; a missing part is left out; 0 without both |

- The history windows and days are settings (`[[history.variant]]`); columns 1-4 are named after them.
- Columns 7-21 summarise (min, median, max) the changed entities that reach the test; all missing when none does.
- Columns 23, 25, 26 are the same for every test of a change. They shift the risk of the whole change, which average mode turns into more or less test time for it.
- Risky aspects of `aspect_risk`: `boundaries_limits`, `numeric_precision`, `memory_buffers`, `indexing_iteration`, `state_lifecycle`, `timing`, `interrupts_callbacks`.
- Duration is not an input.

**Pre-processing** (`[modules] input_transform`). Default `commit_log_zscore`, after the Google study (Mehnaz et al., 2026), on columns 7-21: per change and column, over the reached tests, `x - min`, then `log10(1 + x)`, then z-score (a constant column becomes 0). `none` switches it off.

- Only the model sees the transformed numbers. Rounds and the fixed score keep the computed ones.
- A model records its transform and is used with it. After changing the setting, run `tsel train`.

**Built, off by default, not evaluated:** feature groups `change_labels` (one more model call per change: kind of change from a closed list, and whether behaviour changes), `change_shape` (counts from the diff) and `test_side` (test level from its folder, its own duration and failures).

### History inputs

- Computed on demand from `test_runs.jsonl`, only from runs older than the change.
- **History = runs the tool did not choose** (`selected_by_tool: false`), of commits on main. This avoids a feedback loop. `min_runs` and `min_failures` count the same runs.
- Runs chosen by the tool are still training labels and may give durations.
- A test that did not run gets no line.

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

| Study feature | Here |
|---|---|
| shortest path distance, tree size, max outdegree, path enumeration | built |
| interface sensitivity | built; "not `static`" stands in for "public" (header declarations are not recorded) |
| static vs. runtime paths, affectedness, dynamic call intensity, relative call weight | not built: need execution traces, hard on target hardware (optional, later) |

## Relevance by tags

The language model only assigns tags; arithmetic compares them.

```mermaid
flowchart TD
  DIFF["Diff of the change"] --> F["Cosmetic-hunk filter<br/>no model"]
  F -- nothing left --> NF["No tags,<br/>no functional change"]
  F --> AREA["1 Area question<br/>grouped tag sets only"]
  TAGS[("Tag set<br/>catalog/tags.yaml")] -.-> AREA & Q
  AREA --> Q["2 Tag question<br/>main, slight, no functional change"]
  Q --> SIB["3 Sibling-tags question<br/>added as slight"]
  SIB --> CT["Tags of the change"]
  CT --> OV["Overlap formula<br/>cosine or coverage"]
  TT[("Tags of each test<br/>catalog/tests.yaml")] -.-> OV
  OV --> REL["relevance per test"]
  CACHE[("LLM answers<br/>cache/")] <-.-> AREA & Q & SIB
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class TAGS,TT,CACHE store
```

1. **Tests are tagged before any pull request** (`tsel add-tests`, pipeline D). Tags are stored in the catalog.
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
| Cosmetic-hunk filter (no model), `.c`/`.h` files only: drops changed lines that are only comment or blank, and groups of removed/added lines with the same tokens (whitespace, comments, redundant parentheses around a whole expression) | every change; a change that only edits C files in these ways needs no model call and is "no functional change" |
| 1. Area question: which groups of tags does the code concern? | tag set where every non-general, non-platform tag has a `group`, at least two groups |
| 2. Tag question over those groups plus `general` and `platform` tags (all tags if no groups) | always |
| 3. Sibling-tags question: which of the other tags of the chosen groups does the change also touch? Added as `slight` | changes only, tags with `group` |

So a change costs one model call with a flat tag set and up to three with a grouped one (plus retries). The diff is cut to 16,000 characters; a cut change is never "no functional change".

### Overlap formula

`[relevance] formula`: `cosine` (default) or `coverage`. Both use rarity `w(x) = ln(1 + N / n(x))` (`N` tagged tests, `n(x)` of them with tag `x`) and the strengths `s_C(x)` of the change, `s_T(x)` of the test. Tags of category `general` are left out (they enter through `aspect_risk`). Change tags that no test carries are left out. Missing if the tagger is off or the test has no tags.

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

## Terms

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
| `theta_lo`, `theta_hi` | below: never chosen; at or above: always chosen |

## Modularity (main requirement)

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
  CLI --> CMD["select, update_after_merge, replay,<br/>add_tests, import_history, train, evaluate"]
  CLI --> FILES["results.py: results and campaign files<br/>workspace.py: tsel init"]
  CMD --> ANA["analysis.py<br/>analyse a change"]
  CMD --> INP["inputs.py<br/>input rows, LLM mode check"]
  CMD --> RSK["risks.py<br/>predict_risks (own, default or fixed score)"]
  CMD --> DEC["decide.py<br/>decide_campaign: gate, within, average, budget"]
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

## Modules and interfaces

| Interface | Job | Implementation |
|---|---|---|
| `VersionControl` | read commits, diffs, files | `git_cli` |
| `FileLister` | say which files are sources and tests | `globs`, `json` |
| `SourceParser` | one file → facts | `c_raw` (own parser of raw C, all `#if` branches), wrapped by `CachedParser` |
| `CodeIndexer` | facts → dependency graph | `graph` |
| `ChangeLocator` | find the changed entities | `by_hash` |
| `LlmClient` | answer a prompt | `local_llama` (any OpenAI-compatible server) |
| `Tagger` | assign tags | `llm_tagger`, wrapped by `cached` |
| `TagSetDrafter` | propose a tag set | not built |
| `RelevanceRater` | rate a test for a change with the model (if tag overlap is too weak) | not built |
| `CatalogStore`, `RunStore`, `RoundStore`, `ModelStore`, `CacheStore`, `StateStore` | keep one kind of data each | `local_files` (all six) |
| `HistorySource` | read old results | `history_json` |
| `SimulatedSource` | read simulated failing changes | `simulated_json` |
| `CatalogUpdater` | bring the catalog in line with the parsed tests | `sync` |
| `FeatureProvider` | compute one input group | `history`, `static_graph`, `relevance`, `change_scope`; off: `change_labels`, `change_shape`, `test_side` |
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
| `Evaluator`, `Baseline`, `Report` | measure, compare, present | `metrics`, `baselines`, `tables` |
| `RunSnapshots` | keep what each step produced | `json_folder` |

Signatures are in `src/tsel/ports/` (the source of truth); every module also has `name` and `version`.

Facts about the static analysis:

- `FileFacts`: entities (key, kind, hash of token text, so moved or reformatted code is unchanged), names each mentions, test cases with what they use, warnings. A key is the name; functions add parameter types, `static` ones their file. Every `#if` branch is kept (union of build configurations). Only `c_raw` knows C syntax.
- The test → code mapping is rebuilt from the code for every change (`test_map` in the index). The catalog holds no code links.
- A test uses what its function and the helpers of its file use. Test code is not part of the dependency graph.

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

## Pipelines

| | Command | Does | Writes |
|---|---|---|---|
| A select | `select` | choose tests for a change | round, caches |
| B replay | `replay` | A + D over old history | everything |
| C catalog | `add-tests`, part of D | update the test catalog | catalog, cache |
| D update | `update` | after a merge: catalog, results, model | everything |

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
| 4 | Risks, see [Scores](#scores) | `HistoryGate`, `RiskModel`, `ColdStartScorer`, `RiskMerger` |
| 5 | Campaign | `ChangeGate`, `CampaignBuilder` |

**Campaign rules** (`threshold_budget`):

- Tests with `r ≥ theta_hi` always run; their time comes out of the budget first.
- Tests with `r < theta_lo` never run.
- **No functional change** (no changed entity, and the model's flag if the tagger is on): only tests with `r ≥ gate_risk` run, as a second line of defence in case the flag is wrong.
- **Fixed budget** (`--budget B`): fill by efficiency within `B` (a test that does not fit is skipped), or take the single highest-risk test that fits if its risk exceeds the sum of those.
- **Average mode** (default, no `--budget`): no limit per change. Tests with efficiency ≥ λ run; λ is tuned on the last `window` earlier rounds (their risks, today's durations) so that on average changes use `target_share` of their suite time. With fewer than 10 earlier rounds the budget is `target_share` of this change's suite time. `cap_share` > 0 limits one change to that many times the target (`theta_hi` tests stay).
- Tests run in decreasing efficiency.

Smoke tests that must always run belong to the CI pipeline, not to this tool. `--recall` marks the campaign as prediction only.

**Campaign settings** (`[campaign]`):

| Setting | Default | Meaning |
|---|---|---|
| `theta_lo`, `theta_hi` | 0.001, 0.8 | never / always chosen |
| `target_share` | 0.05 | average mode: mean share of the suite time per change |
| `window` | 100 | average mode: earlier changes that tune λ |
| `cap_share` | 0 | average mode: one change takes at most this many times the target; 0 = off |
| `gate_risk` | 0.8 | see "no functional change"; above 1 = off |
| `overhead_s` | 0.5 | added to a duration in the efficiency score only; for tests of a few milliseconds set 0 |
| `duration_stat` | `median` | `median` or `mean` |
| `default_duration_s` | 0 | tests without a recorded duration; 0 = median of the known (1 s if none) |
| `score` | `linear` | `linear` `r/c`, `duration_power` `r/c^p`, `risk_power` `r^k/c`, `hazard` `-ln(1-r)/c^p`, with `c = d + overhead_s` |
| `exponent` | 1 | `p` or `k`, 0 to 8 |
| `stretch`, `stretch_risk` | 0, 1 | fixed budget: tests with `r ≥ stretch_risk` may exceed `B` by `stretch · B` |

The last three rows are not in the template file; add them to change them.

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

`replay` records predictions in the rounds but measures nothing; measuring is `tsel evaluate`.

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

**Training** (`from_rounds`): one row per round and test that ran on that commit; failed once = failed; all weights equal. Runs chosen by the tool count (real outcomes). Columns are those of the newest round. XGBoost: 100 trees per training, depth 4, eta 0.1, one thread, fixed seed. With `[risk] base_model` the new trees are added on top of the base model (`logreg` cannot).

**Simulated failing changes** (`[risk] simulated`, off by default) add training rows weighted `simulated_weight`, up to `simulated_share` of real + simulated commits. Only those made from a commit with recorded runs; their runs are never recorded, so they are no history and do not count towards `min_failures`. Their commits must be in the repository.

## Evaluation

`tsel evaluate` measures on recorded history without changing the workspace's runs or models (it writes its cache and report).

- Chronological split: the newest `--test-share` of commits with runs (default 0.2) is held out. `--blocks N` cuts it into N blocks, each with a model trained on all commits before it; results are pooled.
- A block's model is trained once. History inputs of a held-out commit use the real runs of all earlier commits.
- Budgets (`--budget`, `--budgets`) are percent of the median full-suite time of the training commits.
- Baselines: random, failure rate, most recent failure, shortest first, static analysis alone (all reached tests), run all.
- Measures: failures caught and missed (also split into new and repeated), recall, precision, F1, time, APFDc; cuts of each method's order at 1 to 100 % of tests and of time.
- Compared settings: campaign scores, average mode, `min_failures`, `theta_lo`, little-history variants, input groups left out, pre-processing, simulated share and weight, exploration share.
- Compared settings are measured on the held-out commits, so a default picked from these tables is tuned on the data it is reported on.
- Not built: base model comparison, history window variants, retraining after every commit, the tool's own run time.

## Recall mode

The tool only predicts; it does not influence which tests run.

- Ideally all tests run. A subset works if chosen independently of the model (e.g. by Bazel).
- Its runs are runs the tool did not choose. Recorded for a commit of main, they feed the history.
- Only a run of all tests shows every missed failure.
- **Idea, not designed:** a reward mostly for the risk of each test and partly for the order, like the loss of the Google study; the risk must stay close to a probability.

**Open: all tests run through the tool.** Then there are no unchosen runs and the history gets no data. Options:

1. **Exploration slice** (preferred): a small random share of all tests also runs, drawn independently of the model, so those runs count as unchosen even when the model picked the test too. Costs test time (5 %: about 20 runs per test in 400 changes).
2. Separate history inputs from chosen runs, accepting the selection bias.
3. Weight each chosen run by its pick probability; needs a random campaign rule.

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

**The thesis text differs and must be adjusted:** history is gated per test, not per project; it describes `.tsel/` metadata as the production design; it tags a test once, the prototype re-tags it when its code changes.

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

Unknown keys are errors. Template values, annotated: [workspace_template/workspace.toml](workspace_template/workspace.toml). `[campaign]` is listed under [pipeline A](#a-select-tests-for-a-change).

| Setting | Template | Meaning |
|---|---|---|
| `[project] repo` | - | top folder of the git repository |
| `sources`, `tests` | - | file patterns, relative to `repo`; `**` any folders, `*`, `?` inside a name |
| `main_branch` | `main` | commits reachable from it count as merged |
| `test_run_macros` | `RUN_TEST`, `T_RUN` | macros that run a test case |
| `test_frameworks` | `["auto"]` | see above; also `plain_test_pattern`, `plain_test_folders` |
| `isr_patterns` | `*_IRQHandler` | interrupt handler names |
| `register_block_forms` | `["cast"]` | `cast` = `((T *)ADDR)`, `address` = `(&object)` |
| `[modules] features` | 4 groups | input groups |
| `tagger` | `llm_tagger` | `none` = no tags, tag columns stay missing; to switch the model off use `[llm] enabled` |
| `input_transform` | `commit_log_zscore` | or `none` |
| `risk` | `xgboost` | or `logreg` |
| `files` (optional) | `globs` | or `json` with `[project] file_list` |
| `vcs`, `analyzer`, `cold_start`, `campaign`, `history` | | one implementation each |
| `[store] kind`, `path` | `local_files`, `data` | |
| `[history] active`, `[[history.variant]]` | `default`: windows 20, 100; days 7, 28 | history columns |
| `[risk] default_model` | `builtin` | see [Default model](#default-model) |
| `min_runs` | 1 | fewer history runs: fixed score |
| `min_failures` | 10 | failures needed before the own model is used |
| `base_model` | `""` | model to continue from |
| `simulated`, `simulated_share`, `simulated_weight` | `""`, 0.25, 0.5 | simulated training changes |
| `[llm] enabled` | `true` | `false` = no language model at all, see [Without the language model](#without-the-language-model) |
| `[llm] url`, `model`, `timeout_s` | `http://127.0.0.1:8080`, `""`, 600 | model server; `model` only for Ollama |
| `[relevance] formula` | `cosine` | or `coverage` |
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

## Run snapshots

Every pipeline writes what each step produced as readable JSON, one folder per run in `<ws>/intermediates/` (`<UTC time>-<command>/`: `run.json` with status and error, then `01_<step>.json`, ...). Modules write nothing; the pipeline passes each result through `run.step(name, value)`.

| Command | Steps |
|---|---|
| `select` | `commit`, `diff`, `files`, `facts_old`, `facts_new`, `index`, `index_old`, `changed_entities`, `change_tags`, `tests`, `features_<group>`, `fixed_score`, `inputs`, `history_gate`, `model_inputs`, `model_rows`, `predicted`, `risks`, `durations`, `campaign_inputs`, `average_threshold`, `no_functional_change`, `campaign`, `round` |
| `update` | analysis steps, `catalog_change`, input steps (only without a round), `round`, `results`, `state`, `training_set`, `model_meta`, `state` |
| `train` | `training_set`, `model_meta`, `state` |
| `add-tests` | `commit`, `files`, `found_tests`, `catalog_change` |
| `import` | `import` (counts) |
| `replay` | `summary`, plus a run per inner `select` and `update` |

- Not written: older test runs, whole sources, facts of unchanged files, model bytes.
- Only the newest `keep` runs stay; copy a folder to keep it. `keep = 0` writes nothing.
- A failed run stays with `status: "failed"`. The files hold project code.
- The tool never reads them back; `tsel.serialize.from_dict` loads a step for a retry.

## Commands

All options and examples: [MANUAL.md](MANUAL.md).

```
tsel init      --ws <dir> --repo <path>
tsel add-tests --ws <dir> [--commit <sha>]
tsel import    --ws <dir> --history <file>
tsel select    --ws <dir> --base <commit> --head <commit> [--budget <s>] [--recall] [--out <file>]
tsel update    --ws <dir> --commit <sha> [--results <file>] [--no-train]
tsel train     --ws <dir>
tsel replay    --ws <dir> --history <file> [--budget <s>] [--warmup N] [--train-every N]
tsel evaluate  --ws <dir> --history <file> [--simulated <file>] [--test-share 0.2] [--blocks 1]
               [--budget 20] [--budgets 5,10,20,50] [--out <dir>]
tsel llm       start|stop|status [--port N] [--cpu] [--foreground] [--dry-run]   (not needed if [llm] enabled = false)
```

`select` prints the campaign and writes it as JSON. The tool does not run tests. Not built: `tags` (draft a tag set), `base` (train a shared base model).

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
- Model: Qwen3.5 4B, Apache 2.0, 2.7 GB. With `nvidia-smi` present the CUDA build runs it on the GPU (about 3.5 GB of GPU memory), otherwise CPU.
- One server (port 8080) is shared by all runs; never start a second one. Not needed with `[llm] enabled = false`.
- `import xgboost` hides scikit-learn during the import, which makes it much faster.

### Linux

Planned; rules that keep it open: `pathlib` only; stored paths relative with `/` and exact case; programs found with `shutil.which` and started with argument lists; UTF-8, LF, UTC; every dependency exists for both systems; logic in Python, `.cmd` files only as wrappers. `setup.py` downloads llama.cpp for Windows only.

Upgrades that should not touch the pipelines: another `LlmClient` (Claude, Gemini); SQLite or a shared database behind the store interfaces; another `RiskModel`; a parser in another language behind an adapter that exchanges JSON with an external program.

### Folders

```
├── scripts/              setup.cmd, setup.py
├── tsel.cmd              runs the tool without activating .venv
├── workspace_template/   copied by tsel init
├── src/tsel/
│   ├── cli.py  llm_server.py  config.py  registry.py  assembly.py  types.py  workspace.py  runs.py
│   ├── ports/            interfaces
│   ├── modules/          vcs, files, code, llm, store, history, catalog, features,
│   │                     risk, campaign, evaluation, snapshot
│   ├── models/           the default model
│   └── pipelines/        commands: select, update_after_merge, replay, add_tests, import_history, train, evaluate
│                         steps: analysis, inputs, risks, decide, results, tools
│                         evaluate: evaluate (runner), evaluate_settings, evaluate_folds, samples, simulated, fractions
├── tests/                contract/, pipelines/, per-module folders, fixtures/
├── tools/                studies: campaign_study, learning_curve, default_model_study,
│                         feature_importance, ablation_llm + ablation_report
├── examples/             example projects, history files, generators
└── docs/                 data_flow.md, evaluation/
```

## Scope

**In scope:** offline command-line tool; own static analysis of raw C before preprocessing, over all build configurations (not Kythe or Joern, see the thesis); test → code mapping read from test code, no coverage; XGBoost per workspace, logistic regression for comparison; local language model; replay of recorded history.

**Out of scope:** flaky tests (assumed excluded from the history beforehand), build file changes (Makefile, CMake, Bazel), converting CI records to the history JSON, running tests, a per-change budget that adapts itself.

The approach is demonstrated on public projects: cJSON (real history plus generated bugs), rtdrive (generated), Zephyr (planned), see [examples/README.md](examples/README.md).

**Open:** whether an approved new tag is offered to already tagged tests; warm-up size; the exact fixed score and `min_failures`; how registers and test cases are written in a target project's sources; whether the 4B model tags well enough; calibration of the fixed score; whether renaming a parameter should count as a change.
