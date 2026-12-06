# Data flow: what passes between the modules

Types are in [`types.py`](../src/tsel/types.py), interfaces in [`ports/`](../src/tsel/ports/), the design in the [README](../README.md). To see real values of every step, open a folder of `<workspace>/intermediates/` (README "Run snapshots").

## Common rules

- A saved object has `"schema_version": 1` (left out below). `serialize.to_dict()` writes, `serialize.from_dict(Type, data)` reads.
- A test id is `"<test file>::<name>"`; an entity is identified by its `key`.
- Times are UTC (`2025-03-14T10:22:00Z`). A missing number is `null`, never 0.

## Pipeline A (`select`)

Blue = stored data; dotted = read; thick = write. Arrow numbers match the table.

```mermaid
flowchart TD
  VCS["VersionControl<br/>git_cli"]
  FL["FileLister<br/>globs, json"]
  PAR["SourceParser<br/>c_raw, cached"]
  IDX["CodeIndexer<br/>graph"]
  LOC["ChangeLocator<br/>by_hash"]
  TAG["Tagger<br/>llm_tagger, cached"]
  LLM["LlmClient<br/>local_llama"]
  CTX["pipeline puts together<br/>ChangeContext"]
  FEAT["FeatureProviders<br/>history, static_graph,<br/>relevance, change_scope<br/>(opt-in: executed, change_labels,<br/>change_shape, test_side)"]
  JOIN["InputBuilder<br/>join"]
  COLD["ColdStartScorer<br/>fixed_score"]
  GATE["HistoryGate<br/>min_runs"]
  TR["InputTransform<br/>commit_log_zscore, none"]
  MODEL["RiskModel<br/>xgboost, logreg"]
  MERGE["RiskMerger<br/>union"]
  DUR["DurationProvider<br/>run_statistic"]
  CG["ChangeGate<br/>entities_and_flag"]
  CB["CampaignBuilder<br/>threshold_budget"]
  OUT["select command:<br/>print and save"]
  CAT[("CatalogStore")]
  RS[("RunStore")]
  RO[("RoundStore")]
  MS[("ModelStore")]
  ST[("StateStore")]
  CS[("CacheStore")]

  VCS -->|"1 CommitInfo, Diff, SourceTree"| PAR
  FL -->|"2 FileList"| PAR
  PAR -->|"3 FileFacts"| IDX
  PAR -->|"3 FileFacts"| LOC
  IDX -->|"4 CodeIndex new, old"| CTX
  LOC -->|"5 list of Entity"| CTX
  VCS -->|"1 Diff"| TAG
  CAT -.->|"TagSet"| TAG
  TAG <-->|"prompt, answer"| LLM
  TAG -->|"6 ChangeTags, TestTags"| CTX
  CAT -.->|"7 list of TestCase"| CTX
  RS -.->|"7 older TestRun"| CTX
  CTX -->|"7 ChangeContext"| FEAT
  FEAT -->|"8 FeatureTables"| JOIN
  JOIN -->|"8 FeatureTable"| COLD
  COLD -->|"9 fixed_score column"| TR
  RS -.-> GATE
  GATE -->|"10 with history, without"| MODEL
  TR -->|"11 FeatureTable"| MODEL
  ST -.->|"current model"| MODEL
  MS -.->|"bytes, ModelMeta"| MODEL
  MODEL -->|"11 risks"| MERGE
  COLD -->|"11 risks without history"| MERGE
  RS -.-> DUR
  LOC -->|"5"| CG
  TAG -->|"6"| CG
  MERGE -->|"11 risks"| CB
  DUR -->|"12 seconds per test"| CB
  CG -->|"13 bool"| CB
  RO -.->|"earlier rounds"| CB
  CB -->|"14 Campaign"| OUT
  CB ==>|"Round"| RO
  PAR <-.-> CS
  TAG <-.-> CS
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class CAT,RS,RO,MS,ST,CS store
```

