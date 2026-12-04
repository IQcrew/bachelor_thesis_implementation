# Data flow: what passes between the modules

Every arrow in the diagrams is a value of a type from [`types.py`](../src/tsel/types.py) (or a plain list, dict or string). The interfaces are in [`ports/`](../src/tsel/ports/), the plan in the [README](../README.md).

**State of the code (2026-12-04).** A **solid** box exists and has tests. A **dashed** box is only planned. The pipelines (`pipelines/`) and the `tsel` commands wire the built modules together, evaluation (`tsel evaluate`) included; `tsel base` and `tsel tags` are not built. Input groups `change_labels`, `change_shape`, `test_side` and the extra columns of `relevance` (parts of the overlap) are in progress and not described below. Examples written before 2026-12-04 do not show them. With `tagger = "none"` the tagger arrows are left out and `ChangeTags` is `null`. The examples come from running the modules on a changed copy of `tests/fixtures/mini_c` (made-up test runs, a fake language model); examples marked "illustration" are written by hand.

## Pipeline A: select tests for a change

```mermaid
flowchart TD
  VCS["VersionControl<br/>git_cli"]
  PAR["SourceParser<br/>c_raw"]
  CPAR["CachedParser"]
  IDX["CodeIndexer<br/>graph"]
  LOC["ChangeLocator<br/>by_hash"]
  TAG["Tagger<br/>llm_tagger"]
  LLM["LlmClient<br/>local_llama"]
  STORE[("Stores: local_files<br/>catalog, runs, models, state")]
  CTX["pipeline puts together<br/>ChangeContext"]
  SG["FeatureProvider<br/>static_graph"]
  REL["FeatureProvider<br/>relevance"]
  HIS["FeatureProvider<br/>history"]
  JOIN["InputBuilder<br/>join"]
  COLD["ColdStartScorer<br/>fixed_score"]
  TR["InputTransform<br/>commit_log_zscore (default),<br/>none"]
  GATE["HistoryGate<br/>min_runs"]
  MODEL["RiskModel<br/>xgboost, logreg"]
  MERGE["RiskMerger<br/>union"]
  DUR["DurationProvider<br/>run_statistic"]
  CG["ChangeGate<br/>entities_and_flag"]
  CB["CampaignBuilder<br/>threshold_budget"]
  OUT["select command:<br/>print and save"]

  VCS -->|"1 SourceTree old, new"| PAR
  PAR -->|"2 list of FileFacts"| IDX
  PAR -->|"2 list of FileFacts"| LOC
  PAR -.- CPAR
  VCS -->|"3 Diff"| LOC
  VCS -->|"3 Diff"| TAG
  STORE -->|"4 TagSet"| TAG
  TAG <-->|"5 prompt, answer: str"| LLM
  IDX -->|"6 CodeIndex new, old"| CTX
  LOC -->|"7 list of Entity"| CTX
  TAG -->|"8 ChangeTags"| CTX
  VCS -->|"9 CommitInfo, Diff"| CTX
  STORE -->|"10 list of TestRun"| CTX
  CTX -->|"11 ChangeContext"| SG
  CTX -->|"11"| REL
  CTX -->|"11"| HIS
  STORE -->|"12 list of TestCase"| SG
  STORE -->|"12"| REL
  STORE -->|"12"| HIS
  SG -->|"13 FeatureTable"| JOIN
  REL -->|"13 FeatureTable"| JOIN
  HIS -->|"13 FeatureTable"| JOIN
  JOIN -->|"14 FeatureTable"| COLD
  COLD -->|"15 dict test to score,<br/>also a column of the rows"| TR
  TR -->|"15b FeatureTable"| MODEL
  STORE -->|"16 list of TestRun"| GATE
  GATE -->|"17 with history, without"| MODEL
  STORE -->|"18 model bytes"| MODEL
  MODEL -->|"19 dict test to risk"| MERGE
  COLD -->|"20 dict test to risk"| MERGE
  STORE -->|"21 list of TestRun"| DUR
  LOC -->|"7"| CG
  TAG -->|"8"| CG
  MERGE -->|"22 dict test to risk"| CB
  DUR -->|"23 dict test to seconds"| CB
  CG -->|"24 bool"| CB
  CB -->|"25 Campaign"| OUT

  classDef planned stroke-dasharray:6 4,fill:#fff,stroke:#868e96,color:#000
  classDef built fill:#d3f9d8,stroke:#2f9e44,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class VCS,PAR,IDX,LOC,TAG,LLM,SG,REL,HIS,JOIN,COLD,TR,GATE,MODEL,MERGE,DUR,CB built
  class CPAR,CTX,CG,OUT built
  class STORE store
```

