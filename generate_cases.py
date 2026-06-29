#!/usr/bin/env python3
"""Generate deterministic JSON parsing footgun cases."""
import json, hashlib

random_seed = 42

CASES = []

def add(case_id, category, fake_record, json_text, context,
        valid=True, parsed_type=None, parsed_value_obs=None,
        duplicate_key_obs=None, numeric_obs=None, unicode_obs=None,
        strictness_obs=None, encoder_obs=None, schema_obs=None,
        interoperability="not tested",
        error_class=None, error_reason=None, naive_should_fail=False):
    CASES.append({
        "case_id": case_id,
        "category": category,
        "fake_record": fake_record,
        "json_text": json_text,
        "context": context,
        "valid": valid,
        "parsed_type": parsed_type,
        "parsed_value_obs": parsed_value_obs,
        "duplicate_key_obs": duplicate_key_obs,
        "numeric_obs": numeric_obs,
        "unicode_obs": unicode_obs,
        "strictness_obs": strictness_obs,
        "encoder_obs": encoder_obs,
        "schema_obs": schema_obs,
        "interoperability": interoperability,
        "error_class": error_class,
        "error_reason": error_reason,
        "naive_should_fail": naive_should_fail,
    })

# Valid basics
add("c01_minimal_object", "valid_json", "example_user", '{"a":1}', "valid_json",
    parsed_type="dict", parsed_value_obs='{"a":1}')
add("c02_minimal_array", "valid_json", "test_order", '[1,2,3]', "valid_json",
    parsed_type="list", parsed_value_obs="[1,2,3]")
add("c03_top_level_string", "top_level_scalar", "example_note", '"hello"', "top_level_scalar",
    parsed_type="str", parsed_value_obs="hello")
add("c04_top_level_number", "top_level_scalar", "sample_metric", "42", "top_level_scalar",
    parsed_type="int", parsed_value_obs="42")
add("c05_top_level_true", "top_level_scalar", "demo_config", "true", "top_level_scalar",
    parsed_type="bool", parsed_value_obs="true")
add("c06_top_level_false", "top_level_scalar", "demo_config", "false", "top_level_scalar",
    parsed_type="bool", parsed_value_obs="false")
add("c07_top_level_null", "top_level_scalar", "synthetic_profile", "null", "top_level_scalar",
    parsed_type="NoneType", parsed_value_obs="null")

# Nested
add("c08_nested_object", "nested_structure", "toy_invoice", '{"outer":{"inner":"x"}}', "nested_structure",
    parsed_type="dict", parsed_value_obs="nested")
add("c09_nested_array", "nested_structure", "fictional_event", '[[[1]]]', "nested_structure",
    parsed_type="list", parsed_value_obs="nested")
add("c10_deep_nested", "nested_structure", "test_order", '['*20 + '0' + ']'*20, "nested_structure",
    parsed_type="list", parsed_value_obs="deep_20")

# Duplicate keys
add("c11_duplicate_keys_last_wins", "duplicate_key_caveat", "example_user", '{"k":1,"k":2}', "duplicate_key_caveat",
    parsed_type="dict", duplicate_key_obs="last_wins_2", parsed_value_obs='{"k":2}')
add("c12_duplicate_keys_detect", "duplicate_key_caveat", "example_user", '{"k":1,"k":2}', "duplicate_key_caveat",
    parsed_type="list_pairs", duplicate_key_obs="detected_duplicate", parsed_value_obs="pairs_preserved")
add("c13_duplicate_visually_similar", "duplicate_key_caveat", "synthetic_profile", '{"k":1,"k\u0020":2}', "duplicate_key_caveat",
    parsed_type="dict", duplicate_key_obs="binary_different_keys", parsed_value_obs="two_keys")

# Unicode
add("c14_unicode_nfc_nfd", "unicode_caveat", "example_user", r'{"caf\u00e9":1,"cafe\u0301":2}', "unicode_caveat",
    parsed_type="dict", unicode_obs="nfc_nfd_binary_different", parsed_value_obs="two_keys")
add("c15_unicode_escape", "unicode_caveat", "example_note", r'"caf\u00e9"', "unicode_caveat",
    parsed_type="str", unicode_obs="escaped_decoded", parsed_value_obs="café")
add("c16_utf8_non_ascii", "unicode_caveat", "example_note", '"café 🐱"', "unicode_caveat",
    parsed_type="str", unicode_obs="utf8_ok", parsed_value_obs="café 🐱")