| # | From → value | Type |
|---|---|---|
| 1 | `VersionControl.commit`, `.diff`, `.files_at` | `CommitInfo`, `Diff`, `SourceTree` |
| 2 | `FileLister.list_files` | `FileList` |
| 3 | `SourceParser.parse_file` | `FileFacts` per file |
| 4 | `CodeIndexer.build_index` (new and old commit) | `CodeIndex` |
| 5 | `ChangeLocator.changed_entities` | `list[Entity]` |
| 6 | `Tagger.tag_change`, `.tag_test` (not with `[llm] enabled = false`: no Tagger, `ChangeTags` is `null`) | `ChangeTags`, `TestTags` |
| 7 | pipeline puts together | `ChangeContext`, `list[TestCase]` |
| 8 | each `FeatureProvider.compute` → `InputBuilder.join` | `FeatureTable` |
| 9 | `ColdStartScorer.risk`, joined as column `fixed_score` | `dict[TestId, float]` |
| 10 | `HistoryGate.split` | two lists of `TestId` |
| 11 | `InputTransform.transform` → `RiskModel.predict` → `RiskMerger.merge` | `dict[TestId, float]` |
| 12 | `DurationProvider.durations` | `dict[TestId, float]`, seconds > 0 |
| 13 | `ChangeGate.no_functional_change` | `bool` |
| 14 | `CampaignBuilder.build` | `Campaign` |

### With `[llm] enabled = false`

What the pipelines do differently; everything else is as above.

```mermaid
flowchart TD
  CFG["workspace.toml<br/>[llm] enabled = false"] --> ASM["assembly"]
  ASM -->|"no Tagger, no LlmClient"| CTX["ChangeContext<br/>change_tags = null"]
  ASM -->|"features without relevance, change_labels"| FEAT["FeatureProviders"]
  ASM -->|"builtin default model off"| RISK["risk: fixed score<br/>static part only"]
  FEAT --> TBL["FeatureTable<br/>no tag columns"]
  TBL --> RISK
  TBL ==>|"features, modules without Tagger"| RO[("RoundStore")]
  TBL ==>|"training: columns of the rounds"| MS[("ModelStore<br/>ModelMeta.features")]
  RO -.->|"mode check: select, train"| CHK{"all rounds and the<br/>current model of this mode?"}
  MS -.-> CHK
  CHK -- no --> ERR["error: use a new workspace"]
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class RO,MS store
```

- `Round.modules` has an entry `Tagger` only if the tagger was used. That entry is the mode of the round.
- `ModelMeta.features` lists the columns a model reads. With the model off, none of them is a tag column.

## Pipelines D, C, import, replay

```mermaid
flowchart TD
  FILE[("History file<br/>JSON")]
  HS["HistorySource<br/>history_json"]
  SIMF[("Simulated changes<br/>JSON")]
  SIM["SimulatedSource<br/>simulated_json"]
  PAR["SourceParser<br/>c_raw"]
  TAG["Tagger<br/>llm_tagger"]
  UPD["CatalogUpdater<br/>sync"]
  A["steps of A<br/>up to the inputs"]
  TSB["TrainingSetBuilder<br/>from_rounds"]
  MODEL["RiskModel<br/>xgboost, logreg"]
  CAT[("CatalogStore")]
  RS[("RunStore")]
  RO[("RoundStore")]
  MS[("ModelStore")]
  ST[("StateStore")]

  FILE --> HS
  HS -->|"CommitRecord: import"| RS
  HS -->|"CommitRecord: replay"| A
  PAR -->|"list of FoundTest"| UPD
  TAG -->|"TestTags"| UPD
  UPD ==>|"CatalogChange"| CAT
  A ==>|"Round with FeatureTable"| RO
  A ==>|"results as TestRun"| RS
  RO -.->|"list of Round"| TSB
  RS -.->|"list of TestRun"| TSB
  SIMF --> SIM
  SIM -->|"SimulatedChange"| TSB
  TSB -->|"TrainingSet"| MODEL
  MODEL ==>|"bytes and ModelMeta"| MS
  MS -->|"version"| ST
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class FILE,SIMF,CAT,RS,RO,MS,ST store
```

## Evaluate

```mermaid
flowchart TD
  FILE[("History file<br/>JSON")] --> HS["HistorySource"]
  HS -->|"CommitRecord"| SPLIT["Split in time:<br/>training, held out"]
  SPLIT -->|"training commits"| TRAIN["TrainingSetBuilder<br/>+ RiskModel"]
  SPLIT -->|"held-out commits"| PRED["Tool settings<br/>and Baselines"]
  TRAIN -->|"model"| PRED
  PRED -->|"Campaign + outcomes"| EV["Evaluator<br/>metrics"]
  EV -->|"MethodResult"| REP["Report<br/>tables"]
  REP ==> OUT[("results.md, results.json<br/>reports/evaluation/")]
  CACHE[("Cache<br/>cache/")] <-.-> SPLIT
  classDef store fill:#d0ebff,stroke:#1971c2,color:#000
  class FILE,OUT,CACHE store
```

## Types passed by D, C, import, replay, evaluate

