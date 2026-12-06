# smoke: the project of the quick functional check

`project/` is a tiny C project: `calc` (clamp, average, scale), `sensor` (built on calc, one interrupt handler) and `log` (reached by no test), with five tests in two files. It compiles with `gcc` (`gcc -o t src/calc.c test/test_calc.c`) but tsel does not run it. `scripts/smoke.py` copies it into a temporary git repository and makes 8 commits by editing the text:

| commit | change | failing tests in the results the script makes up |
|---|---|---|
| 0 | start | none |
| 1 | `clamp`: upper limit | `test_clamp_limits`, `test_scale_range` |
| 2 | a comment only | none |
| 3 | `average` rounds | `test_average_basic`, `test_sensor_reads_scaled` |
| 4 | a new test | none |
| 5 | `sensor_init` and `log_write` (two files) | `test_sensor_reads_scaled` |
| 6 | empty commit | none |
| 7 | a test removed | none |

Run it with `.\smoke.cmd` (`--list`, `--only <pattern>`, `--fast`, `--keep`). One line per check, exit code 0 or 1. It tests that the tool works, not how well.

## What is checked

| Area | Checks |
|---|---|
| Interfaces, called directly | `vcs/git_cli`, `files/globs`, `code/parser c_raw`, `code/graph + by_hash`, `store/local_files`, `history/history_json`, `llm/tagger` (scripted answers, bad answers), `features` (columns of a change), `risk/xgboost`, `risk/logreg`, fixed score + history gate + merger, `campaign/threshold_budget`, `snapshots`, and the `tests/contract` suite |
| Commands, as in MANUAL and HANDBOOK | `init`, `add-tests` (new, removed, repeated), `select` (cold start, average mode, `--recall`, comment-only, empty and multi-file changes, unknown commit, bad budget), `update` + `train` + select with the own model, only passes in the history, bad results files, `import`, `replay`, `evaluate` (short), exploration slice and its estimate, `llm`-on path with a scripted model (built-in default model), mode switch refused, no server running, bad settings (unknown module, broken toml, bad value, wrong test pattern), not a git repository, `python -m tsel`, wrong arguments (exit 2) |

Not covered: a live model server (a scripted model answers instead), Zephyr or the large example projects, speed and quality of the predictions (see `docs/evaluation/`), the setup script.