add("c17_emoji_string", "unicode_caveat", "example_note", '"🙂🚀🐱"', "unicode_caveat",
    parsed_type="str", unicode_obs="emoji_ok", parsed_value_obs="emoji")
add("c18_lone_surrogate", "unicode_caveat", "example_note", r'"\ud800"', "unicode_caveat",
    valid=True, parsed_type="str", unicode_obs="lone_surrogate_accepted", parsed_value_obs="surrogate")

# Control / strictness
add("c19_control_char_invalid", "strictness_caveat", "example_note", '"\x01"', "strictness_caveat",
    valid=False, error_class="JSONDecodeError", error_reason="unescaped_control_char", strictness_obs="reject")
add("c20_control_char_strict_false", "strictness_caveat", "example_note", '"\x01"', "strictness_caveat",
    valid=False, error_class="JSONDecodeError", error_reason="unescaped_control_char", strictness_obs="strict_false_accepts", parsed_type="str")
add("c21_bom_caveat", "encoding_caveat", "demo_config", '\ufeff{"a":1}', "encoding_caveat",
    valid=False, error_class="JSONDecodeError", error_reason="bom_not_allowed", strictness_obs="bom_rejected", parsed_type="dict")
add("c22_trailing_whitespace", "valid_json", "demo_config", '{"a":1}   \n\t ', "valid_json",
    parsed_type="dict", parsed_value_obs="whitespace_ok")
add("c23_trailing_garbage", "invalid_json", "demo_config", '{"a":1} xxx', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="trailing_garbage", strictness_obs="reject")