| From → value | Type |
|---|---|
| `HistorySource.commits` | `CommitRecord` |
| `SimulatedSource.changes` | `SimulatedChange` |
| `CatalogUpdater.update` | `CatalogChange` |
| D → `RoundStore` | `Round` |
| `TrainingSetBuilder.build` | `TrainingSet` |
| `RiskModel.train` → `ModelStore.put_model` | bytes, `ModelMeta` → version string |
| `StateStore` | `State` |
| `Evaluator.evaluate`, `Baseline.choose`, `Report.write` | `Metrics`, `Campaign`, `list[MethodResult]` |

## Types

| Type | Fields |
|---|---|
| `CommitInfo` | `sha`, `parents`, `date`, `message` |
| `SourceTree` | `commit`, `files` (`SourceFile`: `path`, `content`, `content_hash`) |
| `Diff` | `base`, `head`, `files` (`FileDiff`: `path`, `status` = added \| modified \| deleted \| renamed, `old_path`, `hunks`, `patch`) |
| `FileFacts` | `path`, `entities`, `mentions`, `tests` (`FoundTest`), `warnings` |
| `Entity` | `key`, `name`, `kind` (function, isr, macro, variable, type, macro_invocation, register), `file`, `hash`, `static`, `params`, `variadic`, `register_block`, `constants`, `indirect_calls` |
| `Mention` | `source` (entity key), `name`, `usage` (call, read, write, address, type), `args`, `member`, `why` |
| `FoundTest` | `id`, `name`, `file`, `uses`, `content_hash` |
| `CodeIndex` | `entities`, `references` (`source` depends on `target`; kinds calls, reads, writes, refers, uses_macro, uses_type), `referenced_by`, `test_map` (entity → tests), `unresolved`, `warnings` |
| `Tag` | `name`, `description`, `group`, `category` |
| `ChangeTags` | `tags`, `no_functional_change`, `slight` (`null` as a whole = tagger off) |
| `TestTags` | `tags`, `suggested` (`Tag`), `slight` |
| `TestCase` | `id`, `name`, `file`, `tags`, `tagged_by`, `requirements`, `spec`, `description`, `active`, `suggested_tags`, `slight` |
| `TestRun` | `test`, `commit`, `date`, `outcome`, `duration_s`, `source` (imported \| recorded), `selected_by_tool`, `full_run`, `provisional` |
| `ChangeContext` | `base`, `head`, `diff`, `changed`, `index`, `change_tags`, `runs` (older only), `commits` (of main, oldest first), `old_index`, `tag_groups`, `change_labels`, `tag_categories`, `past_tags` (commit → its `ChangeTags`, for the co-occurrence relevance) |
| `FeatureTable` | `columns`, `tests` (one per row), `values` (rows in column order, `null` = missing) |
| `CampaignSettings` | `theta_lo`, `theta_hi`, `target_share`, `window`, `cap_share`, `gate_risk`, `explore_share`, `explore_seed`, `explore_max_weight` |
| `Campaign` | `items` in run order (`test`, `risk`, `duration_s`, `efficiency`), `budget_s` |
| `Exploration` | `probability` (p), `seed`, `items` (the drawn tests, efficiency 0) |
| `TrainingSet` | `rows` (`FeatureTable`), `labels`, `weights` |
| `Round` | `commit`, `date`, `budget_s`, `changed`, `change_tags`, `features`, `risks`, `campaign`, `model_version`, `theta_lo`, `theta_hi`, `modules`, `recall`, `exploration` |
| `ModelMeta` | `module`, `module_version`, `trained_on`, `features`, `history_variant`, `input_transform` |
| `State` | `last_analyzed_commit`, `current_model` |
| `Metrics` | `caught`, `missed`, `recall`, `precision`, `f1`, `time_s`, `tests_run`, `apfdc` |

## Examples

```json
{"sha": "ff8f84f", "parents": ["1e3365c"], "date": "2025-03-14T10:22:00Z", "message": "send sets a control bit"}
```
```json
{"tags": ["uart"], "no_functional_change": false, "slight": []}
```
```json
{"columns": ["static_path", "distance_min"], "tests": ["test/test_uart.c::test_send", "test/test_uart.c::test_irq"],
 "values": [[1.0, 1.0], [0.0, null]]}
```
```json
{"items": [{"test": "test/test_uart.c::test_parity", "risk": 0.147, "duration_s": 0.55, "efficiency": 0.14}],
 "budget_s": 15.0}
```

The `FileFacts` and graph formats on a small project, with golden files: [tests/fixtures/mini_c](../tests/fixtures/mini_c/README.md).
