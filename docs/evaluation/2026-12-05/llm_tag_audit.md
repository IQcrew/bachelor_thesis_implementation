# Audit of the LLM tags (5 December 2026)

Question: are the tags the local model (Qwen3.5-4B via llama.cpp) gives to changes and tests right, and what would a better tagger or prompt change?

## Method

- Tags audited: the stored answers of the 4 December evaluation (`docs/evaluation/default_model/stored_answers/answers_*.pickle`), tagger v4, tag sets of `ws_cjson` (82 tags) and `ws_rtdrive` (87 tags). The LLM was not asked again, no external API was called.
- Sample: 30 changes and 30 tests per project. Changes: 15 failing and 15 passing commits, spread over different first files (seed 7). Tests: spread over test files (seed 11).
- Judge: me, reading the diff (first-parent diff for merges) or the test function with its helpers, and the project's tag list. For each item I wrote the correct "main" and "slight" tags, including general aspects. A stored tag is right if it is in my main or slight set; strength mismatches are counted separately.
- Cross-check: rtdrive history has a generator label per commit (`bug`, `fix`, `tidy`). All 30 of my rtdrive calls (real edit or only cosmetic) agree with it.
- Limits: 120 items, one judge, so single numbers are about ±0.1. Judgements and scripts are in `llm_tag_audit_data/`.

## Result 1: tag precision and recall

Precision = stored tags that are right / stored tags. Recall = correct tags that are stored / correct tags.

| Items (30 each) | Stored tags per item | Correct tags per item | Precision | Recall | Exact tag set | At least one main tag found | All main tags found |
|---|---|---|---|---|---|---|---|
| cJSON changes | 0.8 | 1.4 | 0.71 | 0.41 | 15 / 30 | 11 / 15 | 7 / 15 |
| rtdrive changes | 2.1 | 1.3 | 0.26 | 0.42 | 5 / 30 | 10 / 18 | 6 / 18 |
| cJSON tests | 3.3 | 2.8 | 0.58 | 0.69 | 6 / 30 | 26 / 30 | 16 / 30 |
| rtdrive tests | 2.6 | 3.0 | 0.86 | 0.75 | 8 / 30 | 26 / 30 | 23 / 30 |

"At least one / all main tags found" counts only items that have a correct tag (changes with no correct tag are the "no functional change" ones, 15 in cJSON and 12 in rtdrive). Strength (main or slight) is wrong on 7 of 33 right tags on changes and 27 of 124 on tests.

Verdict: the test tags are usable (rtdrive good, cJSON over-tagged). The change tags are weak: about half of the changes with a real edit get no right main tag on rtdrive, and recall is 0.4 on both.

## Result 2: by kind of tag (both projects)

| Kind of tag | Changes: stored / correct | Changes: precision | Changes: recall | Tests: stored / correct | Tests: precision | Tests: recall |
|---|---|---|---|---|---|---|
| area | 38 / 55 | 0.53 | 0.36 | 127 / 133 | 0.76 | 0.72 |
| object (structs) | 7 / 3 | 0.43 | 1.0 | 7 / 2 | 0.29 | 1.0 |
| platform | 4 / 3 | 0.50 | 0.67 | 17 / 8 | 0.47 | 1.0 |
| 7 kept aspects | 29 / 15 | 0.24 | 0.47 | 17 / 24 | 0.82 | 0.58 |
| 5 dropped aspects | 8 / 3 | 0.12 | 0.33 | 9 / 5 | 0.44 | 0.80 |

Object and platform counts are small, read them as a direction only.

## Result 3: the 12 general aspects (changes and tests together, both projects)

| Aspect | Right | Wrong (over-tag) | Missed |
|---|---|---|---|
| numeric_precision | 6 | 13 | 0 |
| boundaries_limits | 3 | 6 | 4 |
| memory_buffers | 5 | 4 | 3 |
| interrupts_callbacks | 4 | 0 | 5 |
| state_lifecycle | 2 | 1 | 2 |
| timing | 1 | 1 | 1 |
| indexing_iteration | 0 | 0 | 3 |
| argument_validation (dropped) | 5 | 5 | 3 |
| error_handling (dropped) | 0 | 3 | 0 |
| data_transformation (dropped) | 0 | 3 | 0 |
| concurrency_ordering (dropped) | 0 | 1 | 0 |
| configuration_options (dropped) | 0 | 0 | 0 |