## Pipeline D (update after merge), C (catalog), import and replay

```mermaid
flowchart TD
  FILE["History file<br/>JSON"]
  HS["HistorySource<br/>history_json"]
  PAR["SourceParser<br/>c_raw"]
  CAT["CatalogUpdater<br/>sync"]
  TAG["Tagger<br/>llm_tagger"]
  A["steps of A<br/>up to the inputs"]
  CS[("CatalogStore")]
  RS[("RunStore")]
  RO[("RoundStore")]
  TSB["TrainingSetBuilder<br/>from_rounds"]
  MODEL["RiskModel<br/>xgboost, logreg"]
  MS[("ModelStore")]
  ST[("StateStore")]
  EV["Evaluator metrics,<br/>Baseline"]
  REP["Report<br/>tables"]

  FILE --> HS
  HS -->|"CommitRecord"| RS
  PAR -->|"list of FoundTest"| CAT
  TAG -->|"TestTags"| CAT
  CAT -->|"CatalogChange"| CS
  A -->|"Round with FeatureTable"| RO
  A -->|"results as list of TestRun"| RS
  RO -->|"list of Round"| TSB
  RS -->|"list of TestRun"| TSB
  TSB -->|"TrainingSet"| MODEL
  MODEL -->|"bytes and ModelMeta"| MS
  MS -->|"version: str"| ST
  A -->|"Campaign, outcomes"| EV
  EV -->|"list of Metrics"| REP

  classDef planned stroke-dasharray:6 4,fill:#fff,stroke:#868e96,color:#000
  classDef built fill:#d3f9d8,stroke:#2f9e44,color:#000
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class FILE,HS,PAR,TAG,MODEL built
  class CAT,A,TSB built
  class EV,REP planned
  class CS,RS,RO,MS,ST store
```

The six stores are built (`local_files`).

## Common rules

- Every `types.py` object saved as JSON has `"schema_version": 1`. It is **left out of the examples below** to keep them short.
- `serialize.to_dict()` writes an object, `serialize.from_dict(Type, data)` reads it back.
- A test is identified by `TestId` = `"<test file>::<name>"`. An entity is identified by its `key`.
- Times are UTC, written as `2025-03-14T10:22:00Z`. A missing number is `null`, never 0.
- Commit ids are full in real data and shortened here.

## The example

Two functions change in `src/uart.c`: the static `helper` (called by `uart_init`) and `uart_send`. There are four tests; `test_read_with_timeout` has no earlier runs.

## Arrows of pipeline A

### 1, 3, 9: from `VersionControl`

`commit(head)` → **`CommitInfo`**: `sha`, `parents`, `date`, `message`.

```json
{"sha": "ff8f84f", "parents": ["1e3365c"], "date": "2025-03-14T10:22:00Z",
 "message": "send sets a control bit; helper clears two bytes"}
```

`files_at(commit)` → **`SourceTree`**: `commit`, `files` (list of `SourceFile`: `path`, `content`, `content_hash`).

```json
{"commit": "ff8f84f",
 "files": [{"path": "src/uart.c", "content": "#include \"uart.h\"\n...", "content_hash": "9c1d..."}]}
```

`FileLister.list_files(paths)` → **`FileList`**: `sources`, `tests`. The parser is told which files are tests.

`diff(base, head)` → **`Diff`**: `base`, `head`, `files` (list of `FileDiff`: `path`, `status` = added | modified | deleted | renamed, `old_path`, `hunks` (`old_start`, `old_lines`, `new_start`, `new_lines`), `patch`).

```json
{"base": "1e3365c", "head": "ff8f84f",
 "files": [{"path": "src/uart.c", "status": "modified", "old_path": null,
            "hunks": [{"old_start": 7, "old_lines": 1, "new_start": 7, "new_lines": 1},
                      {"old_start": 14, "old_lines": 0, "new_start": 15, "new_lines": 1}],
            "patch": "diff --git a/src/uart.c b/src/uart.c\n..."}]}
```

`main_commits(head)` → list of `CommitInfo`; the pipeline keeps only the ids, for `ChangeContext.commits`.

### 2: `SourceParser` → `list[FileFacts]`

One per file, for the old and for the new commit. Fields:

