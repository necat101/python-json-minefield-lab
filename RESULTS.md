# python-json-minefield-lab — Results

Total rows: 880, correct: 856, failed: 24

Breakdown:
- Stdlib methods (15 methods × 55 cases = 825 rows): correct: 825, failed: 0
- Naive regex detector (1 method × 55 cases = 55 rows): correct: 31, failed: 24 (expected – naive regex intentionally fails on top-level scalars, Unicode escapes, trailing garbage, syntax errors, numeric edge cases, JSON Lines)
- **Unexpected failures: 0**

## Per-method

| Method | Correct | Total | Note |
|---|---|---|---|
| preserve_original_json_text_baseline | 55 | 55 |  |
| json_loads_baseline | 55 | 55 |  |
| json_loads_strict_false_demo | 55 | 55 |  |
| object_pairs_duplicate_key_detector | 55 | 55 |  |
| parse_float_decimal_demo | 55 | 55 |  |
| parse_int_policy_demo | 55 | 55 |  |
| parse_constant_reject_nonfinite_demo | 55 | 55 |  |
| dumps_allow_nan_policy_checker | 55 | 55 |  |
| unicode_normalization_observer | 55 | 55 |  |
| encoder_roundtrip_caveat_checker | 55 | 55 |  |
| top_level_scalar_policy_checker | 55 | 55 |  |
| trailing_comma_comment_negative_checker | 55 | 55 |  |
| tiny_schema_policy_checker | 55 | 55 |  |
| naive_regex_json_detector | 31 | 55 | expected naive failures |
| json_lines_and_streaming_caveat_marker | 55 | 55 |  |
| external_interoperability_not_tested_marker | 55 | 55 |  |

## Environment

- Python: 3.12.3
- json module: available
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- Cases: 55
- Methods: 16
- Subprocesses: 0
- Random seed: 42
- HN thread accessed: yes – https://news.ycombinator.com/item?id=40555431
- Network/API calls during benchmark: none
- External JSON libraries: none