- `numeric_precision` is the worst: 13 wrong against 6 right, almost all on rtdrive changes, where a fixed-point file makes the model add it to everything. It was never missed.
- The dropped aspects are mostly wrong when used (12 wrong against 5 right, all of those 5 are `argument_validation`). Dropping them is supported.
- The kept aspects are over-used on changes (precision 0.24) and under-used on tests (recall 0.58): `interrupts_callbacks` and `indexing_iteration` are missed, `numeric_precision` and `boundaries_limits` are added without reason.

## Result 4: typical errors

| Error | Where | Count in the sample | Example |
|---|---|---|---|
| Real edit not recognised, tags come from cosmetic edits | rtdrive changes | 8 of 18 changes with a real edit get only wrong tags | `b6a5bfbc`: the real edit is the power-of-two check in `adc_set_averaging`; stored `numeric_precision`, `sign_saturate_clamp`, `frame_transforms` (from a parenthesis edit in `transform.c`) |
| Cosmetic-only change not called "no functional change" | rtdrive changes | 9 of 12 | `c2736bdc`: one pair of added parentheses, stored `irq_dispatch_priority` |
| Failing change called "no functional change" | both | 1 of 30 sampled failing changes; on all rtdrive bug commits 17 of 284 | `ed4a9867` (cJSON): `value = NULL` removed after `cJSON_free(value)`, double free, stored `[]` and no-functional-change |
| Generic aspects on everything | rtdrive changes | 19 of 23 kept-aspect tags wrong | `numeric_precision` on `da3bc3ab`, `78009c8e`, `9bb7f4e2`, `667393b6` |
| Wrong neighbour tag in the right area | both | several | `7a9e5268`: `generate_merge_patch` flipped, stored `merge_patch_apply` instead of `merge_patch_generate` |
| Name confusion | cJSON | 1 | `d75ded5e`: edit in a test file with a helper `compare_double`, stored `compare` (that is `cJSON_Compare`) |
| Edit outside the code tagged by area | cJSON changes | 3 of 15 no-tag items | `79876e2d`: fuzz harness and shell script, stored `c_library_calls` |
| Platform tags on whole tests | cJSON tests | 8 platform tags wrong of 9 | `cjson_utils_functions_shouldnt_crash_with_null_pointers`: 13 tags, four of them `c_library_calls`, `locale_settings`, `floating_point`, `compiler_portability` |
| Setup calls tagged as main | cJSON tests | 17 strength errors (main against slight) on 57 right tags | `parse_with_opts_should_handle_empty_strings`: `parse_literals` main |
| Test tagged by what it uses, not by what it checks | both | no right main tag: 4 of 30 in each project; at least one main tag missed: 14 cJSON, 7 rtdrive | `parse_hex4_should_parse_all_combinations`: stored `parse_numbers`, `parse_literals`, `parse_options`; right is `parse_unicode` |
| Test tagged only by a hardware or generic tag | rtdrive tests | 5 of 30 | `test_offset_is_applied`: only `adc_hardware`, the area `adc_averaging_calibration` is missed; `test_boost_saturates`: only `boundaries_limits`, `audio_gain` is missed |
| Over-tagged tests | both | 5 tests with 8 or more tags (cJSON 13, 12, 11, 8; rtdrive 10) | `test_tone_reaches_output_unchanged`: 10 tags, `timing` wrong |

Reading: the rtdrive history has 23 % `tidy` commits (185 of 801) that only add or remove parentheses, and every bug or fix commit carries one to three such edits next to the real one. This is a property of the generated history. The small model does not see which hunk is the real one. On the whole rtdrive set, 130 of 185 tidy commits got tags and 17 of 284 bug commits were labelled "no functional change".

## Result 5: the "57 % comment or format only" label

| Check | Result |
|---|---|
| cJSON, all 1040 stored kind answers | 11 % contain `comment_or_format_only`, 4 % have it alone (45 answers) |
| rtdrive kind answers | not stored (the cache has none), so 57 % could not be recounted |
| rtdrive diffs, my 30 samples | all 29 non-empty diffs contain at least one parenthesis-only hunk; 12 of 30 have no real edit (11 only parentheses, 1 empty diff) |

