# Choosing Tests under a Time Limit: prototype

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit* (FI MU).
For a code change in a C project, it estimates how likely each test is to fail and picks the tests that fit a time budget `B`.
It runs offline, as a command-line tool on a workspace folder. The prototype runs on Windows; nothing may block a Linux version.

This README is the single design document. How to install and use the tool: [MANUAL.md](MANUAL.md). Formats between the modules, with examples: [docs/data_flow.md](docs/data_flow.md). Measured results: [docs/evaluation/](docs/evaluation/summary.md).

## Scores

Relevance → risk → efficiency:

- **Relevance score** (language model), 0-1: how likely the change affects a test. An input of the model, not a failure probability. It comes from tag overlap, see "Relevance by tags".
- **Risk score** `r(t)` (ML model), 0-1: estimated probability that the test fails on this change; `theta_lo` and `theta_hi` apply to it. For a test without history the **fixed score** (static analysis and relevance) plays this role; while the workspace has too few failures the **default model** does ("Default model").
- **Efficiency score** (campaign builder): by default `r(t) / (d(t) + o)`, failure probability per second of test time, where `o` = `overhead_s` (default 0.5 s) stands for what a test costs besides its run: start, setup, result handling. The budget `B` and every time reported stay the real durations. Other scores are a setting (`[campaign] score`): `linear`, `duration_power` (`r / c^p`), `risk_power` (`r^k / c`), `hazard` (`-ln(1 - r) / c^p`), with `c = d + o`; `stretch` lets tests of risk ≥ `stretch_risk` run past `B` by that share of it. Measured in [docs/evaluation/campaign_score.md](docs/evaluation/campaign_score.md).

## Model inputs

One row per (change, test) pair, **27 columns** (current code, `src/tsel/modules/features/`). A missing value stays missing; XGBoost handles it. No column names a test, a file or a tag, so the tag set can be edited at any time. A group is switched off by removing it from `[modules] features`.

| # | Column | Group | Meaning |
|---:|---|---|---|
| 1 | `failure_rate_last_20` | history | (failures + 1) / (runs + 2) over the last 20 runs of the test; missing without runs |
| 2 | `failure_rate_last_100` | history | the same over the last 100 runs |
| 3 | `runs_last_7_days` | history | runs of the test in the last 7 days |
| 4 | `runs_last_28_days` | history | runs of the test in the last 28 days |
| 5 | `commits_since_failure` | history | commits on main since the test last failed; missing if it never failed |
| 6 | `static_path` | static graph | 1 if any changed entity reaches the test in the dependency graph, else 0 |
| 7-9 | `distance_min`, `_median`, `_max` | static graph | shortest path from a changed entity to the test (1 = the test uses it directly; 0 = the test itself changed) |
| 10-12 | `tree_size_min`, `_median`, `_max` | static graph | entities that depend on the changed entity, directly or indirectly |
| 13-15 | `max_outdegree_min`, `_median`, `_max` | static graph | most entities used by one entity on the shortest path |
| 16-18 | `paths_min`, `_median`, `_max` | static graph | number of different paths to the test (capped at 10^15) |
| 19-21 | `interface_paths_min`, `_median`, `_max` | static graph | the same, 0 if the changed entity is `static` |
| 22 | `fixed_score` | fixed score | hand-set score, 0-1: mean of 1 / distance and `relevance`; lets the model learn when to trust it |
| 23 | `relevance` | tags (LLM) | tag overlap of the change and the test, 0-1, see "Relevance by tags" |
| 24 | `tag_change_count` | tags (LLM) | number of tags of the change |
| 25 | `tag_test_count` | tags (LLM) | number of tags of the test |
| 26 | `aspect_risk` | tags (LLM) | per change: how many of 7 risky general aspects it has, a slightly touched one counting 0.5 |
| 27 | `change_scope` | change (computed) | 0 one function, 1 one module (files of one name), 2 more; from the diff |

- Columns 7-21 are the minimum, median and maximum over the changed entities that reach the test; all are missing when none does (`static_path` is then 0). Details: "`static_graph` inputs".
- Columns 24-27 are the same for every test of a change. They shift the risk of the whole change, which average mode turns into more or less test time for it.
- The risky aspects of `aspect_risk` are `boundaries_limits`, `numeric_precision`, `memory_buffers`, `indexing_iteration`, `state_lifecycle`, `timing` and `interrupts_callbacks`; other general aspects are not counted.
- Columns 7-21 go through `input_transform` before the model sees them ("Pre-processing"). Duration is not an input.
- The history windows (`windows`, `days`) are workspace settings; `runs_last_7_days` and `runs_last_28_days` stay on.
- Importance of the columns: [docs/evaluation/feature_importance.md](docs/evaluation/feature_importance.md).

## Default model

A workspace without its own model scores its tests with the **default model** instead of the fixed score. It is on by default.

| | |
|---|---|
| Files | `src/tsel/models/default_c.bin` (the model), `default_c.json` (its metadata), `default_c.md` (how it was made) |
| Used | until the workspace has its own model **and** `min_failures` (10) failures; then the own model takes over |
| Setting | `[risk] default_model`: `"builtin"` (default), a path to another `.bin`, `""` = off (fixed score) |
| Trained on | the older commits of cJSON and rtdrive, with the history columns blank on half of the rows, so it works without history |
| Inputs | all columns except the history ones (those are missing); the model's own `input_transform` is applied |
| Not | the base of the own training: that is `[risk] base_model`, empty by default |
| Retrain | `python tools/default_model_study.py --project NAME WS HISTORY ... --out DIR --save-default FILE` |

Measured by `tools/default_model_study.py` ([docs/evaluation/default_model/results.json](docs/evaluation/default_model/results.json)): failing (change, test) pairs found among the top 10 % of the tests of each change, history columns blank (a new workspace), held-out commits.

| Test project | Fixed score | Default model trained on the other project only | Own model |
|---|---|---|---|
| cJSON | 45 % | 61 % | 59 % |
| rtdrive | 32 % | 37 % | 48 % |

On rtdrive the model trained on cJSON ranks better than the fixed score at the top 10 % but its average precision is lower (0.109 against 0.131); on a project it was not trained on the result is mixed.

## Recall mode

In recall mode the tool only predicts: it does not influence which tests run or their results.

- Ideally all tests run. A subset also works if it is chosen independently of the model, for example by Bazel.
- Its runs are **runs the tool did not choose** (`selected_by_tool: false`). Once recorded for a commit of main (D), they feed the history inputs and count towards `min_runs`. Recall runs of a pull request do not enter the history.
- Predictions are compared with the real results. Only a run of all tests shows every missed failure; with a subset, tests that did not run are left out.
- **Reward** (idea, not designed): mostly for the risk of each test, partly for the order of the tests, like the loss of the Google study (Mehnaz et al., 2026). The risk must stay close to a probability.

**Open: what if all tests are run through the tool?** Then there are no recall runs and no nightly full runs, only runs the tool chose. The history inputs get no new data, and a test never reaches `min_runs`. Options to compare later:

1. **Exploration slice.** Each time, a small random share of all tests runs as well. It is drawn independently of the model, so these runs count as runs the tool did not choose, also when the model picked the same test. Drawing only from the unselected tests would not do: those runs would cover only changes where the model saw low risk.
2. **Separate inputs from chosen runs.** Their history is computed on its own, as extra model inputs, and the selection bias is accepted.
3. **Correction by pick probability.** Each chosen run is weighted by how likely the test was to be picked. The current campaign rule has no chance in it (a test is picked or not), so this needs a random part, such as option 1.

Preferred for now: option 1. It keeps one meaning for the history inputs and shows failures the tool would have missed. Its cost is test time: with a 5 % share a test gets 20 such runs in about 400 changes.

## Relevance by tags

The language model only assigns tags; an algorithm compares them.

