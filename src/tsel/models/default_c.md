# default_c: the default model for C projects

Used until a workspace has its own model and `min_failures` failures (`[risk] default_model = "builtin"`).

- Trained 2026-12-05 on the older commits of cJSON and rtdrive; history columns blanked on half of the rows.
- Retrain: `tools/default_model_study.py --project NAME WS HISTORY ... --out DIR --save-default FILE`
- Results: `docs/evaluation/default_model/results.json` (mixed on a project it was not trained on).
- Files: `default_c.bin` (the model), `default_c.json` (its ModelMeta).
