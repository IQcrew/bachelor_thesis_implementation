# Failing commits the model missed (rolling blocks, 4 December 2026)

A commit counts as missed when the campaign holds none of its failing tests. Budget as a percent of the
median full-suite time. Setup: [summary.md](summary.md).

## rtdrive

| budget | method | commits | failing commits | missed | real among missed | causes (per missed commit) |
|---|---|---|---|---|---|---|
| 5 % | model | 400 | 196 | 6 | 0 | failing tests longer than the whole budget 5, ranked below the budget cut 1 |
| 5 % | model + simulated | 400 | 196 | 5 | 0 | failing tests longer than the whole budget 5 |
| 20 % | model | 400 | 196 | 5 | 0 | failing tests longer than the whole budget 5 |
| 20 % | model + simulated | 400 | 196 | 5 | 0 | failing tests longer than the whole budget 5 |

Missed at 20 % by the model with simulated failures (5; at most 20 shown):

| commit | real | failing tests | highest-risk failing test | risk | its time / budget | reached by the graph | cause |
|---|---|---|---|---|---|---|---|
| 0f9938e9d3 | no | 2 | `test_speed_reaches_target` | 0.025 | 1.8 | yes | failing tests longer than the whole budget |
| 040794b353 | no | 2 | `test_speed_reaches_target` | 0.427 | 1.8 | yes | failing tests longer than the whole budget |
| 516fd38882 | no | 2 | `test_speed_reaches_target` | 0.029 | 1.8 | yes | failing tests longer than the whole budget |
| faf3ce608e | no | 2 | `test_speed_reaches_target` | 0.556 | 1.8 | yes | failing tests longer than the whole budget |
| 896ff6a762 | no | 2 | `test_speed_reaches_target` | 0.482 | 1.8 | yes | failing tests longer than the whole budget |

## cjson

| budget | method | commits | failing commits | missed | real among missed | causes (per missed commit) |
|---|---|---|---|---|---|---|
| 5 % | model | 425 | 149 | 18 | 5 | failing tests longer than the whole budget 13, risk below theta_lo 2, ranked below the budget cut 2, judged no functional change 1 |
| 5 % | model + simulated | 425 | 149 | 18 | 5 | failing tests longer than the whole budget 13, risk below theta_lo 2, ranked below the budget cut 2, judged no functional change 1 |
| 20 % | model | 425 | 149 | 16 | 4 | failing tests longer than the whole budget 12, risk below theta_lo 2, ranked below the budget cut 1, judged no functional change 1 |
| 20 % | model + simulated | 425 | 149 | 15 | 4 | failing tests longer than the whole budget 12, risk below theta_lo 2, judged no functional change 1 |

Missed at 20 % by the model with simulated failures (15; at most 20 shown):

| commit | real | failing tests | highest-risk failing test | risk | its time / budget | reached by the graph | cause |
|---|---|---|---|---|---|---|---|
| 517a6bb683 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.584 | 1.1 | yes | failing tests longer than the whole budget |
| c851adb54a | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.501 | 1.1 | yes | failing tests longer than the whole budget |
| b11d7eb20a | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.220 | 1.1 | yes | failing tests longer than the whole budget |
| 92cc3989ad | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.729 | 1.1 | yes | failing tests longer than the whole budget |
| 5f79170ed7 | yes | 4 | `cjson_utils_should_pass_json_patch_test_tests` | 0.000 | 1.1 | no | judged no functional change |
| d75ded5e21 | yes | 4 | `cjson_utils_should_pass_json_patch_test_tests` | 0.000 | 1.1 | no | risk below theta_lo |
| 9cc1e7c1ee | yes | 2 | `cjson_utils_should_pass_json_patch_test_tests` | 0.000 | 1.1 | no | risk below theta_lo |
| beafeed690 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.628 | 1.1 | yes | failing tests longer than the whole budget |
| b4950984ef | yes | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.171 | 1.1 | yes | failing tests longer than the whole budget |
| c5985a9863 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.223 | 1.1 | yes | failing tests longer than the whole budget |
| 2db58cec96 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.292 | 1.1 | yes | failing tests longer than the whole budget |
| 72e851ee41 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.314 | 1.1 | yes | failing tests longer than the whole budget |
| ed96eb82d3 | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.565 | 1.1 | yes | failing tests longer than the whole budget |
| e4a988d96c | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.356 | 1.1 | yes | failing tests longer than the whole budget |
| 17dd990eec | no | 1 | `cjson_utils_should_pass_json_patch_test_tests` | 0.224 | 1.1 | yes | failing tests longer than the whole budget |
