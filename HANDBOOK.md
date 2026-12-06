# tsel handbook: training and using the tool properly

What to do and what to avoid, in the order of a project's life. Commands and options: [MANUAL.md](MANUAL.md). How the tool works: [README.md](README.md). This file does not repeat them.

PowerShell, run in the tool's folder. `$ws` = workspace folder, `$repo` = git repository, as in the manual.

## 1. What the tool learns from

| Data | Where it comes from | Used for |
|---|---|---|
| test results of commits of `main_branch` | `replay`, `import`, `update --results` | history inputs, training labels |
| the changes themselves (git) | the repository | inputs of every row |
| tags (optional) | language model, `tags.yaml` | `relevance` inputs, the shipped default model, cold start. Off with `[llm] enabled = false` |
| simulated failing changes | `[risk] simulated`, `evaluate --simulated` | extra training rows only |
| function coverage (optional) | `coverage.json` beside `workspace.toml`, measured outside the tool: `{commit: {test id: 0 or 1}}` | the `executed` input group, if added to `[modules] features` ([README](README.md#opt-in-input-groups)) |

Facts that decide everything below:

- Only commits on the **first-parent line of `main_branch`** count. Results of pull requests and side branches are stored as *provisional* and used for nothing.
- A failing result is useful only when it sits on a commit that is on that line. If your process merges only green commits, a failing run that never became a main commit is lost. Look for a way to keep such runs as commits on main (for example a merge queue that lands every tested commit).
- Training needs **rounds with inputs**. `import` records results but makes no rounds; only `replay`, or `select` followed by `update`, makes them.
- The own model is used only after `[risk] min_failures` (10) failures in the history. Until then the shipped default model scores (or the fixed score if it is off).
- A test is identified by `<test file>::<name>`. Ids in the history file that match no test of the repository are of no use. After `add-tests`, compare a few ids of the history file with `data\catalog\tests.yaml`.

## 2. Collect and prepare the history

Format: [MANUAL section 5](MANUAL.md#5-learning-from-old-results). Rules:

1. Export from your CI one entry per commit of main, with every test that ran, its `outcome` and, if known, `duration_s`.
2. `date` with time zone, in the order of the commits on main.
3. `full_run: true` only when all tests ran. Wrong marks make missed failures look like passes.
4. Only runs that happened. Do not add simulated or invented results.
5. Leave flaky results out beforehand. The tool assumes none.
6. Keep real and simulated failures apart in your own bookkeeping (a field of your own such as `"generated": true` is ignored by the tool). The tool does not tell them apart in its reports.

### Real against simulated failing commits

| | Real | Simulated |
|---|---|---|
| Use | history, training, evaluation | training only |
| Where | the history file | a separate file, `[risk] simulated = "<file>"` or `evaluate --simulated <file>` |
| Evaluate on it | yes | **never** |

- Simulated changes follow the fault operators of their generator, so they are easier than real failures. Results measured on simulated or generated failures are better than what real ones will give. Always report real failures separately.
- Real failures decide whether the tool works. Prefer 30 more real failing commits over 300 more simulated ones.
- A simulated change is used only when its source commit is a training commit with recorded runs. It never counts towards `min_failures`.
- Format and generators: [examples/README.md](examples/README.md#simulated-failing-changes-training-only).

### How much data

No minimum was proven. What is known:

- 10 failures only switch the own model on. They do not make it good.
- More failing **commits** help more than more passing ones. A commit where 20 tests fail on one fault is one example, not 20.
- Check on your own data whether more history still helps:

```powershell
.\.venv\Scripts\python.exe tools\learning_curve.py --ws $ws --history history.json --out lc.json
```

It trains on growing parts of the older commits and measures on the same newest commits. If the last steps change nothing, more data of the same kind will not help. The script is a study tool; read its docstring first.

## 3. Tags

Skip this section with `[llm] enabled = false` ([MANUAL section 2](MANUAL.md#without-the-model-faster)): no tags, no relevance columns, no server, faster. The model relies on history and static analysis; the fixed score on static analysis alone; the shipped default model is off, so the fixed score ranks everything until `min_failures` failures.

Choose the mode **before the first `add-tests`**. A workspace is either with or without the model; the tool refuses to mix them. To compare the two on the same history, use two workspaces and `evaluate` in both.

When tags matter:

- **Cold start** (no or little history): the default model and the fixed score use `relevance`.
- **With history** the tags carried little on the example projects; the history and the dependency graph carried the model. Do not spend days on tags for a project that has a long history.

How to tag well:

1. Write the tag set first ([MANUAL section 3](MANUAL.md#tags-before-the-first-add-tests)): names of features and areas, one-line descriptions, no test levels, build or kinds of change. Remove tags nobody can tell apart.
2. Run `add-tests`, then read the tags of 30 or more tests spread over different files. Fix with `tagged_by: person`.
3. Tag a few real changes (`select`) and read the step file `*_change_tags.json` in the newest folder of `intermediates\`. The usual errors found so far: the tag of a neighbouring feature, the real edit missed when a change also has formatting edits, a test tagged by what it calls instead of what it checks, platform or general tags on everything.
4. A missing tag costs more than a wrong one: the overlap only helps when the failing test shares a tag with the change.
5. The cosmetic-hunk filter (comment-only, whitespace-only and redundant-parenthesis edits in `.c` and `.h` files) runs before the model with no setting. A change that only does that gets "no functional change" without a model call.

### Small local model or a stronger one

| | Qwen3.5 4B (default) | Stronger API model (e.g. Sonnet) |
|---|---|---|
| Cost | free, code stays on the machine | per call, **code leaves the machine** |
| Speed | seconds on a GPU, about a minute on a CPU | network speed |
| Tag quality | the weak point (see section 3 audit in [docs/evaluation/2026-12-05/llm_tag_audit.md](docs/evaluation/2026-12-05/llm_tag_audit.md)) | not measured here |

Do not send company code to an external service without approval.

**The tool cannot call such an API as it is.** `local_llama` sends no key and talks only to an OpenAI-compatible chat endpoint. Two ways:

1. A local OpenAI-compatible proxy that adds the key; set `[llm] url` to it and `model` to the model name.
2. A new `LlmClient` module: a file in `src/tsel/modules/llm/`, a line in `registry.py`, `[modules] llm = "<name>"`. It must return plain text; `local_llama` also strips `<think>` blocks.

Rules for any change of model:

- Tag **tests and changes with the same model.** Test tags are stored in `tests.yaml`; change tags are made when a change is processed. A mix gives overlaps that mean nothing.
- Cached answers are keyed by the url and model name, so a new model gets fresh answers. Replacing the model file behind the same url does not: delete `data\cache\` then.
- Changing the tag set or the model does not re-tag tests. To re-tag, delete `data\catalog\tests.yaml` and run `add-tests` (hand tags are lost).
- Rounds keep the inputs of their time. After a new tagger, tag set or relevance formula the old rounds still hold the old `relevance`. Make a **new workspace** and run `replay` again, so that training sees consistent inputs.
- Compare taggers on the same history, in two workspaces, and judge by failures caught in `evaluate`, not by how the tags look.
- `[relevance] formula = "cooccurrence"` (the default) learns from the runs and the tags of earlier changes (kept in the rounds): no extra step, and no value from it until 30 failures under tagged changes exist (the `cosine` overlap stands in). It needs the language model and a history imported with its change tags (`replay` makes them). The shipped default model was trained with `cooccurrence`; keep that formula with it.

## 4. Train a model

Fast path for a project with history: one workspace, one replay.

```powershell
.\tsel.cmd llm start
```
```powershell
.\tsel.cmd init --ws $ws --repo $repo
```

Edit `workspace.toml` ([MANUAL section 3](MANUAL.md#3-set-up-a-workspace)); set `overhead_s` (section 6); optionally `[risk] simulated`. Then:

```powershell
.\tsel.cmd add-tests --ws $ws
```
```powershell
.\tsel.cmd replay --ws $ws --history history.json --warmup 20 --train-every 10
```

- `--warmup N`: the first N commits only build history and the catalog. Use enough to give the history inputs something to read (the same few weeks of runs the 28-day columns need).
- `--train-every N` saves time; the final model still trains on the last commit with results.
- It takes hours for hundreds of commits (static analysis and one or more model calls per change). Run it where it can stay on. The cache makes a second run faster.
- The result: `data\models\` holds the models, `data\rounds\` the predictions. Check that training happened: the last progress line shows `model 00NN`, not `model -`. `no model: no round has results yet` means no commit had results.
- Count the failures the tool has seen. The own model needs `min_failures`; fewer means the default model still scores:

```powershell
(Select-String -Path "$ws\data\test_runs.jsonl" -Pattern '"outcome": ?"failed"' -AllMatches).Count
```

If the count is 0, check the file's spelling of the key first; the pattern assumes `"outcome": "failed"`.

Never use a workspace that has runs for `replay`. Do not start a second model server.

## 5. Evaluate before you trust it

```powershell
.\tsel.cmd evaluate --ws $ws --history history.json --blocks 5 --test-share 0.5 --out "$ws\reports\evaluation"
```

Use a workspace made for the evaluation (it needs no runs of its own; `evaluate` changes none). Read `results.md` in the report folder.

How to read it:

- **Judge by time, not test count.** The limit that matters is test time. A table by "first 10 % of tests" flatters a model that puts short tests first.
- **Compare with the baselines in the same tables** (random, failure rate, most recent failure, shortest first, fixed score only). A model that does not beat them on your data adds nothing. Several tie each other on suites where a few slow tests dominate the time.
- **Count failing commits as well as failing tests.** A commit is caught when one of its failing tests is selected. Many failing tests of one commit inflate the test count.
- **Real failures separately.** `evaluate` mixes everything in the history file. Evaluate on a history file that holds only real failures (simulated ones go in `--simulated`), or count the real ones by hand from the per-commit output.
- **Small numbers are noise.** A difference of a few failures between two settings is within the noise of one training run and one split. State the number of failing commits next to every result. With fewer than about 30 failing commits, say that the result is uncertain.
- **Do not tune on what you report.** Settings compared in `evaluate` are measured on the held-out commits. Choose settings on older commits and report on the rest, or on a project the choice never saw.
- Use `--blocks 5` or more (rolling) rather than one split when the history is long: every held-out block gets its own model.
- Keep the history columns as they are. `runs_last_7_days` and `runs_last_28_days` are on by design; do not mix runs with and without them.
- `evaluate` needs the model server for tags not in the cache (not with `[llm] enabled = false`). With a stronger tagger this means many paid calls.

## 6. Set the campaign

A campaign is the list of tests to run. Two modes ([README, Campaign builder](README.md#campaign-builder)):

| Mode | Command | Use |
|---|---|---|
| average (default) | `select` without `--budget` | production: on average a change uses `target_share` of the suite time, risky changes get more |
| fixed | `select --budget <s>` | new workspace, a hard limit, comparisons |

Average mode needs 10 earlier rounds in the workspace. A `replay` fills them. Without them it falls back to `target_share` of that change's suite time, which can select nothing on a small suite.

Settings in `[campaign]`:

| Setting | How to choose |
|---|---|
| `target_share` | the average share of suite time you can afford. 0.01 to 0.05 is the range under study; 0.05 is the upper end |
| `overhead_s` | the real fixed cost of starting one test, in seconds (flash, reset, setup, fetching the result). It is added to a test's duration in the ranking only. The template says 0.5; the example projects set 0 because their tests take milliseconds. **Measure it on your own tests**, otherwise a wrong value ranks tests wrongly: too large hides the duration, 0 for slow startup favours many tiny tests |
| `theta_hi` | tests at or above this risk always run, even over the limit. Lower it if missing a single likely failure is costly |
| `gate_risk` | even when the change looks non-functional, tests above this risk run. Keep it as a safety net against a wrong "no functional change" flag |
| `cap_share` | stops one big change from taking a large multiple of the target. 0 = off |
| `theta_lo` | tests below it never run (default 0.001). A lower value lets more low-risk tests into the fill; 0.01 caught about 30 of 539 failures fewer on cJSON than 0.001 |

- Risk against time: the default score is `risk / (duration + overhead_s)`. Other scores (`score`, `exponent` in `[campaign]`, see README) exist; on the examples, none beat the linear one by more than noise. Change this only with a measurement on your own data.
- Smoke tests that must always run belong to the CI, not to this tool.
- **Exploration slice** (`explore_share`, off by default): if only chosen tests run, the model never sees the tests it rates low. A small extra share of time (1 to 5 %) runs random unchosen tests; they train with weight `1 / pick probability`, so they stand for the tests that were not drawn. Use it when the tool's picks are the only runs you have. `tsel exploration` estimates recall from them.
- Judge a setting in average mode by failing commits caught against achieved time share, not per change.

## 7. Use it day to day and retrain

For every change: `select` → run the listed tests in order → record results.

```powershell
.\tsel.cmd select --ws $ws --base (git -C $repo merge-base main my-branch) --head (git -C $repo rev-parse my-branch) --out "$ws\campaign.json"
```

After the merge:

```powershell
.\tsel.cmd update --ws $ws --commit <merged-sha> --results results.json
```

- `update` retrains after every commit. For many commits a day use `--no-train` and run `.\tsel.cmd train --ws $ws` nightly.
- Run **all tests regularly on main** (nightly) and record them with `"full_run": true`. Tests the tool never picks otherwise get no new results, and its misses stay invisible. This is the main source of unbiased labels.
- Give the results of exactly the commits the tool selected for, with the same sha as `--head` of the `select`: only then are they counted as "chosen by the tool" and kept out of the history.
- Never run `update` twice with the same results.
- Retrain from scratch when you change `input_transform`, `features`, `[risk]` or the history variant: `train`. When you change tags, tag set or relevance formula, see section 3 (new workspace and `replay`).
- Re-evaluate after large changes of the project (new test framework, new components), and about every few months of new results. Compare the new model with the shipped default and the fixed score on the newest commits before relying on it.
- The shipped default model is retrained with `tools/default_model_study.py` ([README, Cold start and the default model](README.md#cold-start-and-the-default-model)). Train it on projects of your own kind and keep the old file.

## 8. Common mistakes

| Mistake | Effect | Instead |
|---|---|---|
| results of pull requests or side branches recorded | stored as provisional, ignored | record the results of commits on main |
| `import` to get a model | no training data | `replay` |
| simulated failures in the history file or in the evaluation | results look better than they are | `[risk] simulated` for training only |
| only real failures counted by the number of failing tests | a few big commits dominate | count failing commits, report real ones separately |
| results by "first N % of tests" | rewards short tests first | time limit |
| tuning on the held-out commits and reporting there | optimistic | choose on older data, report on the rest |
| tests and changes tagged by different models | meaningless overlap | one tagger for both, new workspace after a change |
| a new tag set without `add-tests` after deleting `tests.yaml` | old tags stay | re-tag, hand tags are lost |
| `overhead_s` left at 0.5 for millisecond tests, or 0 for slow startup | wrong ranking | measure it |
| average mode on a new workspace | empty campaign | `--budget`, or `replay` first |
| only the tool's chosen tests ever run | no new failures seen | nightly full runs |
| `update` twice for one commit | results counted twice | once |
| `full_run: true` when not all tests ran | passes assumed for missing tests | only for real full runs |
| flaky tests in the history | noise looks like signal | remove them beforehand |
| `replay` on a workspace that has runs | refused | new workspace |
| a second model server | port clash, slower | `llm start` is safe to repeat |
| `[llm] enabled` changed in a workspace in use | `select`, `update`, `train` refuse | new workspace; replay the history again |
| editing `data\` by hand (except the catalog) | broken store | edit the catalog and settings only |
| trusting a model with fewer than `min_failures` failures | the default model or fixed score is used, not yours | check the failure count |
| external model sees code without approval | data leaves the company | local model or approved service |