Cause: the label is multi-kind, and every rtdrive PR contains a cosmetic hunk, so the model is right to list it next to `logic_fix`. It is not a tagger error, but the label then carries almost no information on rtdrive. The kind label has been dropped from the model inputs already.

## Result 6: what the errors cost in the one thing the tags are for

Overlap of change tags and test tags, as the weighted tag overlap (main 1, slight 0.5, minimum per shared tag). For each failing test, the share of passing tests with a lower overlap (0.5 = random, 1 = ranked first). This is a simple stand-in, not the repository's `relevance` column.

| Set | Stored change tags: failing test has no overlap at all | Mean rank share |
|---|---|---|
| cJSON, all 290 failing commits | 37 % of commits | 0.72 |
| rtdrive, 284 bug commits | 42 % of commits | 0.62 |

Replacing only the change tags with my judged ones on the sampled failing commits (test tags stay as stored; pairs of change and failing test, a small sample, not independent):

| Project | Pairs | No overlap, stored tags | No overlap, judged tags | Mean rank share, stored | Mean rank share, judged |
|---|---|---|---|---|---|
| cJSON | 43 | 56 % | 33 % | 0.71 | 0.81 |
| rtdrive (bug commits) | 25 | 76 % | 36 % | 0.56 | 0.80 |

So correct change tags would turn the overlap from nearly random on rtdrive (0.56) to a good ranking (0.80), and on cJSON from 0.71 to 0.81. This is an upper bound for a better tagger, since I knew what the edit does and the test tags are still the model's.

## How large is the gap

| Part | Gap |
|---|---|
| Test tags | small to moderate: rtdrive 0.86 / 0.75, cJSON 0.58 / 0.69 (precision / recall) |
| Change tags | large: precision 0.71 / 0.26, recall 0.41 / 0.42 (cJSON / rtdrive) |
| Aspects on changes | large (precision 0.24), on tests moderate |
| "No functional change" | missed on 9 of 12 cosmetic rtdrive changes, and 1 sampled failing change (17 of 284 bug commits on all of rtdrive) was passed as harmless |

## What would help

