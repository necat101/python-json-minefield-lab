# VERIFY.md — Fresh-clone verification

```console
$ git clone https://github.com/necat101/python-json-minefield-lab.git verify_clone
Cloning into 'verify_clone'...
$ cd verify_clone
$ python3 -m py_compile generate_cases.py run_lab.py
$ python3 generate_cases.py
Wrote 55 cases to cases.json
$ python3 run_lab.py
Total rows: 880, correct: 856, failed: 24
preserve_original_json_text_baseline: 55/55 correct
json_loads_baseline: 55/55 correct
json_loads_strict_false_demo: 55/55 correct
object_pairs_duplicate_key_detector: 55/55 correct
parse_float_decimal_demo: 55/55 correct
parse_int_policy_demo: 55/55 correct
parse_constant_reject_nonfinite_demo: 55/55 correct
dumps_allow_nan_policy_checker: 55/55 correct
unicode_normalization_observer: 55/55 correct
encoder_roundtrip_caveat_checker: 55/55 correct
top_level_scalar_policy_checker: 55/55 correct
trailing_comma_comment_negative_checker: 55/55 correct
tiny_schema_policy_checker: 55/55 correct
naive_regex_json_detector: 31/55 correct
json_lines_and_streaming_caveat_marker: 55/55 correct
external_interoperability_not_tested_marker: 55/55 correct
Wrote RESULTS.md, results_rows.json/csv
```

Environment:
- Python: 3.12.3
- Platform: Linux-6.14.0-1011-aws-x86_64-with-glibc2.39
- json module: available (stdlib)
- Cases: 55
- Methods: 16
- Subprocesses: 0
- Random seed: 42
- HN thread accessed: yes – https://news.ycombinator.com/item?id=40555431
- Network/API calls during benchmark: none
- External JSON libraries: none

The naive regex detector failing 24/55 cases is expected – it incorrectly rejects top-level scalars, Unicode escapes, valid numbers, and accepts trailing garbage / syntax errors.
```
