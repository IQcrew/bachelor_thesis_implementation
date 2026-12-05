# Data flow: what passes between the modules

Types are in [`types.py`](../src/tsel/types.py), interfaces in [`ports/`](../src/tsel/ports/), the design in the [README](../README.md). To see real values of every step, open a folder of `<workspace>/intermediates/` (README "Run snapshots").

## Common rules

- A saved object has `"schema_version": 1` (left out below). `serialize.to_dict()` writes, `serialize.from_dict(Type, data)` reads.
- A test id is `"<test file>::<name>"`; an entity is identified by its `key`.
- Times are UTC (`2025-03-14T10:22:00Z`). A missing number is `null`, never 0.

## Pipeline A (`select`)

| # | From → value | Type |
|---|---|---|
| 1 | `VersionControl.commit`, `.diff`, `.files_at` | `CommitInfo`, `Diff`, `SourceTree` |
| 2 | `FileLister.list_files` | `FileList` |
| 3 | `SourceParser.parse_file` | `FileFacts` per file |
| 4 | `CodeIndexer.build_index` (new and old commit) | `CodeIndex` |
| 5 | `ChangeLocator.changed_entities` | `list[Entity]` |
| 6 | `Tagger.tag_change`, `.tag_test` | `ChangeTags`, `TestTags` |
| 7 | pipeline puts together | `ChangeContext`, `list[TestCase]` |
| 8 | each `FeatureProvider.compute` → `InputBuilder.join` | `FeatureTable` |
| 9 | `ColdStartScorer.risk`, joined as column `fixed_score` | `dict[TestId, float]` |
| 10 | `HistoryGate.split` | two lists of `TestId` |
| 11 | `InputTransform.transform` → `RiskModel.predict` → `RiskMerger.merge` | `dict[TestId, float]` |
| 12 | `DurationProvider.durations` | `dict[TestId, float]`, seconds > 0 |
| 13 | `ChangeGate.no_functional_change` | `bool` |
| 14 | `CampaignBuilder.build` | `Campaign` |

## Pipelines D, C, import, replay, evaluate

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
| `ChangeContext` | `base`, `head`, `diff`, `changed`, `index`, `change_tags`, `runs` (older only), `commits` (of main, oldest first), `old_index`, `tag_groups`, `change_labels`, `tag_categories` |
| `FeatureTable` | `columns`, `tests` (one per row), `values` (rows in column order, `null` = missing) |
| `CampaignSettings` | `theta_lo`, `theta_hi`, `target_share`, `window`, `cap_share`, `gate_risk` |
| `Campaign` | `items` in run order (`test`, `risk`, `duration_s`, `efficiency`), `budget_s` |
| `Round` | `commit`, `date`, `budget_s`, `changed`, `change_tags`, `features`, `risks`, `campaign`, `model_version`, `theta_lo`, `theta_hi`, `modules`, `recall` |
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