1. **Tests are tagged before any pull request**, by `tsel add-tests` and by D. The tags are stored in the catalog.
2. **A pull request costs one model call for its whole change set** (the diff). It returns tags from the tag set and the "no functional change" flag. A test that is new in the pull request, and so not in the catalog, needs one more call; its tags are used but not stored.
3. **A tag has one of three strengths** for a change or a test: 0 (not touched), half (slightly touched) or 1 (main). The model picks a level by name (`main`, `slight`); it is never asked for a decimal, which a small model would invent. Stored as `tags` (everything above 0) and `slight` (those at half), so an entry without `slight` counts all its tags as main.
4. **Overlap** between the change's tags `C` and each test's tags `T` gives the relevance score: plain arithmetic, no model call. It is the cosine of two vectors over the tag set. The entry of tag `x` is its strength (`s_C`, `s_T`: 0, 0.5 or 1) times how rare the tag is among the tests, `w(x) = ln(1 + N / n(x))` (`N` tagged tests, `n(x)` of them with tag `x`):

   `relevance = Σ s_C(x) s_T(x) w(x)² / (sqrt(Σ (s_C(x) w(x))²) · sqrt(Σ (s_T(x) w(x))²))`

   A tag that most tests carry says little. Change tags that no test carries are left out. A change or test with only slight tags scores like one with only main tags. Missing if the tagger is off or the test has no tags. The general aspects (category `general`) are not part of the overlap; they enter through `aspect_risk`.
5. **Tags name functionality.** The tag set holds only features and areas of the code, not test levels, tooling, the build or the kind of a change: such tags sit on many tests and say nothing about what breaks.
6. **A test is tagged from its own code.** The model sees the test function and the functions of its file that it uses, not the whole file, which would give every test of a file the same tags.
7. **Only existing tags count.** The `Tagger` checks the answer. If it names a tag that is not in the set, it asks again, up to two more times, then drops the unknown names. Two other answers are questioned once, and the next one counts: a copy of 12 or more neighbouring tags of the list, and no tag for a change said to be functional. The number of tags is not limited.
8. **New tags need a person.** When a new test is added to the catalog, the model may also suggest a tag that is not in the set. The suggestion is kept apart from the test's tags (catalog field `suggested_tags`: name and description). Only when a developer approves it is the tag added to `tags.yaml` and to the test's `tags`. Changes never suggest tags.

In the code: the retries and the suggestions (`llm_tagger`) and the catalog field `suggested_tags`. Not yet: storing the suggestions of new tests (`CatalogUpdater`) and approving them.

Which columns the tags give the model: see "Model inputs". Tags, groups and categories have no columns of their own.

