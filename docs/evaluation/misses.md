# Failing commits the final model missed (rolling evaluation, 3 December 2026)

"Final model" as in [fractions.md](fractions.md): XGBoost, 25 % simulated failures, `min_failures` 10, ranked by risk. A commit is missed at X % if none of its failing tests is among the first X % of tests.

| | failing commits | caught at 5 % | caught at 10 % | caught at 20 % |
|---|---|---|---|---|
| rtdrive | 35 | 31 | 33 | 35 |
| cJSON | 8 | 4 | 5 | 5 |

## Causes of the 8 commits missed at 5 %

| cause | commits | which |
|---|---|---|
| 5 % of a small suite is only 2 or 3 tests (still-failing test, ranked 3rd or 4th) | 2 | rtdrive c5932970, rtdrive ea5457e7 |
| New failure on a directly or nearly reached test that the model ranked low | 2 | rtdrive 84891b2f, cJSON a82449fa |
| Still-failing test, and no model yet: the fixed score ignores history | 2 | cJSON 98ecc024, cJSON 1f970e7d |
| Still-failing test that the model ranked low | 1 | rtdrive c6d9c83d |
| No model yet: too many tests tie on the fixed score | 1 | cJSON 6434d864 |

**Tags:** the test catalogs of the examples are empty and the evaluations ran without the tagger, so the tag overlap input was missing everywhere. Tag overlap is shown for three commits only (rtdrive 84891b2f and c6d9c83d, cJSON a82449fa), computed afterwards with the local model for the failing test and the top 5 selected tests. It did not influence any rank or score. Elsewhere "-" means not computed.

What the overlap shows for those three: in **rtdrive 84891b2f** the failing test has 0.29, equal highest with one other selected test (others 0.12 or less), so tags would have pointed at it. In **rtdrive c6d9c83d** the model gave the change 43 tags, so the failing test and the first four selected tests all score 1.00 and the input says nothing. In **cJSON a82449fa** the failing test has 0.17, the same as two selected tests.

All numbers here were measured with the input pre-processing (`input_transform`) off.

## Changes of the ordering, tried on the same commits

Failing commits with at least one failure caught (failures caught). **These were chosen after seeing the misses and are measured on the same commits, so read them as hints, not results.** "Still failing" means the test failed at its last run, which needs that run to have been recorded.

