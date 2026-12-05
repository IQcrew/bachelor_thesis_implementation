# Tag lists of cJSON and rtdrive (5 December 2026)

Current sets and the sets before the pruning of 3 and 4 December. Read only, no tag file changed.


## cJSON: current (82 tags)

| Category | Group | Tag | Description |
|---|---|---|---|
| general | aspects | `argument_validation` | rejecting bad arguments, NULL pointers or values out of range |
| general | aspects | `error_handling` | detecting, reporting and recovering from errors and faults |
| general | aspects | `boundaries_limits` | limits, clamping, saturation, overflow, smallest and largest values |
| general | aspects | `numeric_precision` | rounding, truncation, scaling and number formats |
| general | aspects | `data_transformation` | computing or converting a result from input data |
| general | aspects | `memory_buffers` | buffers, copying, allocation, ownership and freeing |
| general | aspects | `indexing_iteration` | loops, indexes, counts, order of elements and wrap-around |
| general | aspects | `state_lifecycle` | initialisation, reset, start, stop and changes of state |
| general | aspects | `timing` | periods, delays, timeouts and rates |
| general | aspects | `interrupts_callbacks` | interrupt service, status flags, callbacks and events |
| general | aspects | `concurrency_ordering` | shared data, locking and the order of accesses |
| general | aspects | `configuration_options` | settings, modes and options that change behaviour |
| area | item_values | `null_bool_items` | null, true, false and bool items |
| area | item_values | `number_items` | number items, valueint saturation and valuedouble |
| area | item_values | `string_items` | string items |
| area | item_values | `raw_items` | raw JSON items |
| area | item_values | `type_checks` | the cJSON_Is... predicates |
| area | item_values | `value_getters` | GetStringValue and GetNumberValue |
| area | item_values | `number_bool_setters` | SetNumberHelper and SetBoolValue |
| area | item_values | `string_setter` | SetValuestring, overlap and leaks |
| area | creating_items | `create_values` | cJSON_Create... of single values, arrays and objects |
| area | creating_items | `create_typed_arrays` | CreateIntArray, FloatArray, DoubleArray, StringArray |
| area | creating_items | `item_references` | reference items and constant keys that do not own their data |
| area | creating_items | `add_to_array` | AddItemToArray |
| area | creating_items | `add_to_object` | AddItemToObject, keys and aliasing |
| area | creating_items | `add_helpers` | the cJSON_Add...ToObject helpers |
| area | access_and_change | `array_access` | size, item by index and cJSON_ArrayForEach |
| area | access_and_change | `object_lookup` | GetObjectItem and HasObjectItem |
| area | access_and_change | `key_case_sensitivity` | case sensitive and insensitive keys |
| area | access_and_change | `detach_item` | detaching items |
| area | access_and_change | `delete_item` | deleting from a container and cJSON_Delete |
| area | access_and_change | `insert_item` | InsertItemInArray |
| area | access_and_change | `replace_item` | the Replace functions |
| area | copy_and_compare | `duplicate` | cJSON_Duplicate |
| area | copy_and_compare | `compare` | cJSON_Compare |
| area | copy_and_compare | `circular_depth_limit` | limits against too deep or circular trees |
| area | parsing | `parse_literals` | parsing null, true and false and choosing the value parser |
| area | parsing | `parse_numbers` | parsing numbers |
| area | parsing | `parse_large_numbers` | very large and very small numbers |
| area | parsing | `locale_decimal_point` | the decimal point of the locale |
| area | parsing | `parse_strings` | strings and backslash escapes |
| area | parsing | `parse_unicode` | hex escapes, UTF-16 surrogates and UTF-8 output |
| area | parsing | `parse_arrays` | parsing arrays |
| area | parsing | `parse_objects` | parsing objects |
| area | parsing | `parse_whitespace_bom` | whitespace and byte order mark |
| area | parsing | `parse_options` | length, required null termination, end pointer |
| area | parsing | `parse_errors` | malformed input and the error position |
| area | parsing | `parse_nesting_limit` | too deeply nested input |
| area | printing | `print_numbers` | number text and precision |
| area | printing | `print_non_finite` | NaN and infinity |
| area | printing | `print_strings` | escaping and UTF-8 in output |
| area | printing | `print_literals` | null, true, false and raw |
| area | printing | `print_arrays` | printing arrays |
| area | printing | `print_objects` | printing objects |
| area | printing | `print_formatting` | formatted and unformatted output |
| area | printing | `print_buffer_growth` | the output buffer and its growth |
| area | printing | `print_preallocated` | printing into a caller's buffer |
| area | minify_and_memory | `minify_whitespace` | removing whitespace, keeping strings |
| area | minify_and_memory | `minify_comments` | removing comments |
| area | minify_and_memory | `allocator_hooks` | cJSON_InitHooks, cJSON_malloc and cJSON_free |
| area | minify_and_memory | `allocation_failure` | behaviour when memory cannot be allocated |
| area | json_pointer | `pointer_lookup` | GetPointer with array indexes |
| area | json_pointer | `pointer_escapes` | the ~0 and ~1 escapes |
| area | json_pointer | `pointer_construction` | FindPointerFromObjectTo |
| area | json_patch | `patch_generate` | GeneratePatches and AddPatchToArray |
| area | json_patch | `patch_add_remove` | applying add and remove |
| area | json_patch | `patch_replace` | applying replace |
| area | json_patch | `patch_move_copy` | applying move and copy |
| area | json_patch | `patch_test_operation` | applying test |
| area | json_patch | `patch_invalid` | invalid or failing patches |
| area | merge_patch_and_sort | `merge_patch_apply` | cJSONUtils_MergePatch |
| area | merge_patch_and_sort | `merge_patch_generate` | cJSONUtils_GenerateMergePatch |
| area | merge_patch_and_sort | `sort_object` | sorting the members of an object |
| object | item_values | `item_nodes` | the item struct, its fields and type bits |
| object | access_and_change | `tree_links` | the next, prev and child links between items |
| object | parsing | `working_buffers` | internal structs that hold input or output while working |
| object | minify_and_memory | `function_tables` | structs of function pointers such as the allocator hooks |
| object | creating_items | `public_declarations` | declarations and macros in the headers |
| platform | platform | `c_library_calls` | strtod, sprintf, sscanf, memcpy, strcmp |
| platform | platform | `locale_settings` | the C locale |
| platform | platform | `floating_point` | double arithmetic, comparison, isnan and isinf |
| platform | platform | `compiler_portability` | visibility, calling convention and compiler specific code |