| Type | Fields |
|---|---|
| `FileFacts` | `path`, `entities`, `mentions`, `tests`, `warnings` |
| `Entity` | `key`, `name`, `kind` (function, isr, macro, variable, type, macro_invocation, register), `file`, `hash`, `static`, `params`, `variadic`, `register_block`, `constants`, `indirect_calls` |
| `Mention` | `source` (entity key), `name`, `usage` (call, read, write, address, type), `args`, `member`, `why` |
| `FoundTest` | `id`, `name`, `file`, `uses` (entity keys or names), `content_hash` |

```json
{"path": "src/uart.c",
 "entities": [{"key": "uart_send(uint8_t)", "name": "uart_send", "kind": "function", "file": "src/uart.c",
               "hash": "8ebfd8b75abeff7b", "static": false, "params": 1, "variadic": false,
               "register_block": false, "constants": [], "indirect_calls": 0}],
 "mentions": [{"source": "uart_send(uint8_t)", "name": "UART0", "usage": "write",
               "args": null, "member": "CTRL", "why": ""}],
 "tests": [],
 "warnings": []}
```

In a test file, `tests` is filled:

```json
{"id": "test/test_uart.c::test_send_writes_data", "name": "test_send_writes_data",
 "file": "test/test_uart.c", "uses": ["test_send_writes_data(void)"], "content_hash": "51f0..."}
```

`CachedParser` keeps these in the `CacheStore` (key: path, content hash, parser version and settings; value: bytes).

### 6: `CodeIndexer` → `CodeIndex`

Built twice: for the new commit and for the old one (a removed entity is only linked there).

| Field | Content |
|---|---|
| `entities` | list of `Entity`, one per key |
| `references` | the graph: `{"source", "target", "kind"}`, source depends on target; kinds calls, reads, writes, refers, uses_macro, uses_type |
| `referenced_by` | reverse graph: entity key → keys that use it |
| `test_map` | entity key → tests that use it directly |
| `unresolved` | list of `Mention`: calls with no target |
| `warnings` | list of strings |

```json
{"entities": ["... as above"],
 "references": [{"source": "uart_init(uint32_t)", "target": "src/uart.c::helper(void)", "kind": "calls"}],
 "referenced_by": {"src/uart.c::helper(void)": ["uart_init(uint32_t)"]},
 "test_map": {"uart_init(uint32_t)": ["test/test_uart.c::test_send_writes_data"],
              "uart_send(uint8_t)": ["test/test_uart.c::test_send_writes_data"]},
 "unresolved": [{"source": "uart_send(uint8_t)", "name": "dma_start", "usage": "call",
                 "args": 1, "member": null, "why": "defined nowhere in the project"}],
 "warnings": []}
```

### 7: `ChangeLocator` → `list[Entity]`

`changed_entities(old facts, new facts, diff)`: added, removed (as they were) and modified, sorted by key. Empty if no code changed.

```json
[{"key": "src/uart.c::helper(void)", "name": "helper", "kind": "function", "file": "src/uart.c",
  "hash": "ca1f2183a318965f", "static": true, "params": 0, "variadic": false,
  "register_block": false, "constants": [], "indirect_calls": 0},
 {"key": "uart_send(uint8_t)", "name": "uart_send", "kind": "function", "file": "src/uart.c",
  "hash": "8ebfd8b75abeff7b", "static": false, "params": 1, "variadic": false,
  "register_block": false, "constants": [], "indirect_calls": 0}]
```

### 4, 5, 8: tags

**`TagSet`** from the catalog: `{"tags": [{"name": "uart", "description": "serial ports"}]}`.

`LlmClient.complete(prompt)` takes a string and returns a string. The tagger builds the prompt from the tag set and the patches, and expects one JSON object in the answer:

```json
{"main": ["uart"], "slight": [], "no_functional_change": false}
```

`Tagger.tag_change(diff, tagset)` → **`ChangeTags`** (only names of the tag set; `null` for the whole value means the tagger is off):

```json
{"tags": ["uart"], "no_functional_change": false, "slight": []}
```

For a test that is not in the catalog yet, `Tagger.tag_test(test, source, tagset)` → **`TestTags`**:

```json
{"tags": ["uart"], "suggested": [{"name": "dma", "description": "direct memory access"}], "slight": []}
```

### 10, 16, 21: `RunStore.runs(...)` → `list[TestRun]`

`test`, `commit`, `date`, `outcome` (passed | failed), `duration_s`, `source` (imported | recorded), `selected_by_tool`, `full_run`, `provisional`.