| Change | Expected effect | Needs the API? |
|---|---|---|
| Remove cosmetic hunks before asking: compare the token streams of old and new code (the project's own C lexer exists) and drop hunks that differ only in parentheses, whitespace or comments. If nothing is left, answer "no functional change" without an LLM call | Fixes the largest error on rtdrive (cosmetic tags, 9 of 12 missed no-change, wrong tags from noise hunks); also lowers cost. Works for any model | No |
| Give the tagger the changed functions (names of the changed entities from the static analysis, and the `@@` function context) and ask about each changed function separately, then take the union | The real edit is no longer lost among other hunks; tags of descriptions that name functions (for example `q15_sqrt` in `divide_sqrt`) become easy to match | No |
| Ask aspects in a separate step, per changed function, with the rule "only if the edited line is about it", or drop `numeric_precision` and `boundaries_limits` from the change prompt and derive them from the changed lines | Cuts the 19 wrong aspect tags per 30 changes; they were never right in numbers worth keeping | No |
| Offer platform tags to a test only when its code mentions the matching calls (for example `strtod`, `setlocale`) | Removes 8 of 9 wrong platform tags on cJSON tests | No |
| Ask "what does this test check, in one sentence" first, then tag from that sentence; list the called functions of the code under test | Fixes tests tagged by what they use (`parse_hex4`), and setup tags marked main | No |
| A stronger tagger (Claude Sonnet) on top of these | Most likely better on the remaining part: the confusion between neighbouring tags (`merge_patch_generate` and `merge_patch_apply`), "main" against "slight", and over-tagging system tests. I did not measure it; I expect it to fix the generic-aspect over-use less than the prefilter fixes the noise | Yes, to measure |

The two-step area pick: I cannot tell from the stored answers whether it loses tags, because the intermediate area answers are not stored. Wrong tags were mostly within the right area or from noise hunks, so the area step did not look like the main problem in this sample.

## Will it improve the model result?

- The tag overlap carries about 3 to 4 % of the model today, and the earlier run without tags showed no change on rtdrive (306 against 307) and a drop on cJSON (189 against 208). That matches this audit: the change tags are too wrong to help.
- With right change tags the overlap column itself becomes strong (rank share 0.56 to 0.80 on rtdrive, 0.71 to 0.81 on cJSON). That is the best case; how much the model gains is open, because history and graph columns already catch the same failures.
- My estimate: a clear gain on the column, a modest gain on the final result (the model keeps leaning on history and graph), most visible where those do not separate the tests, as on rtdrive. This needs a measurement, not a promise.
- Cheapest way to measure: add the cosmetic-hunk filter and the per-function question, re-tag the 2207 changes and the 293 tests with a Claude Sonnet key (about 2500 calls), swap the answer files into `tools/ablation_llm.py` and compare the full evaluation. Then run this audit's sample again on the new answers to get the new precision and recall.

## Follow-up: cosmetic-hunk filter implemented (5 December, afternoon)

- Code: `without_cosmetic_groups` in `src/tsel/modules/code/patch.py`, used by `_code_only` in `llm_tagger.py` (so for `tag_change` and `classify_change`). A group of removed and added lines is dropped when both lex to the same tokens (whitespace, comments and parentheses around a whole expression do not count; `#define` bodies do count). Hunks and C files with no changed line left are not shown. If no C file keeps a change and there is no other file, the LLM is not asked and the answer is "no functional change".
- Tagger version 4 -> 5, so cached answers are asked again at the next tagging run. The LLM was not run; the evaluation numbers are unchanged until re-tagged on the GPU.
- Tests: 6 new cases (paren-only, `#define` change, real edit next to cosmetic one, empty hunk, whole change skipped, cosmetic file left out of the prompt). `test_change_shape` and `test_llm_tagger` pass. The full suite has 58 errors in this VM (Python 3.10: `fromisoformat` with `Z`); the count is the same with and without the change, none is in these modules.
- Check on all 801 rtdrive PRs (first-parent diffs, no LLM): 176 of 185 `tidy` PRs are now answered without an LLM call; the other 8 `tidy` PRs contain real edits (the generator labelled them `tidy` but changed `>=` to `>` or `|` to `&` in them) and are still asked. All 576 `bug` and `fix` PRs are still asked, none lost its real edit (the first version ignored `#define` values and wrongly skipped 2 of them; fixed and covered by a test). So 22 % of rtdrive PRs need no call.
- On my 30 sampled rtdrive changes all 11 cosmetic-only diffs become empty and none of the real ones.
- Not changed: README, thesis, other tagger prompts, the `change_shape` columns (they still use the unfiltered changed lines).

## Follow-up: the sampled changes re-tagged with version 5

The 60 sampled changes were tagged again on the GPU with the filter (`llm_tag_audit_data/retag.py`, answers in `retag_cjson.json` and `retag_rtdrive.json`) and scored against the same judgements. The notes above on the LLM not being run describe the state before this run. Tests were not re-tagged, and the full evaluation was not run again.

| Change tags, 30 per project (v4 -> v5) | cJSON | rtdrive |
|---|---|---|
| Precision | 0.71 -> 0.72 | 0.26 -> 0.70 |
| Recall | 0.41 -> 0.44 | 0.42 -> 0.50 |
| Exact tag set | 15 -> 15 of 30 | 5 -> 17 of 30 |
| At least one main tag found | 11 -> 11 of 15 | 10 -> 14 of 18 |
| All main tags found | 7 -> 7 of 15 | 6 -> 9 of 18 |
| "No functional change" recognised | 11 -> 11 of 16 | 3 -> 12 of 12 |
| Mean rank share of the failing test (judged tags) | 0.71 -> 0.72 (0.81) | 0.56 -> 0.66 (0.80) |
| Pairs with no overlap (judged tags) | 56 % -> 53 % (33 %) | 76 % -> 64 % (36 %) |

- Both projects together: precision 0.38 -> 0.71, recall 0.42 -> 0.47, exact tag set 20 -> 32 of 60.
- cJSON: one answer changed. `ed4a9867` (the double free) is no longer called "no functional change".
- rtdrive: 24 answers changed. By F1 per item, 20 got better and 3 worse. On the 18 changes with a real edit alone, precision went 0.34 -> 0.70 and recall 0.42 -> 0.50.
- The gain comes mainly from removing the parenthesis-only noise of the generated rtdrive history. Recall rose little: about half of the correct tags are still missed.
- Limits: the filter was designed after looking at this same sample, so these numbers may be optimistic for other changes. 30 items per project, one judge, about ±0.1.