## cJSON: before the pruning (174 tags, 153 not in the current set)

| Tag | Description | Still in current set |
|---|---|---|
| `json_item_struct` | the cJSON node struct: next, prev, child, type, valuestring, valueint, valuedouble, string |  |
| `item_type_flags` | type bit flags such as cJSON_Number, cJSON_String, cJSON_Array, cJSON_Raw, IsReference, StringIsConst |  |
| `type_null_true_false` | JSON null, true and false item types |  |
| `type_number_item` | number items with valueint and valuedouble |  |
| `type_string_item` | string items with valuestring |  |
| `type_array_item` | array items stored as a child linked list |  |
| `type_object_item` | object items with a key name in the string field |  |
| `type_raw_item` | raw items printed as given, without escaping |  |
| `type_invalid_item` | the invalid item type and its checks |  |
| `cjson_bool_type` | the cJSON_bool typedef and the true/false macro handling |  |
| `item_linked_list` | sibling next/prev pointers and child head of arrays and objects |  |
| `item_reference` | reference items that point to data owned by someone else |  |
| `const_string_key` | keys marked cJSON_StringIsConst, not freed on delete |  |
| `item_type_checks` | cJSON_IsNumber, IsString, IsArray, IsObject, IsBool, IsNull and the other type predicates |  |
| `value_getters` | cJSON_GetStringValue and cJSON_GetNumberValue | yes |
| `value_setters` | cJSON_SetNumberHelper, SetValuestring, SetBoolValue and the SetNumberValue macros |  |
| `int_double_saturation` | valueint clamped to INT_MAX and INT_MIN while valuedouble keeps the exact number |  |
| `create_item` | allocating a new item with cJSON_New_Item |  |
| `create_null_bool` | cJSON_CreateNull, True, False and Bool |  |
| `create_number` | cJSON_CreateNumber |  |
| `create_string` | cJSON_CreateString and duplicating the string |  |
| `create_raw` | cJSON_CreateRaw |  |
| `create_array_object` | cJSON_CreateArray and cJSON_CreateObject |  |
| `create_typed_arrays` | cJSON_CreateIntArray, FloatArray, DoubleArray and StringArray | yes |
| `create_references` | cJSON_CreateStringReference, ArrayReference and ObjectReference |  |
| `add_to_array` | cJSON_AddItemToArray and the tail lookup | yes |
| `add_to_object` | cJSON_AddItemToObject and AddItemToObjectCS | yes |
| `add_reference_to_container` | cJSON_AddItemReferenceToArray and AddItemReferenceToObject |  |
| `add_helper_functions` | the cJSON_Add...ToObject helpers that create an item and return it (Null, True, False, Bool, Number, String, Raw, Object, Array) |  |
| `add_self_prevention` | refusing to add an item to itself or add a null item |  |
| `string_alias_handling` | adding with a key that aliases the item's own string, use after free guard |  |
| `get_array_size_item` | cJSON_GetArraySize and cJSON_GetArrayItem |  |
| `get_object_item` | cJSON_GetObjectItem and cJSON_HasObjectItem |  |
| `case_sensitive_lookup` | case sensitive variants of lookup, detach, delete and replace functions |  |
| `case_insensitive_compare` | case_insensitive_strcmp with tolower |  |
| `array_foreach_macro` | the cJSON_ArrayForEach macro and its null handling |  |
| `version_info` | cJSON_Version and the CJSON_VERSION_* macros |  |
| `detach_item` | cJSON_DetachItemFromArray, FromObject and detach_item_from_array | yes |
| `detach_via_pointer` | cJSON_DetachItemViaPointer |  |
| `delete_item` | cJSON_Delete and the recursive free of children, strings and values | yes |
| `delete_from_container` | cJSON_DeleteItemFromArray and DeleteItemFromObject |  |
| `insert_item` | cJSON_InsertItemInArray | yes |
| `replace_item` | cJSON_ReplaceItemInArray, InObject and ViaPointer | yes |
| `replace_keeps_name` | replacing an object member keeps its key name |  |
| `duplicate_item` | cJSON_Duplicate, shallow and recursive |  |
| `duplicate_depth_limit` | recursion limit in duplicate against stack exhaustion |  |
| `compare_items` | cJSON_Compare and compare_double |  |
| `parse_entry_points` | cJSON_Parse, ParseWithLength, ParseWithOpts and ParseWithLengthOpts |  |
| `parse_value_dispatch` | parse_value choosing the parser by the first character |  |
| `parse_number` | parse_number with strtod |  |
| `parse_number_locale` | the decimal point of the current locale in number parsing and printing |  |
| `parse_string` | parse_string and escape sequences |  |
| `parse_unicode_escapes` | \uXXXX handling, parse_hex4 and utf16_literal_to_utf8 |  |
| `utf16_surrogates` | UTF-16 surrogate pairs in strings |  |
| `parse_array` | parse_array |  |
| `parse_object` | parse_object with keys and values |  |
| `parse_whitespace` | buffer_skip_whitespace |  |
| `parse_utf8_bom` | skip_utf8_bom, byte order mark at the start of input |  |
| `parse_null_termination` | require_null_terminated option and parsing without a terminating zero |  |
| `parse_end_pointer` | return_parse_end and the global error pointer |  |
| `parse_error_position` | cJSON_GetErrorPtr and the error offset |  |
| `parse_buffer` | parse_buffer struct with content, length, offset and depth |  |
| `buffer_bounds_checks` | can_read, can_access_at_index and buffer_at_offset macros |  |
| `nesting_limit` | CJSON_NESTING_LIMIT against deep recursion |  |
| `circular_limit` | CJSON_CIRCULAR_LIMIT against circular references |  |
| `parse_big_numbers` | very large and very small numbers in parsing |  |
| `parse_invalid_input` | rejecting malformed JSON |  |
| `print_entry_points` | cJSON_Print, PrintUnformatted, PrintBuffered and PrintPreallocated |  |
| `print_value` | print_value dispatching on the item type |  |
| `print_number` | print_number with %d, %1.15g and %1.17g |  |
| `print_number_precision` | round trip precision and trailing zero trimming |  |
| `print_nan_inf` | NaN and infinity printed as null |  |
| `print_string` | print_string_ptr and escaping of quotes, backslash and control characters |  |
| `print_utf8` | UTF-8 in printed strings |  |
| `print_array` | print_array |  |
| `print_object` | print_object and key printing |  |
| `print_formatting` | formatted output with tabs and newlines versus unformatted output | yes |
| `print_buffer` | printbuffer with ensure, update_offset and the doubling of the buffer |  |
| `print_buffer_growth` | ensure computing the new size, INT_MAX overflow and realloc failure | yes |
| `print_preallocated_size` | printing into a caller buffer of a given size |  |
| `minify` | cJSON_Minify |  |
| `minify_comments` | removal of single line and multiline comments | yes |
| `minify_strings` | minify leaves string contents untouched |  |
| `custom_allocator_hooks` | cJSON_InitHooks with malloc, free and realloc replacement |  |
| `internal_hooks` | internal_hooks struct and global_hooks |  |
| `public_malloc_free` | cJSON_malloc and cJSON_free exposing the allocator |  |
| `realloc_usage` | using realloc when the default allocator is in use |  |
| `allocation_failure` | handling NULL from malloc and realloc | yes |
| `null_pointer_checks` | functions tolerate NULL arguments and fail safely |  |
| `memory_leak_fix` | a fix for a leak on an error path |  |
| `use_after_free_fix` | a fix for use after free or double free |  |
| `pointer_nulled_after_free` | freed pointers set to NULL |  |
| `buffer_overflow_fix` | a fix for an out of bounds read or write |  |
| `off_by_one_fix` | a fix for an off by one error |  |
| `integer_overflow_guard` | guarding size arithmetic against integer overflow |  |
| `strdup_copy` | cJSON_strdup, strcpy and memcpy based copying |  |
| `overlap_check` | checking for overlapping strings before copying, as in SetValuestring |  |
| `json_pointer_get` | cJSONUtils_GetPointer and get_item_from_pointer |  |
| `json_pointer_encode` | cJSONUtils_FindPointerFromObjectTo and encode_string_as_pointer |  |
| `json_pointer_decode` | decode_pointer_inplace and the ~0 ~1 escapes |  |
| `pointer_array_index` | decode_array_index_from_pointer and the "-" index |  |
| `pointer_case_sensitivity` | case sensitive and insensitive pointer comparison |  |
| `patch_generate` | cJSONUtils_GeneratePatches and create_patches | yes |
| `patch_apply` | cJSONUtils_ApplyPatches and apply_patch |  |
| `patch_add_remove` | patch operations add and remove | yes |
| `patch_replace` | patch operation replace | yes |
| `patch_move_copy` | patch operations move and copy | yes |
| `patch_test_operation` | patch operation test | yes |
| `patch_decode_operation` | decode_patch_operation |  |
| `patch_compose` | compose_patch and cJSONUtils_AddPatchToArray |  |
| `patch_conformance_suite` | the json-patch-tests suite |  |
| `patch_error_handling` | failing or invalid patches and rollback |  |
| `merge_patch_apply` | cJSONUtils_MergePatch | yes |
| `merge_patch_generate` | cJSONUtils_GenerateMergePatch | yes |
| `merge_patch_memory` | merge_patch handling of freed or reused memory |  |
| `sort_object` | cJSONUtils_SortObject and the merge sort of members | yes |
| `sort_list_split` | splitting the list in the merge sort |  |
| `utils_strdup` | cJSONUtils_strdup using the configured allocator |  |
| `utils_header_guards` | include guards and extern "C" in cJSON_Utils.h |  |
| `export_symbols` | CJSON_PUBLIC, CJSON_EXPORT_SYMBOLS, dllexport and visibility |  |
| `calling_convention` | CJSON_CDECL and CJSON_STDCALL on Windows |  |
| `windows_support` | __WINDOWS__ and MSVC specific code |  |
| `isnan_isinf_nan` | fallback definitions of isnan, isinf and NAN |  |
| `compiler_warning_fix` | a fix for a compiler warning (float-equal, implicit fallthrough, Wcomma, unused) |  |
| `old_compiler_workaround` | a workaround for an old or buggy compiler |  |
| `cpp_compatibility` | extern "C" and C++ compilation |  |
| `cast_away_const` | cast_away_const helper |  |
| `static_strlen_macro` | the static_strlen macro and sizeof based string lengths |  |
| `cmake_build` | CMakeLists.txt options and targets |  |
| `cmake_options` | CMake options such as ENABLE_CJSON_TEST, ENABLE_CJSON_UTILS, ENABLE_LOCALES, ENABLE_CJSON_VERSION_SO, ENABLE_TARGET_EXPORT |  |
| `cmake_install` | install and uninstall targets |  |
| `package_config` | cJSONConfig.cmake, libcjson.pc and library_config |  |
| `shared_static_libs` | building cJSON as shared and static library |  |
| `soname_versioning` | SONAME and library version numbers |  |
| `makefile_build` | the plain Makefile build |  |
| `compiler_flags` | warning and optimisation flags |  |
| `meson_support` | Meson documentation and build |  |
| `unity_framework` | the Unity test framework in tests/unity |  |
| `unity_setup` | unity_setup.c and the shared test setup |  |
| `test_registration` | RUN_TEST registration and UNITY_BEGIN/END |  |
| `common_test_header` | tests/common.h helpers |  |
| `test_inputs_files` | tests/inputs files and the expected outputs |  |
| `test_read_file_helper` | reading test files into memory |  |
| `roundtrip_parse_print` | tests that parse and print again and compare the text |  |
| `file_parse_examples` | parse_examples tests with sample JSON files |  |
| `null_termination_test` | test with input that is not null terminated |  |
| `allocation_failure_mock` | tests that replace the allocator to fail on demand |  |
| `null_argument_tests` | tests that pass NULL to many functions |  |
| `readme_examples` | tests built from the README examples |  |
| `legacy_test_programs` | the older test.c and test_utils.c programs |  |
| `fuzzing` | AFL and libFuzzer fuzz targets and inputs |  |
| `fuzz_ossfuzz` | OSS-Fuzz build script |  |
| `valgrind_suppressions` | valgrind.supp and memory checking runs |  |
| `sanitizers` | ENABLE_SANITIZERS, ENABLE_SAFE_STACK and ENABLE_VALGRIND build options |  |
| `ci_workflows` | GitHub Actions, Travis and AppVeyor configuration |  |
| `readme_docs` | README text and examples |  |
| `changelog_docs` | CHANGELOG.md entries |  |
| `security_policy` | SECURITY.md |  |
| `contributors_list` | CONTRIBUTORS.md |  |
| `license_file` | LICENSE |  |
| `code_style` | whitespace, indentation and spelling fixes without behaviour change |  |
| `refactor_simplify` | simplifying code without changing behaviour |  |
| `rename_symbol` | renaming functions, macros or files |  |
| `cve_fix` | a fix for a reported CVE |  |
| `denial_of_service_fix` | a fix for infinite loops or stack exhaustion on hostile input |  |
| `stack_overflow_guard` | limits on recursion depth |  |
| `infinite_loop_fix` | a fix for a loop that never ends |  |
| `error_handling` | returning NULL or false and reporting errors | yes |
| `boundary_values` | empty input, zero, INT_MAX, INT_MIN and the largest sizes |  |
| `string_escaping` | escape and unescape of strings |  |
| `utf8_handling` | UTF-8 encoding and decoding |  |
| `float_formatting` | double to text conversion |  |
| `public_api_change` | a new, changed or removed public function or macro |  |
| `backward_compat` | keeping old behaviour working while adding a new API |  |