```json
{"test": "test/test_uart.c::test_send_writes_data", "commit": "c2", "date": "2025-03-04T10:00:00Z",
 "outcome": "failed", "duration_s": 12.5, "source": "imported", "selected_by_tool": false,
 "full_run": true, "provisional": false}
```

Only runs older than the change go further. The history inputs and `min_runs` also drop runs chosen by the tool and runs of commits not on main; durations may use those chosen by the tool.

### 11: `ChangeContext` (put together by the pipeline)

| Field | Type | From arrow |
|---|---|---|
| `base` | commit id | 3 |
| `head` | `CommitInfo` | 9 |
| `diff` | `Diff` | 3 |
| `changed` | `list[Entity]` | 7 |
| `index`, `old_index` | `CodeIndex` or null | 6 |
| `change_tags` | `ChangeTags` or null | 8 |
| `runs` | `list[TestRun]`, older only | 10 |
| `commits` | commit ids of main, oldest first | 9 |

### 12: `list[TestCase]`

One per test found at the head commit (`FoundTest`): its catalog entry, or a new one for a test that is new in the change. A catalog test that is not found there is not a row.

`id`, `name`, `file`, `tags`, `tagged_by` (llm | person), `requirements`, `spec`, `description`, `active`, `suggested_tags`, `slight` (of `tags`, those at half strength).

```json
{"id": "test/test_uart.c::test_irq_stores_byte", "name": "test_irq_stores_byte", "file": "test/test_uart.c",
 "tags": ["uart", "interrupts"], "tagged_by": "llm", "requirements": [], "spec": "", "description": "",
 "active": true, "suggested_tags": [], "slight": []}
```

### 13, 14: `FeatureTable`

The one format of all model inputs: `columns` (names), `tests` (one per row), `values` (one list per test, in column order, `null` = missing).

#### `static_graph` (16 columns)

The graph features of the Google study (Mehnaz et al., 2026). Each measure is taken **for every pair of changed entity and test**, then summarised over the changed entities that reach the test as **minimum, median and maximum**.

Columns: `static_path`, then `<measure>_min`, `<measure>_median`, `<measure>_max` for:

| Measure | Meaning |
|---|---|
| `distance` | depth: shortest path from the changed entity to the test; 1 = the test uses it directly, 0 = the changed code is the test |
| `tree_size` | entities that depend on the changed one, directly or indirectly |
| `max_outdegree` | most entities used by any one entity on a shortest path |
| `paths` | number of different paths to the test; a cycle counts as one point |
| `interface_paths` | `paths` if the changed entity is not `static`, otherwise 0 |

For `test_send_writes_data`, the step before the summary (inside the module, not passed on):

| Changed entity | distance | tree_size | max_outdegree | paths | interface_paths |
|---|---|---|---|---|---|
| `helper` (static, reached through `uart_init`) | 2 | 2 | 5 | 1 | 0 |
| `uart_send` (used directly) | 1 | 4 | 3 | 1 | 1 |

and what is passed on:

| | static_path | distance min / med / max | tree_size | max_outdegree | paths | interface_paths |
|---|---|---|---|---|---|---|
| `test_send_writes_data` | 1 | 1 / 1.5 / 2 | 2 / 3 / 4 | 3 / 4 / 5 | 1 / 1 / 1 | 0 / 0.5 / 1 |
| `test_irq_stores_byte` | 0 | null | null | null | null | null |

```json
{"columns": ["static_path",
             "distance_min", "distance_median", "distance_max",
             "tree_size_min", "tree_size_median", "tree_size_max",
             "max_outdegree_min", "max_outdegree_median", "max_outdegree_max",
             "paths_min", "paths_median", "paths_max",
             "interface_paths_min", "interface_paths_median", "interface_paths_max"],
 "tests": ["test/test_uart.c::test_send_writes_data", "test/test_uart.c::test_irq_stores_byte"],
 "values": [[1.0, 1.0, 1.5, 2.0, 2.0, 3.0, 4.0, 3.0, 4.0, 5.0, 1.0, 1.0, 1.0, 0.0, 0.5, 1.0],
            [0.0, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null]]}
```

The runtime features of the study (call intensity, call weight, affectedness, observed paths) need execution traces and are **not built**; see README "static_graph".

#### `history`

Columns follow the active history variant. With `windows = [20, 100]`, `days = [7, 28]`:

```json
{"columns": ["failure_rate_last_20", "failure_rate_last_100", "runs_last_7_days", "runs_last_28_days",
             "commits_since_failure"],
 "tests": ["test/test_uart.c::test_send_writes_data", "test/test_uart.c::test_read_with_timeout"],
 "values": [[0.333, 0.333, 1.0, 4.0, 3.0],
            [null, null, 0.0, 0.0, null]]}
```

