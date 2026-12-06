# Changelog

## 0.1.0 (first release, December 2026)

Prototype of the tool from the bachelor thesis *Choosing Tests under a Time Limit*.

### Included

- Commands: `init`, `add-tests`, `import`, `select`, `update`, `train`, `exploration`, `replay`, `evaluate`, `llm`.
- Static analysis of raw C over all `#if` branches, dependency graph, change-to-test reach, test framework adapters (Unity, ZTEST, CUnit, Check, CMocka, Criterion, plain functions).
- Tags from a local language model (Qwen3.5 4B); the whole tool also runs without it (`[llm] enabled = false`).
- 27 model inputs: history, static graph, tag relevance, change scope, fixed score; opt-in groups `executed`, `change_labels`, `change_shape`, `test_side`.
- Relevance formulas `cooccurrence` (default, learned from earlier runs), `cosine`, `coverage`.
- Risk: shipped default model for cold start, own XGBoost model (logistic regression for comparison), fixed score for tests without history.
- Campaign builder: fixed budget and average mode, four efficiency scores, budget stretch, "no functional change" gate.
- Optional exploration slice with inverse-probability training weights and a recall estimate.
- Replay of old history, evaluation against baselines, run snapshots of every step.
- `smoke.cmd`: about 30 quick checks of every interface and of the MANUAL / HANDBOOK workflows on a tiny C project (`examples/smoke`), one line per check, exit code 0 or 1.
- Shipped `theta_lo = 0.001` (template and example workspaces); 0.01 lost about 30 of 539 failures on cJSON.
- Documentation: README (technical), MANUAL (use), HANDBOOK (all use cases), docs/data_flow.md.

### Known limitations

See README, "Known limitations". C only; Windows first; small projects; no license file yet.