**Built but off by default, not evaluated** (not in `features`, not model inputs): `change_labels` (one more model call per change: its kind from a closed list, and whether behaviour changes; 13 kind columns are too many for the failing changes we have), `change_shape` (counts from the diff: entities by kind, lines, files, edited conditions or constants) and `test_side` (the test's level from its folder, its own duration and failure count).

## Terms

| Term | Meaning |
|---|---|
| workspace | folder for one project (component): settings and, by default, all stored data |
| test case, test run | one test function; one execution of it on one commit, with outcome and duration |
| round | what the tool did for one change: changed entities, tags, inputs, risks, model version, thresholds, campaign |
| entity | named piece of C code: function, interrupt handler, macro, variable, type, register |
| tag | name of a feature or area of the project (a driver, a protocol), from the workspace's fixed tag set |
| base model | model trained on the history of many components, using only inputs that mean the same in every project |
| campaign | the chosen tests for a change, in run order |
| `B` | time budget of one call, in seconds |
| `theta_lo`, `theta_hi` | lower and upper risk thresholds (workspace settings) |

## Main requirement: modularity

Every part will be replaced or upgraded later: the static analysis, the language model, the risk model, the storage. So:

1. The tool is a set of **modules**. Each module does one job behind a small **interface** (a Python `Protocol` in `ports/`).
2. Modules exchange only **plain data** (`types.py`: dataclasses that can be saved as JSON and carry a `schema_version`; the interfaces are versioned too). No tool-specific object (a tree-sitter node, an XGBoost booster, an HTTP response) ever crosses an interface.
3. **Pipelines** are written only against interfaces, never against an implementation.
4. The implementation of each interface is chosen **by name in `workspace.toml`**. Replacing one means: a new file in `modules/`, one line in the registry, one line in the settings. Nothing else changes. An interface without a setting has one default in the registry until a second implementation exists.
5. Every interface has a **contract test** that runs against every implementation of it, so a new one is checked the same way as the old one.
6. **One interface, one job, done completely.** A module can be described in one sentence without "and"; it covers its whole job, so no other module has to work around a gap in it; nothing that belongs to another job is inside it. A module that needs a bundle of jobs is several small interfaces (one adapter class may implement several of them). `RiskModel` (train, predict) is a deliberate exception: the two sides of one model type.
7. Pipelines only call modules in order; they have no logic of their own.
8. Each round records the name and version of every module it used, so an old decision can be explained.

## Prototype and production

The prototype assumes a **linear history**: commits reach the main branch one after another, and training and evaluation use them in that order. This is a deliberate simplification. The production parts only let the tool run at scale; they do not change precision or time saved, which is what the thesis shows.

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
- A test without history (fewer than `min_runs` runs that the history inputs use, see "History") does not go through the model, since running it on unrelated changes would teach little. `ColdStartScorer` gives it the fixed score from static analysis and relevance as its risk score, in one list with the model's, and thresholds and budget apply to all. The fixed score is scaled to 0-1 but is not a probability (calibration is open). In a pull request its tags are not stored. This differs from the thesis text, which switches per project; thesis to be adjusted.
- The code of a brand-new test counts as a changed entity in the pull request that adds it, so the static part of its fixed score is high there.
- A new test whose risk score is never high enough never runs and stays new; the nightly full runs on main (the main source of training labels) give it its first runs.
- Results of pull requests do not reach the training data. Later: promoting them after the merge; after a squash or rebase this needs the API of the review system (NXP platform not known yet).
- Rejected alternative: metadata in the analysed repository under `.tsel/`, changed in the pull request. The thesis text still describes it as the production design; thesis to be adjusted.

## State and versioning

1. All stored data, including the **test catalog and the tag set**, is reached only through the store interfaces and lives at the location set in `[store]` of `workspace.toml`. No other code assumes a folder.
2. The **dependency graph is a cache** of facts per file. The key is the file path, content hash, parser version and parser config (the facts contain the path). Entries are immutable and written atomically (temporary file, then rename).
3. Unchanged files are found in the cache, so only the changed files of a commit are analysed.
4. The model learns only from commits on the main branch. A run of any other commit has `provisional: true` and is neither training data nor a history input.
5. Only the catalog and the pointer `state.json` (last analysed main commit, current model version) are changed in place. Models are versioned files, never overwritten.
6. The cache can be deleted at any time and is rebuilt. Models can be rebuilt from the stored data by training or replay.
7. **The tool's history is not the tests' real history.** The tool knows only the results that were given to it, by `tsel update --results` (D: after a merge, including recall runs and nightly runs of main) or by `tsel import` and the replay (old results). A test run outside these is not in the history, however often it ran. In the replay of the examples, the imported CI results stand in for recall runs (`source: imported`, `selected_by_tool: false`).

## Modules and interfaces

| Interface | Its one job | First implementation |
|---|---|---|
| `VersionControl` | read commits, diffs, files from the repository | `git_cli` |
| `FileLister` | say which files are sources and which are tests | `globs` (the patterns of `workspace.toml`), `json` (a prepared list) |
| `SourceParser` | turn one file into facts | `c_raw` (our own parser of raw C, all `#if` branches), wrapped by `CachedParser` |
| `CodeIndexer` | link the facts into a dependency graph | `graph` |
| `ChangeLocator` | find the changed entities | `by_hash` |
| `LlmClient` | answer a prompt | `local_llama` (Qwen); `api` not built |
| `Tagger` | assign tags from the fixed set (and suggest new ones for a new test) | `llm_tagger`, wrapped by `cached` |
| `TagSetDrafter` | propose a tag set (optional) | not built |
| `RelevanceRater` | rate a test for a change directly with the model (later, if tag overlap is too weak) | - |
| `CatalogStore`, `RunStore`, `RoundStore`, `ModelStore`, `CacheStore`, `StateStore` | keep one kind of data each | `local_files` implements all six |
| `HistorySource` | read old results | `history_json` |
| `SimulatedSource` | read simulated failing changes, for training only | `simulated_json` |
| `CatalogUpdater` | bring the catalog in line with the parsed tests (C) | `sync` |
| `FeatureProvider` | compute one input group | `history`, `static_graph`, `relevance`, `change_scope`; off by default: `change_labels`, `change_shape`, `test_side` |
| `InputBuilder` | join the groups into one row per test | `join` |
| `InputTransform` | rescale the inputs of one change for the model | `none`, `commit_log_zscore` |
| `DurationProvider` | give the duration of each test | `run_statistic` (median, mean) |
| `HistoryGate` | split tests by history | `min_runs` |
| `RiskMerger` | merge the two risk lists into one | `union` |
| `RiskModel` | learn the risk score, predict it | `xgboost`, `logreg` |
| `ColdStartScorer` | risk score of tests without history | `fixed_score` |
| `TrainingSetBuilder` | make the training rows | `from_rounds` |
| `ChangeGate` | decide "no functional change" | `entities_and_flag` |
| `CampaignBuilder` | choose the tests in order | `threshold_budget` (score selectable, see "Scores") |
| `Evaluator`, `Baseline`, `Report` | measure campaigns; choose tests in a simple way; present results | `metrics`, one per baseline, `tables` |
| `RunSnapshots` | keep what each step of the latest runs produced, to read | `json_folder` |


The signatures (`ports/`); every module also has `name` and `version`:

```python
class VersionControl(Protocol):
    def commits(self, base: str, head: str) -> list[CommitInfo]: ...     # range, oldest first
    def main_commits(self, until: str) -> list[CommitInfo]: ...          # first parents, oldest first
    def is_on_main(self, commit: str) -> bool: ...
    def commit(self, sha: str) -> CommitInfo: ...                        # with its date
    def diff(self, base: str, head: str) -> Diff: ...
    def files_at(self, commit: str) -> SourceTree: ...

class SourceParser(Protocol):      # pure, per file
    def parse_file(self, path: str, content: str) -> FileFacts: ...
class CodeIndexer(Protocol):
    def build_index(self, facts: list[FileFacts]) -> CodeIndex: ...      # graph, reverse graph, entity -> tests
class ChangeLocator(Protocol):
    def changed_entities(self, old: list[FileFacts], new: list[FileFacts], diff: Diff) -> list[Entity]: ...

class LlmClient(Protocol):
    def complete(self, prompt: str) -> str: ...
class Tagger(Protocol):
    def tag_change(self, diff: Diff, tagset: TagSet) -> ChangeTags: ...  # with the no-functional-change flag
    def tag_test(self, test: TestCase, source: str, tagset: TagSet) -> TestTags: ...  # tags, suggested new tags
class TagSetDrafter(Protocol):
    def draft_tagset(self, sources: list[SourceFile]) -> TagSet: ...
class RelevanceRater(Protocol):    # later
    def rate(self, diff: Diff, test: TestCase, source: str) -> float: ...

class CatalogStore(Protocol):
    def tests(self, active_only: bool = False) -> list[TestCase]: ...
    def get_test(self, test: TestId) -> TestCase | None: ...
    def put_tests(self, tests: list[TestCase]) -> None: ...
    def mark_inactive(self, tests: list[TestId]) -> None: ...
    def tagset(self) -> TagSet: ...
    def put_tagset(self, tagset: TagSet) -> None: ...
class RunStore(Protocol):
    def add_runs(self, runs: list[TestRun]) -> None: ...                 # a run carries full_run of its commit
    def runs(self, before: datetime | None = None, after: datetime | None = None,
             test: TestId | None = None, commit: str | None = None,
             provisional: bool | None = False,
             selected_by_tool: bool | None = None) -> list[TestRun]: ... # strictly older than before; None = both
class RoundStore(Protocol):        # a round keeps its FeatureTable
    def put_round(self, rnd: Round) -> None: ...
    def get_round(self, commit: str) -> Round | None: ...
    def rounds(self) -> list[Round]: ...
class ModelStore(Protocol):
    def put_model(self, blob: bytes, meta: ModelMeta) -> str: ...        # new version
    def get_model(self, version: str) -> bytes | None: ...
    def meta(self, version: str) -> ModelMeta | None: ...
    def versions(self) -> list[str]: ...
    def latest(self) -> str | None: ...                                  # newest; the one in use is in StateStore
class CacheStore(Protocol):        # immutable entries
    def get(self, key: str) -> bytes | None: ...
    def put(self, key: str, value: bytes) -> None: ...
class StateStore(Protocol):        # last analysed main commit, active model version
    def state(self) -> State: ...
    def set_state(self, state: State) -> None: ...

class HistorySource(Protocol):
    def commits(self) -> Iterable[CommitRecord]: ...                     # commit, its runs, full_run
class SimulatedSource(Protocol):
    def changes(self) -> list[SimulatedChange]: ...                      # training only, never history
class CatalogUpdater(Protocol):
    def update(self, found: list[FoundTest], before: list[FoundTest]) -> CatalogChange: ...

class FeatureProvider(Protocol):   # ctx: diff, changed entities, index, tags, older runs, order of commits
    def compute(self, ctx: ChangeContext, tests: list[TestCase]) -> FeatureTable: ...
class InputTransform(Protocol):    # all tests of one change
    def transform(self, table: FeatureTable) -> FeatureTable: ...
class InputBuilder(Protocol):
    def join(self, groups: list[FeatureTable]) -> FeatureTable: ...
class DurationProvider(Protocol):
    def durations(self, tests: list[TestId], runs: list[TestRun]) -> dict[TestId, float]: ...
class HistoryGate(Protocol):
    def split(self, tests: list[TestId], runs: list[TestRun]) -> tuple[list[TestId], list[TestId]]: ...
class RiskMerger(Protocol):
    def merge(self, with_history: dict[TestId, float], without: dict[TestId, float]) -> dict[TestId, float]: ...
class RiskModel(Protocol):         # stateless; only the model itself reads the bytes
    feature_names: list[str]
    def train(self, rows: FeatureTable, labels: list[bool], weights: list[float],
              base: bytes | None = None) -> bytes: ...
    def predict(self, model: bytes, rows: FeatureTable) -> dict[TestId, float]: ...
class ColdStartScorer(Protocol):
    def risk(self, rows: FeatureTable) -> dict[TestId, float]: ...       # 0-1, no training
class TrainingSetBuilder(Protocol):
    def build(self, rounds: list[Round], runs: list[TestRun]) -> TrainingSet: ...   # rows, labels, weights
class ChangeGate(Protocol):        # change_tags None = language model off
    def no_functional_change(self, changed: list[Entity], change_tags: ChangeTags | None) -> bool: ...
class CampaignBuilder(Protocol):   # efficiency = risk / duration is defined here
    def build(self, risks: dict[TestId, float], durations: dict[TestId, float],
              budget_s: float, settings: CampaignSettings) -> Campaign: ...

class Evaluator(Protocol):
    def evaluate(self, campaign: Campaign, outcomes: list[TestRun]) -> Metrics: ...
class Baseline(Protocol):
    def choose(self, ctx: ChangeContext, tests: list[TestCase], durations: dict[TestId, float],
               budget_s: float) -> Campaign: ...
class Report(Protocol):
    def write(self, results: list[MethodResult], folder: Path) -> None: ...

class RunSnapshots(Protocol):      # one SnapshotRun per pipeline call
    def start(self, command: str, info: dict | None = None) -> SnapshotRun: ...
class SnapshotRun(ABC):            # used with "with"
    def step(self, name: str, value: Value) -> Value: ...                # writes it, returns it unchanged
```

- `FileFacts`: entities (key, kind, hash of their token text; lines do not matter), the names each one mentions, test cases with what each uses and a content hash, and warnings. An entity's key is its name, for a function with the parameter types, for a static one with its file. Kinds: function, isr, macro, variable, type, macro_invocation; `CodeIndexer` adds register. Every `#if` branch is kept, so the index covers the union of build configurations. Only the `c_raw` package knows C syntax.
- cJSON uses Unity (`RUN_TEST(name)` in `tests/*.c`), rtdrive its own small framework (`T_RUN(name)` in `test/*/test_*.c`). The run macro is the signal; names are not. A test uses what its function and the helpers of its file use; `graph` keeps test code out of the graph itself and lets a test file see the statics of a `.c` file it includes. Durations come from `duration_s` in the history files.
- **Static analysis and the test catalog.** The mapping from tests to code entities is static analysis: `SourceParser` finds the test cases and what each uses, `CodeIndexer` turns that into `test_map` (entity → tests) in the cached index. The catalog (`tests.yaml`) is not part of it. It is stored data kept by `CatalogUpdater`: which tests exist, their tags, `active`, `suggested_tags`. It takes the list of found tests from the parser but holds no code links, so the mapping is rebuilt from the code for every change and never read from the catalog.
- `ChangeLocator` returns an empty list if no code changed. `CatalogUpdater` adds and tags new tests, marks missing ones inactive, never overwrites `tagged_by: person`; its `Tagger`, `CatalogStore` and the sources are given to it when it is created, as `LlmClient` is to `Tagger` and `CacheStore` to the cached wrappers.
- `HistoryGate` sends all tests past the own model while the workspace has fewer than `min_failures` failures (they get the default model's risk, or the fixed score if it is off). `DurationProvider` may use runs the tool chose; `default_duration_s` is its fallback.
- `TrainingSetBuilder`: labels only from tests that ran, only commits on main, recent runs may weigh more.
- `ModelMeta`: module name, version, trained-on commit, feature names, history variant. The risk model is found by it, not guessed from the bytes.
- Input groups stay switchable: the model gets the columns of the providers listed in `features`. The fixed score is also an input column, so the model learns when to trust it. A `Round` keeps its `FeatureTable`, so retraining uses the inputs as they were at decision time.

### Source and test files, test frameworks

`FileLister` says which files of a commit are sources and which are tests, as JSON:

```json
{"sources": ["src/pwm.c", "src/pwm.h"], "tests": ["test/test_pwm.c"]}
```

`globs` (default) makes it from `sources` and `tests` of `[project]`; a file matching both is a test. `[modules] files = "json"` reads the same form from `[project] file_list` (default `files.json` in the workspace), so a script that reads CMake or a Makefile can write it. That list is fixed: it is the same for every commit of a replay, except that files missing at a commit are dropped. A reader that follows the build files per commit is another `FileLister`, not built. Each `select` and `add-tests` keeps the list in its snapshot (step `files`).

Test cases are looked for in test files only, by the adapters in `code/c_raw/frameworks/`. A test is `<file>::<name>`.

| Adapter | Recognises | Name |
|---|---|---|
| `run_macro` | `RUN_TEST(f)` and other `test_run_macros` (Unity, greatest, rtdrive) | `f` |
| `unity` | `TEST_CASE(values)` before a function, `TEST(group, name)`, `TEST_CASE("title", "[tag]")` | function, `group.name`, title |
| `ztest` | `ZTEST`, `ZTEST_USER`, `_F`, `_P` definitions; the functions of `ZTEST_SUITE` count as used | `suite.name` |
| `cunit` | `CU_ADD_TEST`, `CU_add_test`, `CU_TestInfo` tables | function |
| `check` | `START_TEST(name)` | `name` |
| `cmocka` | `cmocka_unit_test*(f)` | `f` |
| `criterion` | `Test`, `ParameterizedTest`, `Theory` | `suite.name` |
| `plain` | every function except `main` and support functions (used by another function of the file) that matches `plain_test_pattern` (default `*`), optionally only under `plain_test_folders`; a file with only `main` is one test. Only in files where no other adapter found a test | function |

`test_frameworks = ["auto"]` (default) is every adapter but `plain`; add it as `["auto", "plain"]`.

Not built: acutest and MinUnit tables, C++ frameworks (GoogleTest, Catch2, doctest, CppUTest; `c_raw` does not read C++), and taking test names from recorded results (JUnit XML, TAP, CTest output).

## Upgrades and Linux

Linux is planned, not a goal of the prototype, but nothing may block it. If the concept proves useful, these upgrades should not touch the pipelines:

| Upgrade | What changes |
|---|---|
| Qwen → Claude, Gemini | another `LlmClient` |
| local files → SQLite, shared database | another adapter of the store interfaces, chosen by `[store] kind` and `path`, plus a one-time copy of the data |
| another risk model | another `RiskModel` |
| parser in Rust or Go | adapter `modules/code/external_process.py` starts the program and exchanges the plain data as JSON over stdin/stdout |

Rules that keep Linux open:

- `pathlib` only; no hard-coded backslashes or drive letters, no Windows-only libraries, no PowerShell in Python code.
- Paths in stored data and patterns in settings are relative to the project, with `/`, and match the case of the files exactly. Machine paths are only in `workspace.toml`, also with `/`.
- Programs (git, llama-server) are found with `shutil.which` or a configured path, without assuming `.exe`, and started with argument lists.
- Text files are UTF-8 with LF line ends (`.gitattributes`); times are stored in UTC.
- Every dependency exists for both systems. Setup and the model server are Python (`scripts/setup.py`, `tsel llm`); `.cmd` files are only short Windows wrappers.

## Folder structure

```
bachelor_thesis_implementation/
├── README.md
├── docs/                         data_flow.md: formats between the modules; evaluation/: measured results (summary, preprocessing, campaign_score, pipeline_timing, fractions, misses, analysis)
├── pyproject.toml
├── tsel.cmd                      Windows: runs the tool without activating .venv
├── scripts/                      setup.py (installs everything inside the repository), setup.cmd
├── tools/                        campaign_study.py, feature_importance.py, learning_curve.py
├── workspace_template/           copied to start a new workspace
│   ├── workspace.toml            all settings with default values
│   ├── data/                     default location of the store
│   │   ├── state.json            empty pointer
│   │   ├── catalog/              tests.yaml (empty, with a commented template), tags.yaml (default tags)
│   │   ├── test_runs.jsonl       empty
│   │   └── rounds/  models/  cache/   empty
│   └── reports/                  empty
├── examples/                     cjson/, rtdrive/ (separate git repos; cjson_v1/, rtdrive_v1/ old copies), history/, tools/ (generators, simulated failures), results.example.json
│
├── src/tsel/
│   ├── cli.py                    commands, call the pipelines
│   ├── llm_server.py             start, stop, status of the local model server
│   ├── types.py                  plain data classes shared by every module
│   ├── registry.py               settings name -> implementation
│   │
│   ├── ports/                    interfaces only, grouped by topic
│   │   ├── vcs.py  code.py  llm.py  store.py  history.py  catalog.py
│   │   └── features.py  risk.py  campaign.py  evaluation.py  snapshot.py
│   │
│   ├── modules/                  implementations
│   │   ├── vcs/        git_cli.py
│   │   ├── code/       c_raw/  cached_parser.py  graph.py  impact.py  patch.py  by_hash.py
│   │   ├── llm/        local_llama.py  llm_tagger.py  cached_tagger.py
│   │   ├── store/      local_files.py
│   │   ├── history/    history_json.py  simulated_json.py
│   │   ├── catalog/    sync.py
│   │   ├── features/   history.py  static_graph.py  relevance.py  change_scope.py  join.py  run_statistic.py  input_transform.py
│   │   │               (off by default: change_labels.py  change_shape.py  test_side.py)
│   │   ├── risk/       min_runs.py  union.py  xgboost_model.py  logreg_model.py  fixed_score.py  from_rounds.py
│   │   ├── campaign/   entities_and_flag.py  threshold_budget.py
│   │   ├── evaluation/ metrics.py  baselines.py  tables.py
│   │   └── snapshot/   json_folder.py
│   │
│   ├── pipelines/                call modules in order, use only ports and types
│   │   ├── select.py             pipeline A
│   │   ├── update_after_merge.py pipeline D
│   │   ├── replay.py             pipeline B
│   │   ├── add_tests.py          C, test catalog update
│   │   ├── train.py              refit the model from stored runs
│   │   └── evaluate.py           budgets, baselines, ablation
│
└── tests/
    ├── contract/                 one file per interface, run against every implementation
    ├── pipelines/                the pipelines with fake modules
    ├── c_raw/  campaign/  evaluation/  features/  llm/  risk/  simulate/   per module group
    └── fixtures/                 mini C project (#ifdef, registers, ISR, tests), small history JSON
```

## Workspace

One folder per project (component), passed with `--ws`. It holds the settings and, by default, all stored data.

To start:

1. Copy `workspace_template/` to the workspace folder.
2. Edit `workspace.toml` (paths, thresholds, module names), then `data/catalog/tags.yaml`.
3. Run `tsel add-tests`.

`tsel init --ws <dir> --repo <path>` does the copy and fills in the repository path. A workspace in use:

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
├── reports/            evaluation output
└── intermediates/      one folder per run, see "Run snapshots" (safe to delete)
```

`workspace.toml` of the template:

```toml
[project]
repo = "CHANGE_ME"                       # path to the git repository, e.g. "C:/work/motor_control"
sources = ["CHANGE_ME/**/*.c", "CHANGE_ME/**/*.h"]   # source files, relative to repo
tests = ["CHANGE_ME/**/*.c"]             # test files, relative to repo
main_branch = "main"                     # commits reachable from it count as merged
test_run_macros = ["RUN_TEST", "T_RUN"]  # macros that run a test case
test_frameworks = ["auto"]               # how test cases are found; add "plain" for plain functions
isr_patterns = ["*_IRQHandler"]          # names of interrupt handlers (* and ?)
register_block_forms = ["cast"]          # macros giving registers: cast ((T *)ADDR) | address (&object)

[modules]                                # implementation per interface
vcs = "git_cli"                          # reads commits, diffs and files
analyzer = "c_raw"                       # static analysis of the code and tests
tagger = "llm_tagger"                    # llm_tagger; the model it asks: llm (default local_llama), see [llm]
features = ["history", "static_graph", "relevance", "change_scope"]   # input groups; remove one to switch it off
input_transform = "commit_log_zscore"    # Google pre-processing of the graph inputs; "none" = off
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
min_failures = 10                        # failures needed before the own model replaces the default model
default_model = "builtin"                # scores all tests until there is an own model and min_failures failures: builtin | a .bin file | "" = off
simulated = ""                           # file of simulated failing changes to train with; empty = none
simulated_share = 0.25                   # their share of real + simulated commits
simulated_weight = 0.5                   # weight of a simulated row; a real one weighs 1

[campaign]
theta_lo = 0.001                         # tests below this risk score are not chosen
theta_hi = 0.8                           # tests at or above this risk score are always chosen
duration_stat = "median"                 # duration of a test from its recorded runs: median | mean
default_duration_s = 0                   # for tests without a duration; 0 = median of the known tests
target_share = 0.05                      # average mode (select without --budget): average share of the suite time over the changes
window = 100                             # average mode: earlier changes that tune the threshold
cap_share = 0                            # average mode: one change takes at most this many times the target; 0 = no cap
gate_risk = 0.8                          # second line of defence: tests with risk >= this run even if the change is flagged "no functional change"; above 1 = never
overhead_s = 0.5                         # added to a test's duration in the efficiency score only (start, setup, results); 0 = none

[llm]                                    # optional: the local model server (tsel llm start)
url = "http://127.0.0.1:8080"            # any OpenAI-compatible server; Ollama: "http://127.0.0.1:11434"
model = ""                               # model name, needed by Ollama only
timeout_s = 600                          # longest wait for one answer

[snapshots]                              # optional: what each step of the latest runs produced, to read
keep = 100                               # runs kept, older ones are deleted; 0 = off
path = "intermediates"                   # folder, relative to this file or absolute
```

Paths below (`catalog/`, `test_runs.jsonl`, ...) are relative to the store location. The budget `B` is not a setting: it is given with every call (`--budget`).

**Tags** (`catalog/tags.yaml`). The template has a default tag set for embedded C (`gpio`, `uart`, `timer`, ...). The language model only assigns tags from this list. Edit it freely (`tsel tags` for a draft is not built):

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
    suggested_tags: []                           # new tags the model proposes (name, description), until approved
```

The file can be edited by hand. A test that is not found gets `active: false` and becomes active again if it reappears; entries and tags set by a person are never deleted. Content hashes and used entities are in the cache.

**History** (`test_runs.jsonl`), one line per executed test:

```json
{"test": "test/pwm/test_pwm.c::test_duty_cycle", "commit": "a1b2c3d", "date": "2025-03-14T10:22:00Z", "outcome": "passed", "duration_s": 12.4, "source": "imported", "selected_by_tool": false, "full_run": true, "provisional": false}
```

`full_run` says that all tests of the commit ran. This is the only copy. The `history` `FeatureProvider` computes its inputs from it on demand, only from runs older than the change. **The history inputs and `min_runs` use the same runs:** those in the tool's history, older than the change, of commits on main and not chosen by the tool. **History comes only from runs the tool did not choose**: runs with `selected_by_tool: true` are stored but left out, to avoid a feedback loop. They may still be training labels (real outcomes of tests that ran), and their durations may be used for the efficiency score.

| Input | Definition (starting default) | Setting (`[[history.variant]]`) |
|---|---|---|
| failure rate | (failures + 1) / (runs + 2) over the last 20 and the last 100 runs of the test, or as many as there are | `windows` |
| activity | number of runs of the test in the past 7 and 28 days | `days` |
| time since the last failure | in commits; missing if it never failed | - |

Duration is not a model input; its median (`duration_stat`) is used only for the efficiency score. A test that did not run gets no line.

A missing value stays missing. Only inputs that mean the same in every project go to the base model: no test names, no file ids.

**Pre-processing** (`[modules] input_transform`, **on by default**: `commit_log_zscore`; `none` switches it off). `commit_log_zscore` follows the Google study (Mehnaz et al., 2026), on the `static_graph` numbers only: for each change and column, over the tests the static analysis reaches, `x - min(x)`, then `log10(1 + x)`, then the z-score (a constant column becomes 0). Tests that are not reached keep their missing values.

- Only the model sees the transformed numbers, in training and in prediction. Rounds keep the computed ones, and the fixed score is computed from those, so the switch can be changed without recomputing anything.
- A model records the transform it was trained with and is used with it. After changing the setting, run `tsel train`.
- `tsel evaluate` compares both in its table `preprocessing`; its other tables follow the setting of the workspace. On the examples the two showed no measurable difference ([docs/evaluation/preprocessing.md](docs/evaluation/preprocessing.md)).

**`static_graph` inputs.** The call-graph features of the Google study (Mehnaz et al., 2026). In our graph an edge goes from the user to the used entity, so a change is followed backwards (`referenced_by`) to the tests that use what it reaches (`test_map`). Each value is computed per changed entity and test, then summarised as minimum, median and maximum over the changed entities.

| Input | How from our graph | Data we lack |
|---|---|---|
| shortest path distance | breadth-first search from the changed entity to the test; 1 = the test uses it directly | none |
| tree size | number of entities that depend on the changed one, directly or indirectly | none |
| max outdegree | most outgoing edges of any entity on the shortest path to the test | none |
| path enumeration | number of different paths from the changed entity to the test; a cycle counts as one point | none |
| interface sensitivity | path enumeration, only for a changed entity that is part of an interface; otherwise 0 | nearly none: "not `static`" stands in for "public", since header declarations are not recorded |
| static vs. runtime paths | static: whether a path exists in the graph; runtime: whether it was observed | **runtime part later (optional)**: execution traces |
| affectedness score | how much the test's past call paths overlap with the paths of all tests that reach the changed entities | **later (optional)**: execution traces; a static stand-in would be a different input |
| dynamic call intensity | how often the changed entity is called while the test runs | **later (optional)**: execution traces |
| relative call weight | share of all calls of the test that go to the changed entity | **later (optional)**: execution traces |

The first five need no test run and are built. The runtime ones need instrumented runs, which is hard on target hardware; the tool has no traces. In the code (`static_graph`): the summaries are over the changed entities that reach the test; the column `static_path` says whether any does; all edge kinds count; a changed test case itself has distance 0; a removed entity is followed in the graph from before the change (`ChangeContext.old_index`).

**History variants to compare** (`tsel evaluate`). The numbers above are a starting default; a variant should be chosen on older commits and reported on the rest. Candidates:

- failure rate over the last 5, 10, 20, 50, 100, 200 runs, or over 7 and 28 days
- number of runs in the past 7 and 28 days
- time since the last failure in commits, maybe also in days
- later: raw run count, time since the last execution, similarity between the change and past failing changes

**Tests with little history: variants to compare.** A test has little history if it has fewer than `min_runs` runs that the history inputs use; 20 is the first value to try. Replay on the example projects compares, on the same commits:

| Variant | Such a test | Models |
|---|---|---|
| bypass (current rule) | skips the model; its risk score is the fixed score | XGBoost, logistic regression |
| empty history | goes through the model with the failure rates left missing | XGBoost only |
| filled history | goes through the model with the failure rates set to the median, or the mean, over the tests that do have enough history | XGBoost, logistic regression |

- The aim of the last two: such a test is judged mainly by the static-analysis and relevance inputs; a first run of passes on unrelated changes should not make it look safe.
- XGBoost accepts missing values and learns for each split which way they go, so it needs nothing filled in. This works only if rows with missing history are also in the training data. Logistic regression needs a filled value.
- A filled value comes with an input giving the number of runs of the test, so the model can tell a filled value from a real one.
- The value is computed from the history at the time of the change, never from later runs.
- `min_failures` stays as it is: a workspace with too few failures sends all tests past its own model.
- Open: what logistic regression gets for "time since the last failure" when there is none.
- In the code: the `history` provider and the `min_runs` gate take the variant as `little` = `bypass` (default) | `empty` | `median` | `mean` (not a setting yet; for `tsel evaluate`).

## History file (import)

Old results, read by `history_json` (`tsel import`, replay):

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

`sha` is the full commit id and `date` has a time zone. `full_run` (default false) marks a commit where all tests ran, for example nightly; only these show what every test would have done. `outcome` is `passed` or `failed`; `duration_s` may be left out. `parent` is not read.

## Pipelines

Two pipelines for daily use (A, D) and a replay (B) that repeats them over old history; C is a part of D. All are built from the same modules.

### A. Select tests for a pull request

(A change flagged "no functional change" runs no tests, except those with risk ≥ `gate_risk` (default 0.8, above 1 = off): the flag comes from our own heuristics and may be wrong, so a very high risk is a second line of defence. In the average mode such a round enters the window with only those risks.) (The example workspaces set `overhead_s = 0`, because their tests take milliseconds; for a real project keep 0.5 s only if its tests have realistic durations.)

**Average mode (default) and fixed budget.** Without `--budget`, a change has no time limit of its own. The tool runs every test of risk ≥ `theta_lo` whose efficiency score is at least a threshold λ, and tunes λ on the last `window` earlier rounds (their risks, with today's durations; a round with no functional change counts with risk 0) so that on average the changes use `target_share` of their full-suite time: one change may take 1 %, another 9 %. Until 10 earlier rounds exist the budget is `target_share` of the suite time of that change. `cap_share` > 0 limits one change to that many times the target (tests of risk ≥ `theta_hi` stay). With `--budget` the old behaviour is kept: a fixed number of seconds for this change (`stretch` in `[campaign]` lets risky tests run past it). Measured in [docs/evaluation/campaign_score.md](docs/evaluation/campaign_score.md); the evaluation's table `average` compares both.

**Campaign settings** (`[campaign]`):

| Setting | Default | Meaning |
|---|---|---|
| `target_share` | 0.05 | average mode: average share of the suite time per change over many changes; 1 to 5 % was studied |
| `window` | 100 | average mode: earlier changes that tune the threshold |
| `cap_share` | 0 | optional hard limit: one change takes at most this many times the target; 0 = off. A cap of 3 gave about the same catch for less time on rtdrive and fewer failures on cJSON |
| `gate_risk` | 0.8 | tests at or above this risk run even when the change is flagged "no functional change"; above 1 = off. On the examples 0.5, 0.8 and off gave the same counts |
| `theta_lo`, `theta_hi` | 0.001, 0.8 | below `theta_lo` never chosen; at or above `theta_hi` always chosen |
| `score`, `exponent` | linear, 1 | efficiency score, see "Scores" |
| `overhead_s` | 0.5 | added to a test's duration **in the efficiency score only**; the budget and the reported times stay real. On the examples (tests of microseconds) 0.5 s was far worse than 0; the example workspaces set 0 |

Read-only (the prototype also writes the round and the cache). The input groups can be switched off in `features` / `tagger`.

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

| # | Step | Module/interface | Writes |
|---|---|---|---|
| 1 | Diff and sources of the change | `VersionControl` | - |
| 2a | Only the changed files are analysed again; the rest comes from the cache of main → test cases, changed entities, graph features | `SourceParser`, `CodeIndexer`, `ChangeLocator`, `FeatureProvider` | - |
| 2b | One model call: tags of the change set and the "no functional change" flag; tests not in the catalog are tagged too, in memory → relevance score from the tag overlap with each test | `Tagger`, `FeatureProvider` | - |
| 2c | Input: tests and their runs; the change only sets the cut-off date (merged runs older than it, only those the tool did not choose) → failure rates, activity, time since the last failure | `RunStore`, `CatalogStore`, `FeatureProvider` | - |
| 3 | One row per active or new test; next to it the duration of each test: median of its recorded runs (`duration_stat`), or `default_duration_s` if it has none | `InputBuilder`, `DurationProvider` | - |
| 4a | Tests with history: risk score from the fitted model | `HistoryGate`, `StateStore`, `ModelStore`, `RiskModel` | - |
| 4b | Tests without history (all tests while the workspace has fewer than `min_failures` failures) go around the model: fixed score from static analysis and relevance. Both join into one risk list. Sending them through the model instead is compared later ("Tests with little history") | `HistoryGate`, `ColdStartScorer`, `RiskMerger` | - |
| 5 | Input: risk list and durations (not a model input), efficiency = risk / (duration + `overhead_s`) by default, or another score from `[campaign] score`. No changed entity and flagged as no functional change (flag only if the language model is on) → none; `r ≥ theta_hi` always; of `r ≥ theta_lo` the highest efficiency score within `B`, or the single most valuable test that fits if better. Run in decreasing efficiency score | `ChangeGate`, `CampaignBuilder` | - |

The campaign is the union of the two groups of step 5. If every risk is below `theta_lo`, no test runs. Smoke tests that must always run belong to the CI pipeline, not to this tool.

The model prediction takes milliseconds. Linking the graph and the language model (one call per change and per new test) take longer: [docs/evaluation/pipeline_timing.md](docs/evaluation/pipeline_timing.md) (2026-12-03, CPU model: one call 59 to 78 s, a cold run 68 to 161 s). The model now runs on the GPU by default (see "Setup"): 0.6 to 2 s per call in a later check, not saved in a report. `import xgboost` is slimmed (scikit-learn is hidden during the import, which was 3.2 of 4.6 s).

### B. Replay of old history (training and evaluation)

Slow (the language model), but done once.

```mermaid
flowchart TD
  L["Commits of main, oldest first"] --> W["Warm-up: first commits,<br/>update only (as D)"]
  W --> P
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
| 0 | Warm-up: the first commits are only updated, as in step 3 | pipeline D, `HistorySource` | all stores |
| 1 | Predict with steps 1-5 of A (model or fixed score, durations to the campaign); skipped if the commit has no test runs | pipeline A, `HistorySource` | - |
| 2 | Failures caught and missed, recall, precision, F1, time (see "Evaluation"); chosen tests with no recorded outcome are left out | `Evaluator` | - |
| 3 | Update; without runs only catalog, cache and state | pipeline D | all stores |

Predict first, update after, so every prediction is on unseen data (walk-forward). `replay` needs a workspace without recorded runs.

**Warm-up.** At the start there is hardly any history, so failure rates mean little and almost every test is without history. The first part of the replay therefore only builds history: the catalog, the test runs, the rounds (D keeps the inputs in them) and the model. Its commits are not predicted and **not counted in any evaluation metric**, for the tool and the baselines alike. Its length is the option `--warmup N` (a number of commits); a result states the warm-up used and the commits and failures left to evaluate.

### Evaluation

`tsel evaluate` adds to the replay:

- chronological split: train on the oldest 80 % of commits, test on the newest 20 %;
- budget sweep: the same mean time per change for every method, over 5 to 50 % of the full-suite time;
- baselines: random, failure rate, most recent failure, shortest first, static analysis alone; running all tests as the reference;
- ablation: input groups switched on and off (change `features` in the settings);
- history variants (see above);
- base model: each workspace replayed from scratch and from a base model trained without that component, recall compared, mainly early in the history;
- measures: failures caught and missed, change recall, test recall, precision, F1, mean and maximum time per change, APFDc, time the tool itself takes.

**Built** (`pipelines/evaluate.py`, tables in `<ws>/reports/evaluation/results.md` and `results.json`; results in [docs/evaluation/](docs/evaluation/summary.md)):

- The commits of main with recorded runs are split in time, `--test-share` held out (default 0.2). Nothing before the split is counted, so a warm-up is never in a metric. A model is trained once on the older commits and not updated. With `--blocks N` the held-out part is cut into N consecutive blocks, each with a model trained on all commits before it (rolling evaluation, for histories whose failures one split misses), and the results are pooled. The history inputs of a held-out commit use the real runs of all earlier commits.
- Budgets are percent of the median time of all tests of a training commit.
- `--simulated` adds simulated failing changes as training rows only, never as history or as evaluated changes, and only those made from a training commit.
- Methods: model (xgboost, logreg), fixed score only (static analysis and relevance), static analysis alone (every test the dependency graph reaches from the change, whatever the budget), random (mean of 10 seeds), failure rate, most recent failure, shortest first, run all. Compared at one budget: `min_failures`, `theta_lo`, the little-history variants, input groups left out, the share and weight of simulated changes, and the exploration share (only chosen and random runs get recorded; the random ones count as history). Two more tables cut every method's order of the tests at 1 to 100 % of their number and of their time and count true and false positives and negatives per test and change (a positive is a failing test), precision, recall, accuracy and the failing changes with a failure caught; no budget, risk cut-off or change gate applies there.
- Failures are also counted separately as new (the test did not fail at its last run) and repeated.
- The compared settings are measured on the held-out commits, so a default picked from these tables is tuned on the data it is reported on.
- Not built: base model, the history window variants, retraining after every commit, time of the tool itself. Evaluate reads nothing from the workspace's runs or models and changes only its cache and report.

**Results of 5 December 2026** (27 columns, new campaign builder; one run, one seed; [docs/evaluation/2026-12-05/](docs/evaluation/2026-12-05/summary.md)). Failures caught, rolling evaluation (rtdrive 700, cJSON 539 failures):

| Limit | rtdrive (old → new) | cJSON (old → new) |
|---|---|---|
| time budget 20 % per change | 636 → 636 | 423 → 419 |
| time budget 10 % | 627 → 627 | 398 → 377 (397 with overhead 0) |
| time budget 5 % | 604 → 611 | 356 → 357 |
| average mode, target 5 %, overhead 0 | 596 (fixed budget 617) | 432 (fixed budget 367) |

The new inputs and builder change little; average mode helps on cJSON, not on rtdrive. Details: [average_mode.md](docs/evaluation/2026-12-05/average_mode.md), [campaign_score.md](docs/evaluation/campaign_score.md).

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

Colours and arrows as in A. Reads are not drawn: 1b reads the catalog, cache and state, 2 the catalog, cache and test runs, 3 the test runs and rounds.

| # | Step | Module/interface | Writes |
|---|---|---|---|
| 1a | Analyse the changed files | `VersionControl`, `SourceParser`, `CodeIndexer`, `ChangeLocator` | `CacheStore` |
| 1b | Update the test catalog, see C | `SourceParser`, `CatalogUpdater` | `CatalogStore`, `CacheStore` |
| 2 | Build the inputs as in A from older runs, keep them in the round, then record the results, with `selected_by_tool` set; with `full_run` | `Tagger`, `FeatureProvider`, `InputBuilder` | `RoundStore`, `RunStore`, `CacheStore` |
| 3 | Build the training set and train on it, then set the state; without results only the state is set | `TrainingSetBuilder`, `RiskModel` | `ModelStore`, `StateStore` |

The model continues from the base model, if one is set, on all merged runs. Training may run less often than the merges, for example nightly (`tsel train`); a pull request only predicts.

### C. Update test catalog (step 1b of D)

`tsel add-tests` runs it on its own, the first time over all tests.

1. `SourceParser` lists the test cases with the functions, globals and registers each uses (cache). Steps 2 and 3 are `CatalogUpdater`.
2. Compare with the catalog. New and changed tests get tags from the fixed tag set (language model); tests with `tagged_by: person` are never overwritten. For a new test the model may suggest a new tag, which waits for a developer's approval (see "Relevance by tags").
3. Save the entries: tests not found get `active: false`, reappeared ones `active: true`.
4. Optional: if many tests fit no tag, draft a revised tag set for a person to check (`TagSetDrafter`).

## Run snapshots

During each pipeline run every step writes what it produced as a readable JSON file into a folder of that run, so a person can follow the data and find where it goes wrong. The formats are those of [docs/data_flow.md](docs/data_flow.md). Built (`RunSnapshots` / `json_folder`, `[snapshots]`), every pipeline calls it; on by default, `keep = 100` runs.

**How it fits the modules.** Modules write nothing. The pipeline hands each step's result to the writer (`run.step("diff", vcs.diff(base, head))`), which returns it unchanged.

A run folder:

```
ws_motor_control/intermediates/
└── 20261203T161118.050161Z-select/     start time (UTC) and command: sorts by age
    ├── run.json                        command, arguments, start, end, status, error, list of files
    ├── 01_commit.json                  one file per step, numbered in the order they ran
    ├── 02_diff.json
    └── ...
```

Files of `select`, in order (the numbers come from the order, so a switched-off input leaves no gap):

| Step name | Content |
|---|---|
| `commit`, `diff` | `CommitInfo`, `Diff` |
| `files` | `FileList`: the source and test files at the commit |
| `facts_old`, `facts_new` | `FileFacts` of the changed files only |
| `index`, `index_old` | `CodeIndex` after and before the change |
| `changed_entities`, `change_tags` | `list[Entity]`, `ChangeTags` |
| `tests` | `list[TestCase]`, the rows of all tables below |
| `features_history`, `features_static_graph`, `features_relevance` | one `FeatureTable` per input group |
| `fixed_score`, `inputs` | score per test; the joined `FeatureTable` the model gets |
| `model_inputs` | only with an `input_transform`: that table as the model gets it |
| `history_gate` | `{"with_history": [...], "without": [...]}` |
| `model_rows` | the rows the model gets (tests with history only) |
| `predicted`, `risks`, `durations` | model risks; merged risk list; seconds per test |
| `campaign_inputs`, `average_threshold` | mode, budget, settings, number of earlier changes; average mode only: the tuned threshold |
| `no_functional_change`, `campaign` | `true`/`false`; `Campaign` |

`update` writes `commit` to `index_old` and `changed_entities`, then `catalog_change`, the input steps up to `inputs` (only if the commit has no round yet), `round`, `results` (the `TestRun`s recorded), `state`, `training_set`, `model_meta` and `state` again. `train` writes `training_set`, `model_meta`, `state`; `add-tests` writes `commit`, `found_tests`, `catalog_change`; `import` writes `import` (counts).

**Not written:** the older test runs (they are in `test_runs.jsonl`, cut at the date in `commit`; for cJSON they would be 23 MB per run), whole source files (in git), facts of unchanged files (in the cache), and the model file (in `models/`; bytes show only their size).

**Rules of the writer.**

- Only the newest `keep` runs stay (default 100). A `replay` writes one run per `select` and `update` inside it, so only its last commits stay; older ones are deleted when a run starts. `keep = 0` writes and deletes nothing.
- Only folders that look like a run and hold `run.json` are deleted. To keep a run for good, copy or rename its folder.
- A failed run is kept, with `status: "failed"` and the error; the files up to that step are there. A run that was killed stays `running`.
- A folder that cannot be written stops the run with an error. An old run that cannot be deleted (a file is open) is left for later.
- The files hold code of the project (diffs, entity names), like the rest of the workspace.

**Following.** Open the newest folder and read the files in order; compare two folders to see what a changed setting did. The tool never reads these files back. A step can be tried again on saved data with `tsel.serialize.from_dict`.

**Replay.** The replay is one run with a `summary`, and every `select` and `update` inside it writes its own run, so after a replay only the newest `keep` of them stay (raise `keep` to see more commits).

**Disk space**, measured with the built modules on one `select` up to the durations (the later steps are small):

| Project | One run | 10 runs | Of it the two indexes |
|---|---|---|---|
| mini_c fixture | 0.06 MB | 0.6 MB | 0.04 MB |
| rtdrive | 1.1 MB | 11 MB | 0.9 MB |
| cJSON | 1.6 MB | 16 MB | 1.2 MB |

Writing the cJSON files took 0.13 s. `update` and `train` also write the training set (about 200 bytes per row, an estimate).

## Commands

```
tsel init     --ws <dir> --repo <path>                      copy workspace_template and set repo
tsel llm      start|stop|status [--cpu] [--port N]            the local model server (GPU if there is one)
tsel tags     --ws <dir>                                    optional: draft catalog/tags.yaml (not built)
tsel add-tests --ws <dir> [--commit <sha>]                  C, test catalog update
tsel import   --ws <dir> --history history.json
tsel select   --ws <dir> --base <sha> --head <sha> [--budget 900] [--recall] [--out file]   pipeline A (no --budget = average mode)
tsel update   --ws <dir> --commit <sha> [--results results.json] [--no-train]   pipeline D, called by replay per commit
tsel train    --ws <dir>                                    refit on all merged runs, new model
tsel replay   --ws <dir> --history history.json [--budget 900] [--warmup N] [--train-every N]   pipeline B (no --budget = average mode)
tsel base     --ws <dir> ... --out base.ubj                 shared base model (not built)
tsel evaluate --ws <dir> --history history.json [--simulated simulated.json] [--test-share 0.2] [--blocks 1] [--budget 20] [--budgets 5,10,20,50]
```

`select` prints the campaign and writes it as JSON, so a CI job can read it. The tool does not run tests: CI runs the campaign and gives the results back to `update`.

On Windows run them as `.\tsel.cmd ...`.


**Choices of the pipelines** (open to change):

- The tests of a change are those found in the code at its head; a catalog test that is not found there is not a candidate.
- A recorded run counts as chosen by the tool if the commit's round has a campaign that was not in recall mode, the test is in it, and the results are not a full run.
- `update` keeps the round that `select` made for the commit, so training uses the inputs at decision time. Results of an older commit than the last analysed one change neither the catalog nor the pointer.
- While there is no model, every test gets the fixed score.
- Simulated failing changes (`[risk] simulated`, off by default) are added to every training as rows of their own, weighted `simulated_weight`: only those made from a commit with recorded runs, so many that they are `simulated_share` of real and simulated. Their inputs are built as of the date of that commit and kept in the cache. Their runs are never recorded, so they are no history and do not count towards `min_failures`. Their commits must be in the repository.
- `replay` predicts in recall mode. Results file: `examples/results.example.json`.

## Setup (Windows; on Linux only the Python part so far)

Everything lives inside the repository; nothing is installed on the system, and no admin rights or execution-policy bypass are needed.

```powershell
scripts\setup.cmd         # Python packages into .venv\, llama.cpp + Qwen3.5 4B (Apache 2.0, 2.7 GB) into llm\
.\tsel.cmd llm start      # model server on http://127.0.0.1:8080 (also: llm status, llm stop)
```

`setup.cmd` is a batch file (the PowerShell execution policy does not apply) that runs `scripts/setup.py` with Python 3.12 or newer, getting uv and a Python first if there is none. Versions and SHA-256 sums of llama.cpp and the model are fixed in `setup.py`. Options (`--offline`, `--dry-run`, `--cpu`, `--gpu`, `--no-llm`): [MANUAL.md](MANUAL.md).

**GPU is the default:** with an NVIDIA GPU, setup also gets the CUDA build of llama.cpp (about 750 MB) and `llm start` runs the model on the GPU (about 3.5 GB of free GPU memory); without one, or with `llm start --cpu`, on the CPU. The server is on port 8080 (`[llm] url`); one server can be shared by several runs, and never start a second one. It reuses the cached start of the prompt (the tag list), so calls that share it are faster.

`.python\`, `.venv\`, `.tools\` and `llm\` are not in git. After moving the repository, delete `.venv\` and run setup again. Another model or API is another `LlmClient`.

## Scope

See "Prototype and production" for what is left for production.

In scope: a command-line tool on an ordinary computer, working offline; our own static analysis of raw C sources, before preprocessing, over the union of all build configurations (Kythe and Joern are not used, see the thesis); a test-to-code mapping read from the test code, so no test runs and no coverage is measured; an XGBoost risk model per workspace, continued from a shared base model, with logistic regression as a comparison; a local language model by default; replay on recorded history, which is also the evaluation.

Example projects ([examples/README.md](examples/README.md)):

| Project | State |
|---|---|
| cJSON | real history plus generated bug and fix commits; 850 commits on the first-parent line |
| rtdrive | generated, 801 pull requests, 386 of them with a failing test; the earlier 120-PR history is kept as `rtdrive_v1` |
| Zephyr | **plan only** ([docs/zephyr_plan.md](docs/zephyr_plan.md)): individual ZTEST cases on the host-runnable `native_sim` subset, mutations for training, real failing pull requests for evaluation. The `ztest` adapter exists; no history is collected, since a full real-time run of the history takes days (about 12 min per commit for `tests/kernel`) |

The tool is meant for NXP, where the final training runs without us, so the approach is proved on large public projects.

Out of scope: flaky tests (assumed found and excluded before the history reaches the tool), changes to build files (Makefile, CMake, Bazel), converting CI records to the history JSON (a small script per CI system), running the tests, a per-change budget that adapts itself (the average mode below covers the average over many changes).

Open: whether an approved new tag should also be offered to the tests tagged before it; the warm-up size; the exact fixed score and `min_failures`; how registers and test cases are written in the NXP sources; whether Qwen 4B tags well enough; the thesis tags a test once, the prototype re-tags it when its code changes (adjust the thesis or the tool).