The little-history variants `median` and `mean` add the column `history_runs`.

#### `relevance`

Cosine of the change's and the test's tags, each entry its strength (1, or 0.5 if in `slight`) times how rare the tag is among the tests (README "Relevance by tags"); `null` without tags or with the tagger off.

```json
{"columns": ["relevance"],
 "tests": ["test/test_uart.c::test_send_writes_data", "test/test_uart.c::test_irq_stores_byte",
           "test/test_uart.c::test_read_with_timeout"],
 "values": [[1.0], [0.5], [null]]}
```

### 14, 15: joined rows and the fixed score

`InputBuilder.join` puts the groups side by side (5 + 16 + 1 = 22 columns), in the order of `features` in the settings. `ColdStartScorer.risk(rows)` → `dict[TestId, float]`, 0-1:

```json
{"test/test_uart.c::test_send_writes_data": 1.0, "test/test_uart.c::test_irq_stores_byte": 0.25,
 "test/test_uart.c::test_parity": 0.0, "test/test_uart.c::test_read_with_timeout": 0.0}
```

It is computed for **all** tests, because it is also the 23rd input column: the pipeline joins `fixed_score.as_column(scores, rows.tests)` to the rows. One joined row (`test_send_writes_data`):

```json
[0.333, 0.333, 1.0, 4.0, 3.0,
 1.0, 1.0, 1.5, 2.0, 2.0, 3.0, 4.0, 3.0, 4.0, 5.0, 1.0, 1.0, 1.0, 0.0, 0.5, 1.0,
 1.0,
 1.0]
```

(history, static_graph, relevance, fixed_score)

### 17: `HistoryGate.split(tests, runs)`

Two lists of `TestId`: with history, without. Here `min_runs = 3`:

```json
[["test/test_uart.c::test_send_writes_data", "test/test_uart.c::test_irq_stores_byte",
  "test/test_uart.c::test_parity"],
 ["test/test_uart.c::test_read_with_timeout"]]
```

### 15b: `InputTransform.transform(table)` → `FeatureTable`

The same columns and tests. With `none` nothing changes. With `commit_log_zscore` (default) the `static_graph` numbers are, per change and column over the reached tests, shifted to start at 0, `log10(1 + x)`-ed and turned into z-scores; `null` stays `null`. Illustration for one column and three reached tests:

```json
{"before": [1.0, 2.0, 5.0], "shifted": [0.0, 1.0, 4.0], "log": [0.0, 0.301, 0.699], "z_score": [-1.164, -0.113, 1.277]}
```

The model gets these (snapshot step `model_inputs`); rounds and the fixed score keep the computed numbers.

### 18, 19, 20, 22: risks

`ModelStore.get_model(version)` → bytes (the version comes from `StateStore`); `meta(version)` → **`ModelMeta`** (illustration):

```json
{"module": "xgboost", "module_version": "1", "trained_on": "1e3365c",
 "features": ["failure_rate_last_20", "...", "fixed_score"], "history_variant": "default", "input_transform": "commit_log_zscore"}
```

The bytes are read only by the model module (both models save JSON inside).

`RiskModel.predict(model, rows)` gets a `FeatureTable` with only the rows of tests with history and returns their risks. `RiskMerger.merge` adds the fixed scores of the tests without history. The numbers below come from a toy model trained on a few made-up rows:

```json
{"test/test_uart.c::test_send_writes_data": 0.371, "test/test_uart.c::test_irq_stores_byte": 0.242,
 "test/test_uart.c::test_parity": 0.147, "test/test_uart.c::test_read_with_timeout": 0.0}
```

### 23: `DurationProvider.durations(tests, runs)`

`dict[TestId, float]`, seconds, always above 0. A test without a recorded duration gets the default.

```json
{"test/test_uart.c::test_send_writes_data": 12.55, "test/test_uart.c::test_irq_stores_byte": 3.25,
 "test/test_uart.c::test_parity": 0.55, "test/test_uart.c::test_read_with_timeout": 3.25}
```

### 24: `ChangeGate.no_functional_change(changed, change_tags)`

A single `true` or `false`. If true, the pipeline returns an empty campaign.

### 25: `CampaignBuilder.build(risks, durations, budget_s, settings)` → `Campaign`