# Syntax negatives
add("c24_trailing_comma", "invalid_json", "demo_config", '{"a":1,}', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="trailing_comma", strictness_obs="reject", naive_should_fail=True)
add("c25_js_comment", "invalid_json", "demo_config", '{/*x*/"a":1}', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="comment_not_json", strictness_obs="reject", naive_should_fail=True)
add("c26_single_quote", "invalid_json", "demo_config", "{'a':1}", "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="single_quoted_string", strictness_obs="reject", naive_should_fail=True)
add("c27_unquoted_key", "invalid_json", "demo_config", '{a:1}', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="unquoted_key", strictness_obs="reject", naive_should_fail=True)
add("c28_leading_zero", "invalid_json", "sample_metric", '01', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="leading_zero", strictness_obs="reject", naive_should_fail=True)

# Numbers
add("c29_huge_integer", "numeric_caveat", "sample_metric", "123456789012345678901234567890", "numeric_caveat",
    parsed_type="int", numeric_obs="huge_int_parsed", parsed_value_obs="big_int")
add("c30_huge_int_policy", "numeric_caveat", "sample_metric", "1" + "0"*1000, "numeric_caveat",
    parsed_type="int", numeric_obs="huge_int_policy_caveat", parsed_value_obs="very_big")
add("c31_decimal_parse_float", "numeric_caveat", "toy_invoice", "0.1", "numeric_caveat",
    parsed_type="Decimal", numeric_obs="decimal_parse_float", parsed_value_obs="0.1_exact")
add("c32_float_precision", "numeric_caveat", "toy_invoice", "0.1", "numeric_caveat",
    parsed_type="float", numeric_obs="float_precision_caveat", parsed_value_obs="0.10000000000000000555")
add("c33_exponent", "numeric_caveat", "sample_metric", "1.5e-10", "numeric_caveat",
    parsed_type="float", numeric_obs="exponent_ok", parsed_value_obs="1.5e-10")
add("c34_negative_zero", "numeric_caveat", "sample_metric", "-0.0", "numeric_caveat",
    parsed_type="float", numeric_obs="negative_zero", parsed_value_obs="-0.0")
add("c35_nan_infinity", "numeric_caveat", "sample_metric", "NaN", "numeric_caveat",
    valid=True, parsed_type="float", numeric_obs="nan_accepted_default", parsed_value_obs="nan")
add("c36_parse_constant_reject", "numeric_caveat", "sample_metric", "NaN", "numeric_caveat",
    valid=True, parsed_type="float", numeric_obs="nonfinite_rejected_with_parse_constant", parsed_value_obs="nan")
add("c37_dumps_allow_nan_true", "serialization_caveat", "sample_metric", "DUMPS_TEST_NAN", "serialization_caveat",
    valid=True, encoder_obs="allow_nan_true_default", numeric_obs="nan_infinity")
add("c38_dumps_allow_nan_false", "serialization_caveat", "sample_metric", "DUMPS_TEST_NAN", "serialization_caveat",
    valid=True, encoder_obs="allow_nan_false_strict", numeric_obs="nan_infinity")

# Encoder quirks
add("c39_non_string_key", "serialization_caveat", "example_user", "DUMPS_NON_STRING_KEY", "serialization_caveat",
    valid=True, encoder_obs="non_string_key_dump", parsed_type="dict")
add("c40_sort_keys", "serialization_caveat", "example_user", "DUMPS_SORT_KEYS", "serialization_caveat",
    valid=True, encoder_obs="sort_keys_ordering", parsed_type="dict")
add("c41_ensure_ascii_true", "serialization_caveat", "example_note", "DUMPS_ENSURE_ASCII", "serialization_caveat",
    valid=True, encoder_obs="ensure_ascii_true", unicode_obs="ascii_escaped")
add("c42_ensure_ascii_false", "serialization_caveat", "example_note", "DUMPS_ENSURE_ASCII", "serialization_caveat",
    valid=True, encoder_obs="ensure_ascii_false", unicode_obs="utf8_preserved")
add("c43_compact_separators", "serialization_caveat", "example_user", "DUMPS_COMPACT", "serialization_caveat",
    valid=True, encoder_obs="compact_separators", parsed_type="dict")
add("c44_datetime_negative", "serialization_caveat", "fictional_event", "DUMPS_DATETIME", "serialization_caveat",
    valid=False, error_class="TypeError", error_reason="datetime_not_serializable", encoder_obs="datetime_negative")
add("c45_bytes_negative", "serialization_caveat", "example_note", "DUMPS_BYTES", "serialization_caveat",
    valid=False, error_class="TypeError", error_reason="bytes_not_serializable", encoder_obs="bytes_negative")
add("c46_circular_reference", "serialization_caveat", "example_user", "DUMPS_CIRCULAR", "serialization_caveat",
    valid=False, error_class="ValueError", error_reason="circular_reference", encoder_obs="circular_caveat")

# JSON Lines / schema / interoperability
add("c47_json_lines", "json_lines_caveat", "demo_config", '{"a":1}\n{"b":2}\n', "json_lines_caveat",
    valid=False, error_class="JSONDecodeError", error_reason="json_lines_not_json", strictness_obs="reject", naive_should_fail=True)
add("c48_schema_missing_key", "schema_caveat", "test_order", '{"id":5}', "schema_caveat",
    valid=True, parsed_type="dict", schema_obs="missing_required_key", parsed_value_obs="schema_fail")
add("c49_schema_type_mismatch", "schema_caveat", "test_order", '{"id":"five"}', "schema_caveat",
    valid=True, parsed_type="dict", schema_obs="type_mismatch", parsed_value_obs="schema_fail")
add("c50_unknown_extra_key", "schema_caveat", "test_order", '{"id":5,"extra":"x"}', "schema_caveat",
    valid=True, parsed_type="dict", schema_obs="unknown_extra_key", parsed_value_obs="schema_warn")
add("c51_semantic_validation_not_tested", "schema_caveat", "toy_invoice", '{"price": -5}', "schema_caveat",
    valid=True, parsed_type="dict", schema_obs="semantic_validation_not_tested", parsed_value_obs="parsed_but_semantically_invalid")
add("c52_cross_language_not_tested", "interoperability_not_tested", "example_user", '{"a":1}', "interoperability_not_tested",
    valid=True, parsed_type="dict", parsed_value_obs="cross_language_not_tested")

# Naive footgun cases
add("c53_naive_regex_false_positive", "invalid_json", "demo_config", '{a:1,}', "invalid_json",
    valid=False, error_class="JSONDecodeError", error_reason="unquoted_key_trailing_comma", strictness_obs="reject", naive_should_fail=True)
add("c54_naive_regex_nested_escape", "valid_json", "example_note", r'{"msg":"he said \"hi\""}', "valid_json",
    parsed_type="dict", parsed_value_obs="nested_escaped", naive_should_fail=True)
add("c55_deep_nesting_caveat", "nested_structure", "test_order", '['*300 + '0' + ']'*300, "nested_structure",
    valid=True, parsed_type="list", parsed_value_obs="deep_300", strictness_obs="nesting_depth_caveat")

with open("cases.json","w") as f:
    json.dump(CASES, f, indent=2)
print(f"Wrote {len(CASES)} cases to cases.json")