## rtdrive: current (87 tags)

| Category | Group | Tag | Description |
|---|---|---|---|
| general | aspects | `argument_validation` | rejecting bad arguments, NULL pointers or values out of range |
| general | aspects | `error_handling` | detecting, reporting and recovering from errors and faults |
| general | aspects | `boundaries_limits` | limits, clamping, saturation, overflow, smallest and largest values |
| general | aspects | `numeric_precision` | rounding, truncation, scaling and number formats |
| general | aspects | `data_transformation` | computing or converting a result from input data |
| general | aspects | `memory_buffers` | buffers, copying, allocation, ownership and freeing |
| general | aspects | `indexing_iteration` | loops, indexes, counts, order of elements and wrap-around |
| general | aspects | `state_lifecycle` | initialisation, reset, start, stop and changes of state |
| general | aspects | `timing` | periods, delays, timeouts and rates |
| general | aspects | `interrupts_callbacks` | interrupt service, status flags, callbacks and events |
| general | aspects | `concurrency_ordering` | shared data, locking and the order of accesses |
| general | aspects | `configuration_options` | settings, modes and options that change behaviour |
| area | fixed_point_math | `add_subtract` | q15_add, q15_sub, q31_add |
| area | fixed_point_math | `multiply` | q15_mul and q31_mul |
| area | fixed_point_math | `divide_sqrt` | q15_div and q15_sqrt |
| area | fixed_point_math | `sign_saturate_clamp` | negate, absolute value, saturation and clamping |
| area | fixed_point_math | `format_conversion` | q15_to_q31, q31_to_q15 and the Q15 constant macro |
| area | fixed_point_math | `sine_cosine` | q15_sin, q15_cos and table interpolation |
| area | motor_math | `frame_transforms` | clarke, park and their inverses |
| area | motor_math | `space_vector_modulation` | duty cycles and sector from a voltage vector |
| area | motor_math | `voltage_vector_limit` | svm_limit and clipping of a too long vector |
| area | controllers_and_filters | `pi_control` | pi_step with proportional and integral gain |
| area | controllers_and_filters | `pi_limits_windup` | pi_set_limits, output clamp and anti-windup |
| area | controllers_and_filters | `setpoint_ramp` | ramp_step limiting the rate of change |
| area | controllers_and_filters | `moving_average` | ma_step |
| area | controllers_and_filters | `lowpass_filter` | lp_step and its state precision |
| area | controllers_and_filters | `biquad_filter` | biquad_step |
| area | interrupts_and_registers | `register_access` | reg_read, reg_write, set, clear, modify, write-1-to-clear |
| area | interrupts_and_registers | `irq_enable_pending` | irq_register, enable, disable and pending flags |
| area | interrupts_and_registers | `irq_dispatch_priority` | irq_dispatch and priorities |
| area | interrupts_and_registers | `irq_locking` | irq_lock and irq_unlock with nesting |
| area | gpio | `gpio_direction_init` | gpio_pin_init and invalid pins |
| area | gpio | `gpio_read_write` | gpio_write, gpio_read and gpio_toggle |
| area | gpio | `gpio_edge_interrupt` | gpio_irq_attach on a rising edge |
| area | pit_timer | `timer_period` | period in ticks or microseconds |
| area | pit_timer | `timer_start_stop` | pit_start and pit_stop |
| area | pit_timer | `timer_interrupt` | timer flag, pit_isr and callback |
| area | pwm | `pwm_init_frequency` | pwm_init and the period |
| area | pwm | `pwm_start_stop_outputs` | start, stop and output enable |
| area | pwm | `pwm_duty_update` | duty cycles, three phases, buffered load, full scale |
| area | pwm | `pwm_timing_modes` | dead time and center aligned mode |
| area | pwm | `pwm_fault_input` | fault interrupt, callback and clearing |
| area | pwm | `pwm_reload_interrupt` | interrupt at every period |
| area | adc | `adc_channels_conversion` | channel selection, start, ready, read |
| area | adc | `adc_hardware_trigger` | hardware triggered conversion |
| area | adc | `adc_interrupt_overrun` | conversion interrupt, callback and lost results |
| area | adc | `adc_averaging_calibration` | result averaging and offset calibration |
| area | dma | `dma_configuration` | dma_config, argument checks, busy channel |
| area | dma | `dma_copy_transfer` | start, stop, memory copy |
| area | dma | `dma_progress` | done and remaining count |
| area | dma | `dma_half_done_events` | half and done interrupts and callback |
| area | dma | `dma_error_event` | error on a bad address |
| area | dma | `dma_circular` | transfers that start again |
| area | sai_audio_output | `sai_clock_format` | sample format and bit clock divider |
| area | sai_audio_output | `sai_transmit` | transmitter enable, sai_write and DMA request |
| area | sai_audio_output | `sai_streaming` | stream start and stop, prefill, refilling halves |
| area | sai_audio_output | `sai_stream_errors` | stopping the stream on a DMA error |
| area | audio_processing | `ring_buffer_put_get` | single samples in FIFO order |
| area | audio_processing | `ring_buffer_bulk` | writing and reading blocks with wrap-around |
| area | audio_processing | `ring_buffer_status` | init, count, space, full, peek and flush |
| area | audio_processing | `audio_gain` | audio_apply_gain |
| area | audio_processing | `audio_fade` | the fader |
| area | audio_processing | `audio_mix` | mixing two signals |
| area | audio_processing | `audio_render` | audio_pipeline_render and underrun |
| area | audio_processing | `audio_mute_equalizer` | mute and equalizer of the pipeline |
| area | motor_control | `motor_start_stop` | motor_init, start, stop and states |
| area | motor_control | `motor_alignment` | rotor alignment before running |
| area | motor_control | `motor_current_loop` | field oriented current loop |
| area | motor_control | `motor_interrupt_wiring` | motor_attach and the loop run from the ADC interrupt |
| area | motor_control | `motor_speed_loop` | speed set point and speed loop |
| area | motor_control | `motor_speed_measurement` | speed from the position counter |
| area | motor_control | `motor_overcurrent` | software over-current trip |
| area | motor_control | `motor_fault_handling` | faults, outputs off, clearing and restart |
| object | fixed_point_math | `numeric_types` | fixed-point, angle and vector types |
| object | controllers_and_filters | `state_structs` | structs that hold the state of a controller, filter, buffer or module |
| object | interrupts_and_registers | `register_definitions` | register layouts, bit masks and interrupt numbers |
| object | dma | `configuration_structs` | structs and enumerations that configure a driver |
| object | audio_processing | `sample_buffers` | audio sample buffers and blocks |
| platform | platform | `cpu_interrupt_controller` | the interrupt controller of the processor |
| platform | platform | `memory_mapped_registers` | hardware registers reached through memory |
| platform | platform | `gpio_hardware` | the pin port peripheral |
| platform | platform | `timer_hardware` | the periodic interrupt timer peripheral |
| platform | platform | `pwm_hardware` | the PWM peripheral and the power stage it drives |
| platform | platform | `adc_hardware` | the analog to digital converter |
| platform | platform | `dma_hardware` | the DMA controller |
| platform | platform | `serial_audio_hardware` | the serial audio interface and codec |
| platform | platform | `peripheral_clocks` | clock frequencies and dividers |