rtdrive, share of the tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 10 of 35 (10/62) | 24 of 35 (31/62) | 31 of 35 (52/62) | 33 of 35 (60/62) | 35 of 35 (62/62) |
| most recent failure | 23 of 35 (23/62) | 23 of 35 (35/62) | 23 of 35 (39/62) | 23 of 35 (39/62) | 24 of 35 (40/62) |
| still-failing tests first, then model | 29 of 35 (29/62) | 32 of 35 (48/62) | 34 of 35 (58/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / nearest reached | 10 of 35 (10/62) | 24 of 35 (30/62) | 31 of 35 (51/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / most recent failure | 10 of 35 (10/62) | 28 of 35 (33/62) | 32 of 35 (51/62) | 34 of 35 (60/62) | 34 of 35 (61/62) |
| alternate model / recent / nearest reached | 10 of 35 (10/62) | 28 of 35 (33/62) | 32 of 35 (51/62) | 34 of 35 (60/62) | 35 of 35 (62/62) |
| still failing first, then alternate model / nearest | 29 of 35 (29/62) | 32 of 35 (48/62) | 34 of 35 (58/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |

rtdrive, share of the tests, never fewer than 5 tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 33 of 35 (57/62) | 33 of 35 (57/62) | 33 of 35 (58/62) | 33 of 35 (60/62) | 35 of 35 (62/62) |
| most recent failure | 23 of 35 (39/62) | 23 of 35 (39/62) | 23 of 35 (39/62) | 23 of 35 (39/62) | 24 of 35 (40/62) |
| still-failing tests first, then model | 34 of 35 (59/62) | 34 of 35 (59/62) | 34 of 35 (60/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / nearest reached | 33 of 35 (56/62) | 33 of 35 (56/62) | 33 of 35 (57/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / most recent failure | 33 of 35 (54/62) | 33 of 35 (54/62) | 33 of 35 (55/62) | 34 of 35 (60/62) | 34 of 35 (61/62) |
| alternate model / recent / nearest reached | 33 of 35 (54/62) | 33 of 35 (54/62) | 33 of 35 (55/62) | 34 of 35 (60/62) | 35 of 35 (62/62) |
| still failing first, then alternate model / nearest | 34 of 35 (59/62) | 34 of 35 (59/62) | 34 of 35 (60/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |

rtdrive, share of the tests, never fewer than 10 tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 33 of 35 (60/62) | 33 of 35 (60/62) | 33 of 35 (60/62) | 33 of 35 (60/62) | 35 of 35 (62/62) |
| most recent failure | 23 of 35 (39/62) | 23 of 35 (39/62) | 23 of 35 (39/62) | 23 of 35 (39/62) | 24 of 35 (40/62) |
| still-failing tests first, then model | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / nearest reached | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| alternate model / most recent failure | 34 of 35 (60/62) | 34 of 35 (60/62) | 34 of 35 (60/62) | 34 of 35 (61/62) | 34 of 35 (61/62) |
| alternate model / recent / nearest reached | 34 of 35 (60/62) | 34 of 35 (60/62) | 34 of 35 (60/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |
| still failing first, then alternate model / nearest | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 34 of 35 (61/62) | 35 of 35 (62/62) |

cJSON, share of the tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 0 of 8 (0/20) | 3 of 8 (6/20) | 4 of 8 (7/20) | 5 of 8 (9/20) | 5 of 8 (11/20) |
| most recent failure | 4 of 8 (4/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) |
| still-failing tests first, then model | 5 of 8 (5/20) | 5 of 8 (14/20) | 6 of 8 (15/20) | 7 of 8 (17/20) | 7 of 8 (19/20) |
| alternate model / nearest reached | 0 of 8 (0/20) | 3 of 8 (6/20) | 3 of 8 (6/20) | 5 of 8 (9/20) | 6 of 8 (12/20) |
| alternate model / most recent failure | 0 of 8 (0/20) | 6 of 8 (10/20) | 6 of 8 (13/20) | 6 of 8 (15/20) | 7 of 8 (17/20) |
| alternate model / recent / nearest reached | 0 of 8 (0/20) | 6 of 8 (10/20) | 6 of 8 (13/20) | 6 of 8 (15/20) | 8 of 8 (18/20) |
| still failing first, then alternate model / nearest | 5 of 8 (5/20) | 5 of 8 (14/20) | 5 of 8 (14/20) | 7 of 8 (17/20) | 8 of 8 (20/20) |

cJSON, share of the tests, never fewer than 5 tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 3 of 8 (6/20) | 3 of 8 (6/20) | 4 of 8 (7/20) | 5 of 8 (9/20) | 5 of 8 (11/20) |
| most recent failure | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) |
| still-failing tests first, then model | 5 of 8 (14/20) | 5 of 8 (14/20) | 6 of 8 (15/20) | 7 of 8 (17/20) | 7 of 8 (19/20) |
| alternate model / nearest reached | 3 of 8 (6/20) | 3 of 8 (6/20) | 3 of 8 (6/20) | 5 of 8 (9/20) | 6 of 8 (12/20) |
| alternate model / most recent failure | 6 of 8 (11/20) | 6 of 8 (11/20) | 6 of 8 (13/20) | 6 of 8 (15/20) | 7 of 8 (17/20) |
| alternate model / recent / nearest reached | 6 of 8 (10/20) | 6 of 8 (10/20) | 6 of 8 (13/20) | 6 of 8 (15/20) | 8 of 8 (18/20) |
| still failing first, then alternate model / nearest | 5 of 8 (14/20) | 5 of 8 (14/20) | 5 of 8 (14/20) | 7 of 8 (17/20) | 8 of 8 (20/20) |

cJSON, share of the tests, never fewer than 10 tests:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 4 of 8 (7/20) | 4 of 8 (7/20) | 4 of 8 (7/20) | 5 of 8 (9/20) | 5 of 8 (11/20) |
| most recent failure | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) |
| still-failing tests first, then model | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 7 of 8 (17/20) | 7 of 8 (19/20) |
| alternate model / nearest reached | 4 of 8 (7/20) | 4 of 8 (7/20) | 4 of 8 (7/20) | 5 of 8 (9/20) | 6 of 8 (12/20) |
| alternate model / most recent failure | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 7 of 8 (17/20) |
| alternate model / recent / nearest reached | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 8 of 8 (18/20) |
| still failing first, then alternate model / nearest | 6 of 8 (15/20) | 6 of 8 (15/20) | 6 of 8 (15/20) | 7 of 8 (17/20) | 8 of 8 (20/20) |

Only commits with a **new** failure (rtdrive 15, cJSON 3), at least one new failure caught:

| order | 1 % | 3 % | 5 % | 10 % | 20 % |
|---|---|---|---|---|---|
| final model | 7 + 0 | 12 + 0 | 14 + 1 | 14 + 2 | 15 + 2 |
| most recent failure | 0 + 0 | 0 + 1 | 0 + 1 | 0 + 1 | 1 + 1 |
| still-failing tests first, then model | 6 + 0 | 10 + 0 | 14 + 1 | 14 + 2 | 15 + 2 |
| alternate model / nearest reached | 7 + 0 | 12 + 0 | 14 + 0 | 14 + 2 | 15 + 3 |
| alternate model / most recent failure | 7 + 0 | 10 + 1 | 12 + 1 | 14 + 1 | 14 + 2 |
| alternate model / recent / nearest reached | 7 + 0 | 10 + 1 | 12 + 1 | 14 + 1 | 15 + 3 |
| still failing first, then alternate model / nearest | 6 + 0 | 10 + 0 | 14 + 0 | 14 + 2 | 15 + 3 |

## rtdrive `c5932970`: control: add PI controller

Missed at 5 % (2 of 34 tests); caught at 10 % (3 tests). The tool's own choice (20 % budget) included a failing test (3 tests chosen).

**Why:** The test was already failing since the commit before, and the change (a new PI controller) does not touch it. The model still ranked it 3rd, but the suite is small here, so 5 % is only 2 tests. The two tests of the new code (score 1.00) took both places.

- Real commit. Files: `include/rtd/control.h`, `src/math/control.c`, `test/unit/test_control.c`
- Changed entities (7): `main(int,char**)`, `pi_ctrl_t`, `pi_init(pi_ctrl_t*,q15_t,q15_t)`, `pi_reset(pi_ctrl_t*)`, `pi_step(pi_ctrl_t*,q15_t)`, `test/unit/test_control.c::test_integral_accumulates(void)`, `test/unit/test_control.c::test_proportional_only(void)`
- Training behind the model: 24 real commits with 11 test failures, 8 simulated changes.
- Tests reached by the graph: 2 of 34.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `test_duties_are_centred` (test_svm.c) | 3 | 0.944 | 0 | - | no | - | - | - | - | - | 6 | 1 | 0.25 | 1 | failed | commits_since_failure +4.9, runs_last_28_days +1.0, static_path +0.5 | - |
| selected instead | `test_integral_accumulates` (test_control.c) | 1 | 1 | 1 | - | yes | 0 | 0 | 3 | 4 | 5 | 0 | 0 | - | - | never run | (no model) | - |
| selected instead | `test_proportional_only` (test_control.c) | 2 | 1 | 1 | - | yes | 0 | 0 | 3 | 4 | 4 | 0 | 0 | - | - | never run | (no model) | - |
| selected instead | `test_zero_vector_is_half_duty` (test_svm.c) | 4 | 0.00442 | 0 | - | no | - | - | - | - | - | 6 | 0 | 0.125 | - | passed | tree_size_median -1.4, commits_since_failure -1.0, runs_last_28_days +0.9 | - |
| selected instead | `test_sqrt` (test_fixmath.c) | 5 | 0.00157 | 0 | - | no | - | - | - | - | - | 7 | 0 | 0.111 | - | passed | tree_size_median -1.3, commits_since_failure -0.9, failure_rate_last_20 -0.7 | - |

## rtdrive `ea5457e7`: pit: add periodic timer driver

Missed at 5 % (3 of 61 tests); caught at 10 % (6 tests). The tool's own choice (20 % budget) included a failing test (9 tests chosen).

**Why:** Same pattern: a still-failing interrupt test, unrelated to the new timer driver. Ranked 4th, behind the 3 tests of the new code; 5 % was fewer than 4 tests.

- Real commit. Files: `include/rtd/periph.h`, `include/rtd/pit.h`, `mock/mock_hw.c`, `mock/mock_hw.h`, `src/drivers/pit.c`, `test/driver/test_pit.c`
- Changed entities (17): `PIT0`, `PIT_CHANNELS`, `PIT_Channel_Type`, `PIT_TCTRL_TEN`, `PIT_TCTRL_TIE`, `PIT_TFLG_TIF`, `PIT_Type`, `main(int,char**)`, `mock_pit_advance(uint32_t)`, `mock_reset(void)`, `pit_set_period_ticks(uint32_t,uint32_t)`, `pit_start(uint32_t)` ...
- Training behind the model: 48 real commits with 24 test failures, 16 simulated changes.
- Tests reached by the graph: 8 of 61.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `test_priority_order` (test_irq.c) | 4 | 0.963 | 0 | - | no | - | - | - | - | - | 6 | 1 | 0.25 | 1 | failed | commits_since_failure +5.5, runs_last_28_days +0.8, tree_size_min -0.5 | - |
| selected instead | `test_flag_after_one_period` (test_pit.c) | 1 | 1 | 1 | - | yes | 0 | 0 | 12 | 8 | 11 | 0 | 0 | - | - | never run | (no model) | - |
| selected instead | `test_period_register` (test_pit.c) | 2 | 1 | 1 | - | yes | 0 | 0 | 12 | 6 | 7 | 0 | 0 | - | - | never run | (no model) | - |
| selected instead | `test_stopped_channel_does_not_count` (test_pit.c) | 3 | 1 | 1 | - | yes | 0 | 0 | 12 | 8 | 13 | 0 | 0 | - | - | never run | (no model) | - |
| selected instead | `test_input_read` (test_gpio.c) | 5 | 0.356 | 1 | - | yes | 1 | 0 | 12 | 3 | 1 | 5 | 0 | 0.143 | - | passed | tree_size_min +1.5, failure_rate_last_20 +0.9, runs_last_28_days +0.6 | - |

## rtdrive `84891b2f`: motor: remove duplicate output disable in motor_fault

Missed at 5 % (6 of 128 tests); **also missed** at 10 % (13 tests). The tool's own choice (20 % budget) included a failing test (10 tests chosen).

**Why:** A **new** failure. The change removes `pwm_output_enable(false)` from `motor_fault`; `test_overcurrent_trips` reaches it through `motor_current_loop` (distance 2) and is one of 8 tests that do so at that distance (fixed score 0.50). The model still gave it risk 0.006 and put it 15th, last of those eight. The test had run only once before, so its history said almost nothing, and the tree-size inputs pushed it down.

- Real commit. Files: `src/app/motor.c`
- Changed entities (1): `motor_fault(motor_t*)`
- Training behind the model: 108 real commits with 69 test failures, 36 simulated changes.
- Tests reached by the graph: 15 of 128.
- Change tags (computed afterwards, **not used by the measured model**): motor_fault_clear, motor_output_disable; judged no functional change.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `test_overcurrent_trips` (test_motor_ctrl.c) | 15 | 0.00621 | 0.5 | 0.29 | yes | 2 | 4 | 4 | 18 | 3 | 1 | 0 | 0.333 | - | passed | runs_last_28_days +1.3, tree_size_max -0.9, tree_size_median +0.9 | mock_hardware, motor_fault_clear, motor_output_disable, motor_overcurrent |
| selected instead | `test_start_and_stop` (test_motor_ctrl.c) | 1 | 0.0316 | 0.333 | 0.12 | yes | 3 | 4 | 4 | 11 | 2 | 11 | 0 | 0.0769 | - | passed | runs_last_28_days +1.6, tree_size_max -1.0, tree_size_median +0.9 | closed_loop_simulation, mock_hardware, motor_adc_interrupt_loop, motor_alignment |
| selected instead | `test_speed_reaches_target` (test_motor_system.c) | 2 | 0.0295 | 0.333 | 0.00 | yes | 3 | 4 | 4 | 11 | 2 | 2 | 0 | 0.25 | - | passed | runs_last_28_days +1.6, tree_size_max -1.0, tree_size_median +1.0 | closed_loop_simulation, mock_hardware, motor_current_loop, motor_set_speed |
| selected instead | `test_speed_holds_under_load` (test_motor_system.c) | 3 | 0.0295 | 0.333 | 0.00 | yes | 3 | 4 | 4 | 11 | 2 | 2 | 0 | 0.25 | - | passed | runs_last_28_days +1.6, tree_size_max -1.0, tree_size_median +1.0 | closed_loop_simulation, mock_hardware, motor_adc_interrupt_loop, motor_current_loop |
| selected instead | `test_pwm_fault_stops_motor` (test_motor_ctrl.c) | 4 | 0.0262 | 0.333 | 0.29 | yes | 3 | 4 | 4 | 11 | 2 | 6 | 0 | 0.125 | - | passed | runs_last_28_days +1.6, tree_size_max -1.1, tree_size_median +1.0 | mock_hardware, motor_fault_clear, motor_output_disable, motor_pwm_fault |
| selected instead | `test_alignment_pulls_rotor_to_zero` (test_motor_system.c) | 5 | 0.0244 | 0.333 | 0.08 | yes | 3 | 4 | 4 | 11 | 2 | 4 | 0 | 0.167 | - | passed | runs_last_28_days +1.6, tree_size_max -1.1, tree_size_median +1.0 | closed_loop_simulation, irq_dispatch, mock_adc, mock_hardware |
| selected instead | `test_stop_removes_torque` (test_motor_system.c) | 6 | 0.0244 | 0.333 | - | yes | 3 | 4 | 4 | 11 | 2 | 4 | 0 | 0.167 | - | passed | runs_last_28_days +1.6, tree_size_max -1.1, tree_size_median +1.0 | - |

## rtdrive `c6d9c83d`: motor: limit the voltage vector before modulation

Missed at 5 % (6 of 128 tests); **also missed** at 10 % (13 tests). The tool's own choice (20 % budget) **did not include** a failing test (9 tests chosen).

**Why:** The same test, **still failing** from the commit before. It reaches the change directly (distance 1, score 1.00), yet got risk 0.085, below neighbours that had never failed (0.43). The tree-size input pushed it down more than the recent failure pushed it up. Rank 15, just outside 10 %.

- Real commit. Files: `src/app/motor.c`
- Changed entities (1): `motor_current_loop(motor_t*,q15_t,q15_t,angle_t)`
- Training behind the model: 108 real commits with 69 test failures, 36 simulated changes.
- Tests reached by the graph: 15 of 128.
- Change tags (computed afterwards, **not used by the measured model**): motor_state_machine, motor_start_stop, motor_alignment, motor_current_loop, motor_speed_loop, motor_speed_measurement, motor_set_speed, motor_pwm_fault, motor_fault_clear, motor_overcurrent, motor_voltage_limit, motor_output_disable, motor_attach, test_framework, unit_test, driver_test, integration_test, system_test, closed_loop_simulation, makefile_build, test_runner_build, readme_docs, docs_only_change, fixed_point_math, saturation, overflow_handling, boundary_values, argument_validation, error_handling, register_access, interrupt_handling, timing, off_by_one_fix, wrong_sign_or_order_fix, bugfix_revert, refactor_simplify, precision_rounding, state_machine, callbacks, circular_buffer, concurrency_isr_main, safety_fault_handling, real_time_control, mock_hardware.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `test_overcurrent_trips` (test_motor_ctrl.c) | 15 | 0.0855 | 1 | 1.00 | yes | 1 | 2 | 2 | 19 | 2 | 2 | 1 | 0.5 | 1 | failed | commits_since_failure +2.4, tree_size_max -1.5, runs_last_28_days +1.0 | mock_hardware, motor_fault_clear, motor_output_disable, motor_overcurrent |
| selected instead | `test_idle_motor_ignores_current_loop` (test_motor_ctrl.c) | 1 | 0.428 | 1 | 1.00 | yes | 1 | 2 | 2 | 19 | 2 | 11 | 0 | 0.0769 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | closed_loop_simulation, integration_test, mock_hardware, motor_current_loop |
| selected instead | `test_q_current_request_moves_voltage` (test_motor_ctrl.c) | 2 | 0.428 | 1 | 1.00 | yes | 1 | 2 | 2 | 19 | 2 | 11 | 0 | 0.0769 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | closed_loop_simulation, mock_hardware, motor_attach, motor_current_loop |
| selected instead | `test_zero_reference_gives_centred_duties` (test_motor_ctrl.c) | 3 | 0.428 | 1 | 1.00 | yes | 1 | 2 | 2 | 19 | 2 | 11 | 0 | 0.0769 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | closed_loop_simulation, mock_hardware, motor_attach, motor_current_loop |
| selected instead | `test_alignment_ends_in_run` (test_motor_ctrl.c) | 4 | 0.324 | 1 | 1.00 | yes | 1 | 2 | 2 | 19 | 2 | 10 | 0 | 0.0833 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | interrupt_handling, mock_hardware, motor_alignment, motor_current_loop |
| selected instead | `test_adc_interrupt_drives_loop` (test_motor_ctrl.c) | 5 | 0.312 | 1 | 0.75 | yes | 1 | 2 | 2 | 19 | 2 | 9 | 0 | 0.0909 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | closed_loop_simulation, irq_dispatch, mock_hardware, motor_adc_interrupt_loop |
| selected instead | `test_speed_loop_asks_for_torque` (test_motor_ctrl.c) | 6 | 0.312 | 1 | - | yes | 1 | 2 | 2 | 19 | 2 | 8 | 0 | 0.1 | - | passed | runs_last_28_days +1.6, tree_size_median +1.0, distance_max +0.7 | - |

## cJSON `6434d864`: Merge pull request #368 from paulmalovanyi/master

Missed at 5 % (7 of 145 tests); caught at 10 % (15 tests). The tool's own choice (20 % budget) included a failing test (20 tests chosen).

**Why:** A new failure while there was **no model yet** (no failures in training, so the fixed score is used). 48 tests are reached and many share the top score 1.00. The 4 failing tests are among them at ranks 12 to 20, and ties are broken by shortest duration. Caught at 10 %.

- Real commit. Files: `CMakeLists.txt`, `Makefile`, `cJSON.c`, `cJSON.h`, `cJSON_Utils.c`
- Changed entities (7): `CJSON_DOUBLE_PRECIION`, `cJSON.c::compare_double(double,double)`, `cJSON.c::print_number(const cJSON*,printbuffer*)`, `cJSON_Compare(const cJSON*,const cJSON*,cJSON_bool)`, `cJSON_Utils.c::compare_double(double,double)`, `cJSON_Utils.c::compare_json(cJSON*,cJSON*,cJSON_bool)`, `cJSON_Utils.c::create_patches(cJSON*,const unsigned char*,cJSON*,cJSON*,cJSON_bool)`
- Training behind the model: 181 real commits with 0 test failures, 60 simulated changes. No model: the fixed score was used.
- Tests reached by the graph: 48 of 145.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `cjson_utils_should_pass_json_patch_test_tests` (json_patch_tests.c) | 20 | 1 | 1 | - | yes | 1 | 0 | 22 | 24 | 4 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| **failed** | `cjson_utils_should_pass_json_patch_test_spec_tests` (json_patch_tests.c) | 19 | 1 | 1 | - | yes | 1 | 0 | 22 | 24 | 4 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| **failed** | `print_number_should_print_positive_reals` (print_number.c) | 13 | 1 | 1 | - | yes | 1 | 8 | 22 | 8 | 1 | 162 | 0 | 0.0455 | - | passed | (no model) | - |
| **failed** | `print_number_should_print_negative_reals` (print_number.c) | 12 | 1 | 1 | - | yes | 1 | 8 | 22 | 8 | 1 | 162 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_not_accept_invalid_types` (compare_tests.c) | 1 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_compare_invalid_as_not_equal` (compare_tests.c) | 2 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_compare_raw` (compare_tests.c) | 3 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_with_opts_should_parse_utf8_bom` (parse_with_opts.c) | 4 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 83 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_compare_null` (compare_tests.c) | 5 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_compare_booleans` (compare_tests.c) | 6 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `cjson_compare_should_compare_strings` (compare_tests.c) | 7 | 1 | 1 | - | yes | 1 | 0 | 22 | 18 | 1 | 121 | 0 | 0.0455 | - | passed | (no model) | - |

## cJSON `98ecc024`: revert R_CFLAGS

Missed at 5 % (7 of 145 tests); **also missed** at 10 % (15 tests). The tool's own choice (20 % budget) **did not include** a failing test (0 tests chosen).

**Why:** The 4 tests were **still failing** from the commit before. The change is only in the Makefile, so no code entity changed, the graph reaches nothing and every score is 0. No model yet, and the fixed score ignores history, so the order is arbitrary (ranks 104 to 145).

- Real commit. Files: `Makefile`
- Changed entities (0): none
- Training behind the model: 181 real commits with 0 test failures, 60 simulated changes. No model: the fixed score was used.
- Tests reached by the graph: 0 of 145.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `cjson_utils_should_pass_json_patch_test_tests` (json_patch_tests.c) | 145 | 0 | 0 | - | no | - | - | - | - | - | 122 | 1 | 0.0909 | 1 | failed | (no model) | - |
| **failed** | `cjson_utils_should_pass_json_patch_test_spec_tests` (json_patch_tests.c) | 133 | 0 | 0 | - | no | - | - | - | - | - | 122 | 1 | 0.0909 | 1 | failed | (no model) | - |
| **failed** | `print_number_should_print_positive_reals` (print_number.c) | 112 | 0 | 0 | - | no | - | - | - | - | - | 163 | 1 | 0.0909 | 1 | failed | (no model) | - |
| **failed** | `print_number_should_print_negative_reals` (print_number.c) | 104 | 0 | 0 | - | no | - | - | - | - | - | 163 | 1 | 0.0909 | 1 | failed | (no model) | - |
| selected instead | `skip_utf8_bom_should_skip_bom` (misc_tests.c) | 1 | 0 | 0 | - | no | - | - | - | - | - | 84 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `typecheck_functions_should_check_type` (misc_tests.c) | 2 | 0 | 0 | - | no | - | - | - | - | - | 163 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_array` (parse_value.c) | 3 | 0 | 0 | - | no | - | - | - | - | - | 182 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_false` (parse_value.c) | 4 | 0 | 0 | - | no | - | - | - | - | - | 182 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_object` (parse_value.c) | 5 | 0 | 0 | - | no | - | - | - | - | - | 182 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `print_string_should_print_utf8` (print_string.c) | 6 | 0 | 0 | - | no | - | - | - | - | - | 163 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `print_value_should_print_array` (print_value.c) | 7 | 0 | 0 | - | no | - | - | - | - | - | 163 | 0 | 0.0455 | - | passed | (no model) | - |

## cJSON `1f970e7d`: fix double comparison

Missed at 5 % (7 of 145 tests); **also missed** at 10 % (15 tests). The tool's own choice (20 % budget) **did not include** a failing test (1 tests chosen).

**Why:** The same 4 tests, still failing. The change is in an example file of the tests, which they do not use. Again no model, and the fixed score ignores that they failed last time.

- Real commit. Files: `tests/readme_examples.c`
- Changed entities (1): `tests/readme_examples.c::supports_full_hd(const char*)`
- Training behind the model: 181 real commits with 0 test failures, 60 simulated changes. No model: the fixed score was used.
- Tests reached by the graph: 1 of 145.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `cjson_utils_should_pass_json_patch_test_tests` (json_patch_tests.c) | 145 | 0 | 0 | - | no | - | - | - | - | - | 123 | 2 | 0.136 | 1 | failed | (no model) | - |
| **failed** | `cjson_utils_should_pass_json_patch_test_spec_tests` (json_patch_tests.c) | 133 | 0 | 0 | - | no | - | - | - | - | - | 123 | 2 | 0.136 | 1 | failed | (no model) | - |
| **failed** | `print_number_should_print_positive_reals` (print_number.c) | 112 | 0 | 0 | - | no | - | - | - | - | - | 164 | 2 | 0.136 | 1 | failed | (no model) | - |
| **failed** | `print_number_should_print_negative_reals` (print_number.c) | 105 | 0 | 0 | - | no | - | - | - | - | - | 164 | 2 | 0.136 | 1 | failed | (no model) | - |
| selected instead | `supports_full_hd_should_check_for_full_hd_support` (readme_examples.c) | 1 | 1 | 1 | - | yes | 1 | 0 | 0 | 0 | 1 | 75 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `skip_utf8_bom_should_skip_bom` (misc_tests.c) | 2 | 0 | 0 | - | no | - | - | - | - | - | 85 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `typecheck_functions_should_check_type` (misc_tests.c) | 3 | 0 | 0 | - | no | - | - | - | - | - | 164 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_array` (parse_value.c) | 4 | 0 | 0 | - | no | - | - | - | - | - | 183 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_false` (parse_value.c) | 5 | 0 | 0 | - | no | - | - | - | - | - | 183 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `parse_value_should_parse_object` (parse_value.c) | 6 | 0 | 0 | - | no | - | - | - | - | - | 183 | 0 | 0.0455 | - | passed | (no model) | - |
| selected instead | `print_string_should_print_utf8` (print_string.c) | 7 | 0 | 0 | - | no | - | - | - | - | - | 164 | 0 | 0.0455 | - | passed | (no model) | - |

## cJSON `a82449fa`: Merge pull request #456 from miaoerduo/master

Missed at 5 % (8 of 151 tests); **also missed** at 10 % (15 tests). The tool's own choice (20 % budget) included a failing test (66 tests chosen).

**Why:** A **new** failure. `parse_array` changed and the failing test calls it directly (distance 1, score 1.00). The model, trained on only 19 failures that all came from one earlier breakage, gave it 0.034 and rank 51. It ranked the two tests that had broken before higher.

- Real commit. Files: `cJSON.c`
- Changed entities (4): `cJSON.c::parse_array(cJSON*,parse_buffer*)`, `cJSON.c::parse_object(cJSON*,parse_buffer*)`, `cJSON_DetachItemViaPointer(cJSON*,cJSON*)`, `cJSON_ReplaceItemViaPointer(cJSON*,cJSON*,cJSON*)`
- Training behind the model: 206 real commits with 19 test failures, 69 simulated changes.
- Tests reached by the graph: 74 of 151.
- Change tags (computed afterwards, **not used by the measured model**): item_linked_list, detach_item, replace_item, parse_array, parse_object, circular_limit, denial_of_service_fix, stack_overflow_guard, error_handling.

|  | test | rank | risk | fixed score | tag overlap | graph reaches | distance | tree size min | tree size max | fan-out max | paths max | runs | failures | failure rate (20) | commits since failure | last run | what moved the model's score (log-odds) | test tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **failed** | `parse_array_should_parse_arrays_with_one_element` (parse_array.c) | 51 | 0.0341 | 1 | 0.17 | yes | 1 | 6 | 6 | 15 | 1 | 208 | 0 | 0.0455 | - | passed | tree_size_min +0.9, tree_size_max +0.5, max_outdegree_max +0.3 | item_linked_list, parse_array, parse_invalid_input, parse_null_termination |
| selected instead | `cjson_delete_item_from_array_should_not_broken_list_structure` (misc_tests.c) | 1 | 0.269 | 0.333 | 0.17 | yes | 3 | 6 | 13 | 15 | 1 | 11 | 0 | 0.0769 | - | passed | max_outdegree_min +1.2, max_outdegree_median +1.1, tree_size_min +1.0 | add_self_prevention, delete_item, item_linked_list, memory_leak_fix |
| selected instead | `cjson_utils_should_pass_json_patch_test_cjson_utils_tests` (json_patch_tests.c) | 2 | 0.18 | 0.2 | 0.10 | yes | 5 | 6 | 13 | 24 | 3 | 148 | 0 | 0.0455 | - | passed | max_outdegree_max +1.4, tree_size_min +1.2, distance_median -0.3 | allocation_failure_mock, backward_compat, boundary_values, buffer_bounds_checks |
| selected instead | `cjson_utils_should_pass_json_patch_test_spec_tests` (json_patch_tests.c) | 3 | 0.142 | 0.2 | 0.00 | yes | 5 | 6 | 13 | 24 | 3 | 148 | 6 | 0.0455 | 22 | passed | max_outdegree_max +1.4, tree_size_min +1.2, distance_median -0.2 | patch_apply, patch_conformance_suite, patch_error_handling, patch_generate |
| selected instead | `cjson_utils_should_pass_json_patch_test_tests` (json_patch_tests.c) | 4 | 0.142 | 0.2 | 0.00 | yes | 5 | 6 | 13 | 24 | 3 | 148 | 7 | 0.0909 | 16 | passed | max_outdegree_max +1.4, tree_size_min +1.2, distance_median -0.2 | merge_patch_apply, merge_patch_generate, merge_patch_memory, patch_apply |
| selected instead | `test14_should_not_be_parsed` (parse_examples.c) | 5 | 0.137 | 0.25 | 0.17 | yes | 4 | 6 | 6 | 15 | 1 | 10 | 0 | 0.0833 | - | passed | tree_size_min +1.0, max_outdegree_median +0.5, tree_size_max +0.4 | buffer_bounds_checks, error_handling, parse_buffer, parse_entry_points |
| selected instead | `test13_should_be_parsed_without_null_termination` (parse_examples.c) | 6 | 0.137 | 0.25 | - | yes | 4 | 6 | 6 | 15 | 1 | 10 | 0 | 0.0833 | - | passed | tree_size_min +1.0, max_outdegree_median +0.5, tree_size_max +0.4 | - |
| selected instead | `parse_with_opts_should_return_parse_end` (parse_with_opts.c) | 7 | 0.135 | 0.25 | - | yes | 4 | 6 | 6 | 15 | 1 | 148 | 0 | 0.0455 | - | passed | tree_size_min +1.1, tree_size_max +0.4, max_outdegree_median +0.4 | - |
| selected instead | `parse_with_opts_should_handle_empty_strings` (parse_with_opts.c) | 8 | 0.135 | 0.25 | - | yes | 4 | 6 | 6 | 15 | 1 | 148 | 0 | 0.0455 | - | passed | tree_size_min +1.1, tree_size_max +0.4, max_outdegree_median +0.4 | - |