`settings` is **`CampaignSettings`**: `{"theta_lo": 0.01, "theta_hi": 0.8}`. The builder has its own settings from `[campaign]` (`score`, `exponent`, `stretch`, `stretch_risk`, `overhead_s`); `efficiency` below is `risk / duration` as in the older example, while the default now is `risk / (duration + overhead_s)` with `overhead_s = 0.5`, and the budget still counts the real `duration_s`.

**`Campaign`**: `items` in run order (`CampaignItem`: `test`, `risk`, `duration_s`, `efficiency`), `budget_s`. With a budget of 15 s and the numbers above:

```json
{"items": [{"test": "test/test_uart.c::test_parity", "risk": 0.147, "duration_s": 0.55, "efficiency": 0.266},
           {"test": "test/test_uart.c::test_irq_stores_byte", "risk": 0.242, "duration_s": 3.25, "efficiency": 0.074}],
 "budget_s": 15.0}
```

`test_send_writes_data` has the highest risk but does not fit after the other two, whose risks together (0.389) are above its own (0.371).

## Arrows of pipeline D, C, import and replay

All examples here are illustrations.

**History file → `HistorySource.commits()` → `CommitRecord`** (built): `commit`, `date`, `full_run`, `runs` (list of `TestRun`). File format: README "History file".

```json
{"commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z", "full_run": true,
 "runs": [{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z",
           "outcome": "passed", "duration_s": 12.4, "source": "imported", "selected_by_tool": false,
           "full_run": true, "provisional": false}]}
```

**`CatalogUpdater.update(found, before)` → `CatalogChange`**: `changed` (new or updated `TestCase` entries), `inactive` (ids).

```json
{"changed": [{"id": "test/a.c::test_new", "name": "test_new", "file": "test/a.c", "tags": ["uart"]}],
 "inactive": ["test/a.c::test_removed"]}
```

(a `TestCase` has all its fields; shortened here)

**`Round`**, saved as `rounds/<commit>.json`: `commit`, `date`, `budget_s`, `changed`, `change_tags`, `features` (the whole `FeatureTable`), `risks`, `campaign`, `model_version`, `theta_lo`, `theta_hi`, `modules`, `recall` (recall mode: the campaign did not decide what ran).

```json
{"commit": "ff8f84f", "date": "2025-03-14T10:22:00Z", "budget_s": 15.0, "changed": [], "change_tags": null,
 "features": {"columns": ["..."], "tests": ["..."], "values": [["..."]]},
 "risks": {"test/test_uart.c::test_parity": 0.147}, "campaign": null, "model_version": "0001",
 "theta_lo": 0.01, "theta_hi": 0.8, "modules": {"RiskModel": "xgboost@1"}}
```

**`TrainingSetBuilder.build(rounds, runs)` → `TrainingSet`**: `rows` (`FeatureTable`, a test may appear in many rows), `labels` (true = failed), `weights`.

```json
{"rows": {"columns": ["relevance", "fixed_score"], "tests": ["test/a.c::one", "test/a.c::one"],
          "values": [[1.0, 1.0], [0.0, 0.0]]},
 "labels": [true, false], "weights": [1.0, 1.0]}
```

**`RiskModel.train(rows, labels, weights, base)` → bytes**, then `ModelStore.put_model(bytes, ModelMeta)` → version string, then **`State`**:

```json
{"last_analyzed_commit": "ff8f84f", "current_model": "0001"}
```

**Results file** of `tsel update --results` (see `examples/results.example.json`): `full_run`, `runs` (`test`, `outcome`, `duration_s`), optionally `commit`. The commit and date of the runs are those of `--commit`.

**`Evaluator.evaluate(campaign, outcomes)` → `Metrics`**: `caught`, `missed`, `recall`, `precision`, `f1`, `time_s`, `tests_run`, `apfdc` (only when the campaign orders every test that ran). `Baseline.choose(ctx, tests, durations, budget_s)` returns a `Campaign`; `Report.write(list of MethodResult, folder)` writes `results.md` and `results.json`. A `MethodResult` is one row: `table`, `method`, `repeats`, and per change a `ChangeResult` (`commit`, `Metrics` for `overall`, `new` and `repeat` failures, `full_time_s`, `apfdc`).

```json
{"caught": 1, "missed": 0, "recall": 1.0, "precision": 0.5, "f1": 0.667, "time_s": 3.8, "tests_run": 2, "apfdc": null}
```

## Seeing these values for a real run

Every pipeline saves each step's value as a file in `<workspace>/intermediates/`, see README "Run snapshots".