## rtdrive: before the pruning (179 tags, 158 not in the current set)

| Tag | Description | Still in current set |
|---|---|---|
| `q15_type` | the q15_t 16 bit fixed-point type and Q15_MAX, Q15_MIN |  |
| `q31_type` | the q31_t 32 bit fixed-point type and Q31_MAX, Q31_MIN |  |
| `q15_constant_macro` | the Q15(x) macro converting a real constant |  |
| `q15_saturate` | q15_sat and q31_sat clipping to the type range |  |
| `q15_add_sub` | saturating q15_add and q15_sub |  |
| `q15_multiply` | q15_mul including the -1 times -1 case |  |
| `q15_rounding` | rounding to nearest instead of truncating in q15_mul, q31_to_q15 and transforms |  |
| `q15_negate_abs` | q15_neg and q15_abs with saturation of the minimum value |  |
| `q15_divide` | q15_div |  |
| `q15_clamp` | q15_clamp to a lower and upper limit |  |
| `q15_sqrt` | q15_sqrt |  |
| `q31_arithmetic` | q31_add and q31_mul |  |
| `q15_q31_conversion` | q15_to_q31 and q31_to_q15 |  |
| `angle_type` | angle_t 16 bit angle, 65536 per revolution, and ANGLE_DEG |  |
| `sine_table` | table based sine |  |
| `cosine` | q15_cos |  |
| `table_interpolation` | linear interpolation between table points |  |
| `quadrant_mirroring` | using symmetry of the quadrants to reduce the table |  |
| `angle_wraparound` | angles wrapping at 65536 and signed angle differences |  |
| `clarke_transform` | clarke from phase currents to the alpha-beta frame |  |
| `inverse_clarke` | inv_clarke from alpha-beta to three phases |  |
| `park_transform` | park from alpha-beta to the rotating d-q frame |  |
| `inverse_park` | inv_park from d-q to alpha-beta |  |
| `frame_types` | ab_frame_t, dq_frame_t and abc_frame_t |  |
| `svm_duties` | svm_duties space vector duty calculation |  |
| `svm_sector` | svm_sector detection of the 60 degree sector |  |
| `svm_overmodulation` | clipping duties when the vector is too long |  |
| `svm_vector_limit` | svm_limit shortening a voltage vector to a maximum length |  |
| `svm_min_max_search` | min and max search over the three phases in svm_duties |  |
| `pi_controller` | pi_init, pi_step and pi_reset |  |
| `pi_output_limits` | pi_set_limits and the output clamp |  |
| `pi_anti_windup` | integrator anti-windup after saturation |  |
| `pi_gain_above_one` | proportional gains above one |  |
| `setpoint_ramp` | ramp_init and ramp_step limiting the rate of change | yes |
| `moving_average` | ma_filter with MA_LEN samples | yes |
| `lowpass_filter` | first order lp_filter | yes |
| `lowpass_state_precision` | fraction bits kept in the low pass state |  |
| `biquad_filter` | second order biquad_t section | yes |
| `biquad_state_update` | order of the biquad history update |  |
| `filter_dc_gain` | steady state gain of a filter for a constant input |  |
| `register_type` | reg32_t volatile 32 bit register and the BIT macro |  |
| `register_read_write` | reg_read and reg_write |  |
| `register_bit_ops` | reg_set_bits, reg_clear_bits and reg_modify |  |
| `register_w1c` | reg_w1c write-1-to-clear flag acknowledge |  |
| `peripheral_register_maps` | peripheral structs and bit definitions in periph.h |  |
| `status_codes` | rtd_status_t, RTD_OK, RTD_ERR_ARG, RTD_ERR_BUSY, RTD_ERR_RANGE |  |
| `common_types_macros` | types.h helpers such as RTD_ARRAY_LEN |  |
| `irq_register` | irq_register of a handler |  |
| `irq_enable_disable` | irq_enable and irq_disable |  |
| `irq_pending` | irq_set_pending and irq_is_pending |  |
| `irq_dispatch` | irq_dispatch running pending handlers |  |
| `irq_priority` | irq_set_priority and the lowest number served first |  |
| `irq_best_pending` | finding the best pending interrupt in one pass |  |
| `irq_lock` | irq_lock and irq_unlock with nesting |  |
| `irq_reset` | irq_reset restoring the controller state |  |
| `irq_numbers` | irqn_t list of interrupt sources |  |
| `isr_handler` | an interrupt service routine such as gpio_isr, pit_isr, adc_isr, dma0_isr |  |
| `isr_flag_acknowledge` | clearing peripheral flags in an ISR |  |
| `isr_callback` | a user callback invoked from an ISR |  |
| `gpio_pin_init` | gpio_pin_init and pin direction |  |
| `gpio_write_read` | gpio_write and gpio_read |  |
| `gpio_toggle` | gpio_toggle |  |
| `gpio_invalid_pin` | rejecting a pin number out of range |  |
| `gpio_edge_interrupt` | rising edge interrupt with gpio_irq_attach | yes |
| `pit_period_ticks` | pit_set_period_ticks reload value |  |
| `pit_period_us` | pit_set_period_us converting microseconds with the clock |  |
| `pit_slow_clock_math` | 64 bit period arithmetic for slow clocks |  |
| `pit_start_stop` | pit_start and pit_stop |  |
| `pit_interrupt` | pit_isr and the timer flag |  |
| `pit_callback` | per channel callback |  |
| `pit_reload_off_by_one` | the reload value being one less than the period |  |
| `pwm_init` | pwm_init with clock and pwm frequency |  |
| `pwm_start_stop` | pwm_start, pwm_stop and pwm_output_enable |  |
| `pwm_duty` | pwm_set_duty for one phase |  |
| `pwm_three_phase` | pwm_set_duties updating three phases together |  |
| `pwm_buffered_update` | duty values loaded at the next period with LDOK |  |
| `pwm_full_scale_duty` | duty of full scale meaning fully on |  |
| `pwm_deadtime` | pwm_set_deadtime_ns and rounding up |  |
| `pwm_center_aligned` | pwm_set_center_aligned mode |  |
| `pwm_fault_input` | pwm_fault_isr, fault callback and pwm_clear_fault | yes |
| `pwm_reload_interrupt` | pwm_reload_isr every period | yes |
| `adc_channel_select` | adc_select with a channel mask |  |
| `adc_software_trigger` | adc_start and software triggered conversion |  |
| `adc_hardware_trigger` | adc_enable_hw_trigger | yes |
| `adc_conversion_interrupt` | adc_isr and adc_set_callback |  |
| `adc_averaging` | adc_set_averaging |  |
| `adc_calibration` | adc_calibrate offset correction and timeout |  |
| `adc_overrun` | adc_overruns counting lost results |  |
| `adc_ready_read` | adc_ready and adc_read |  |
| `adc_flag_ack` | acknowledging all ADC flags at once |  |
| `dma_config` | dma_config and its argument checks |  |
| `dma_start_stop` | dma_start, dma_stop and dma_done |  |
| `dma_memory_copy` | a memory to memory transfer |  |
| `dma_completion_interrupt` | dma0_isr and dma1_isr with the done event |  |
| `dma_half_transfer` | half transfer interrupt |  |
| `dma_circular` | circular transfers that restart | yes |
| `dma_error` | error event for a bad address |  |
| `dma_event_derivation` | deriving the event from the loop counter |  |
| `dma_remaining` | dma_remaining count query |  |
| `dma_reconfig_busy` | refusing to reconfigure a running channel |  |
| `dma_callback` | dma_set_callback |  |
| `sai_format` | sai_set_format and bit clock divider |  |
| `sai_divider_rounding` | choosing the nearest or rounding up the divider |  |
| `sai_enable` | sai_enable and sai_write transmit register |  |
| `sai_dma_request` | sai_enable_dma_request |  |
| `sai_stream` | sai_start_stream and sai_stop_stream with circular DMA |  |
| `sai_prefill` | prefilling both halves before starting |  |
| `sai_fill_callback` | the fill callback that refills one half |  |
| `sai_stream_error_stop` | stopping the stream on a DMA error |  |
| `ringbuffer_init` | rb_init and size checks |  |
| `ringbuffer_put_get` | rb_put and rb_get FIFO order |  |
| `ringbuffer_bulk` | rb_write and rb_read with wrap around |  |
| `ringbuffer_peek_flush` | rb_peek and rb_flush |  |
| `ringbuffer_count_space` | rb_count and rb_space |  |
| `ringbuffer_free_running_index` | free running indices and full buffer detection |  |
| `audio_gain` | audio_apply_gain and the Q14 unity gain | yes |
| `audio_gain_format` | AUDIO_GAIN_UNITY and the shift after the Q14 change |  |
| `audio_fader` | audio_fader click free level change |  |
| `audio_mix` | audio_mix with saturation | yes |
| `audio_pipeline` | audio_pipeline_init and audio_pipeline_render |  |
| `audio_underrun` | an empty input buffer rendering silence |  |
| `audio_mute` | muting during playback |  |
| `audio_equalizer` | biquad equalizer stage in the pipeline |  |
| `motor_state_machine` | motor states idle, align, run and fault |  |
| `motor_start_stop` | motor_start and motor_stop | yes |
| `motor_alignment` | rotor alignment before running | yes |
| `motor_current_loop` | field oriented current loop with Clarke, Park and PI | yes |
| `motor_adc_interrupt_loop` | current loop running from the ADC interrupt |  |
| `motor_speed_loop` | motor_speed_loop with ramp and PI | yes |
| `motor_speed_measurement` | speed from the position counter with wrap | yes |
| `motor_set_speed` | motor_set_speed |  |
| `motor_pwm_fault` | handling a PWM fault |  |
| `motor_fault_clear` | motor_fault and motor_clear_fault restart |  |
| `motor_overcurrent` | software over-current trip | yes |
| `motor_voltage_limit` | limiting the voltage vector before modulation |  |
| `motor_output_disable` | disabling outputs on faults |  |
| `motor_attach` | motor_attach registering the interrupts |  |
| `mock_hw_reset` | mock_reset |  |
| `mock_gpio` | mock_gpio_drive_input |  |
| `mock_pit` | mock_pit_advance |  |
| `mock_pwm` | mock_pwm_period and mock_pwm_trip_fault |  |
| `mock_adc` | mock_adc_set_input, mock_adc_convert and mock_adc_trigger |  |
| `mock_dma` | mock_dma_request |  |
| `mock_sai` | mock_sai_tick, mock_sai_captured and mock_sai_sample |  |
| `mock_plant_model` | the motor model with mock_plant_step, speed, angle and load |  |
| `mock_encoder` | the encoder position behind the plant |  |
| `test_framework` | rtd_test with T_RUN, T_ASSERT, T_EQ and T_NEAR |  |
| `unit_test` | tests under test/unit with no hardware |  |
| `driver_test` | tests under test/driver against the register mock |  |
| `integration_test` | tests under test/integration combining modules |  |
| `system_test` | closed loop tests under test/system |  |
| `closed_loop_simulation` | tests running controller and plant together |  |
| `tolerance_check` | T_NEAR comparisons within a tolerance |  |
| `round_trip_test` | a transform and its inverse return the input |  |
| `makefile_build` | the host Makefile and gcc flags |  |
| `test_runner_build` | building each test file into its own executable |  |
| `readme_docs` | README, layout and interrupt notes |  |
| `docs_only_change` | a change touching only documentation |  |
| `fixed_point_math` | any fixed-point arithmetic |  |
| `saturation` | saturating instead of wrapping on overflow |  |
| `overflow_handling` | integer overflow in intermediate values |  |
| `boundary_values` | zero, maximum, minimum and one-off limits |  |
| `argument_validation` | rejecting bad arguments with RTD_ERR_ARG or RTD_ERR_RANGE | yes |
| `error_handling` | status returns, error events and faults | yes |
| `register_access` | reading and writing hardware registers | yes |
| `interrupt_handling` | any code running in or around interrupts |  |
| `timing` | periods, clocks, dividers and tick counts | yes |
| `off_by_one_fix` | a fix for an off by one error |  |
| `wrong_sign_or_order_fix` | a fix for swapped, inverted or mirrored values |  |
| `bugfix_revert` | a change that restores earlier behaviour |  |
| `refactor_simplify` | simplifying code without changing behaviour |  |
| `precision_rounding` | rounding and precision of calculations |  |
| `state_machine` | state transitions and guards |  |
| `callbacks` | function pointers registered by the user |  |
| `circular_buffer` | wrap around indices |  |
| `concurrency_isr_main` | data shared between interrupt and main code |  |
| `safety_fault_handling` | detecting a fault and switching outputs off |  |
| `real_time_control` | control loops with a fixed sample period |  |
| `mock_hardware` | testing against simulated registers |  |
