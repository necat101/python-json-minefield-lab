# python-json-minefield-lab

A tiny, reproducible, local correctness and safety lab about Python stdlib `json` behavior and JSON parsing footguns. Inspired by the Hacker News discussion on "Parsing JSON Is a Minefield (2018)".

**Repo:** https://github.com/necat101/python-json-minefield-lab

## Hacker News thread access

The HN thread at https://news.ycombinator.com/item?id=40555431 was accessed via the Hacker News Firebase API CLI **before** writing this README. The sentiment summary below reflects the actual HN discussion, not just the linked article title.

Evidence artifact: `hn_thread_evidence.md` (includes raw API dump at `hn_40555431.json`).

Related older threads mentioned in the discussion:
- Oct 2021 (173 comments): https://news.ycombinator.com/item?id=28826600
- Aug 2019 (178 comments): https://news.ycombinator.com/item?id=20724672
- April 2018 (246 comments): https://news.ycombinator.com/item?id=16897061
- Dec 2016: https://news.ycombinator.com/item?id=12796556

The sentiment summary below is based on the **May 2024 thread (id 40555431, 58 comments)**. Older threads are noted as related context only.

## What Hacker News users were actually debating

**Numbers are a major footgun.** Multiple commenters discussed JSON number precision, huge integers, NaN/Infinity handling, and binary64 assumptions. One commenter demonstrated `jq` coercing `1.4e99999999999999` to `1.7976931348623157e+308`. Others pointed out that JSON numbers are "just certain strings" per json.org / ECMA-404, which says "JSON is agnostic about the semantics of numbers", while RFC 7159 recommends binary64 for interoperability. Python's `json` module accepting NaN/Infinity by default came up as an interoperability hazard.

**Duplicate keys and Unicode normalization matter, even if many apps never hit them.** The linked article (seriot.ch, testing many JSON parsers) found parsers disagreeing on duplicate keys, Unicode escapes, surrogate pairs, control characters, BOMs, etc. HN commenters acknowledged these edge cases exist but disagreed on how much they matter in practice.

**"Don't do dangerous things" vs "these are real hazards".** One camp argued the minefield is avoidable: use your stdlib to emit JSON, don't hand-modify JSON with string functions, assume any number is no better than float64, base64 your binary data, and you'll never worry. Others argued the article showed real parser/interoperability hazards that matter especially for security systems – though at worst causing DoS from rejection disagreements, not arbitrary code execution.

**JSON as configuration vs JSON as serialization.** A major thread debated whether JSON primitives (numbers, booleans, null) are helpful or redundant. Some argued configs should be strings-only – "your program and its embedded types ARE the schema" – and that JSON's primitive types only lead to issues, especially for prices/money. Others countered that configuration is a tiny subset of serialization, that different languages interpret strings differently, that "stringly typed" configs just push type ambiguity downstream, and that JSON numbers are well-defined unlike ad-hoc string-to-bool parsing (`true`, `yes`, `y`, `1`, uppercase/lowercase variants). The schema-validation debate tied into this: you can't build a generic schema validator that accepts exactly the valid configs for some program anyway, so some argued to just provide hierarchical structure and let the application define grammar/semantics.

**Comments and trailing commas.** Many commenters wished JSON supported comments and optional trailing commas for configuration use, calling their absence "totally against the 'human-readable' goal". But commenters agreed: they are not JSON, period.

**Datetimes, custom types, "stringly typed" configs.** Commenters repeatedly wished JSON supported datetimes natively. Custom type annotations, semantic tags, and richer primitive types came up – leading to CBOR mentions (IETF RFC 8949, "features are almost one-to-one with JSON, except more size-efficient, integers/floats separate, semantic tags") and immediate pushback that "CBOR has own separate set of dragons" with multitude of tags and no strict rules.

**CBOR / protobuf / XML / YAML alternatives were mentioned without becoming the point.** CBOR, protobuf ("at that point just use protobuf"), and XML comparisons appeared throughout. XML was called both "indeed better" and "absolutely wasn't – the XML data model is so mismatched with programming language object structures". These alternatives were discussed but are explicitly out of scope for this lab.

**Python stdlib json is useful but not a cross-language proof.** Commenters noted modern languages including JSON facilities automatically (Swift Codable, Kotlin/Java Moshi) makes JSON compelling enough to overlook its warts. But no one claimed any single implementation proves cross-language interoperability.

## What this lab actually tests

55 deterministic synthetic JSON cases covering:

- minimal object/array, top-level scalars (string, number, true/false/null)
- nested objects/arrays, deep nesting caveat
- duplicate keys (last-wins, pairs_hook detection, visually similar keys)
- Unicode: NFC/NFD normalization caveat, escaped Unicode, UTF-8, emoji, lone surrogate
- strictness: unescaped control characters, strict=False, BOM, trailing whitespace/garbage
- syntax negatives: trailing comma, JS comments, single quotes, unquoted keys, leading zero
- numbers: huge integers, decimal parse_float, float precision caveat, exponent, negative zero, NaN/Infinity parse_constant rejection, dumps allow_nan policy
- encoder quirks: non-string keys, sort_keys, ensure_ascii, compact separators, datetime/bytes rejection, circular references
- JSON Lines (not plain JSON), tiny schema policy (missing keys, type mismatch, extra keys, semantic validation NOT_TESTED)
- cross-language interoperability NOT_TESTED marker
- naive regex detector (intentionally fails)

16 methods, all Python stdlib only (`json`, `decimal`, `unicodedata`, `re`, `pathlib`, `tempfile`, etc.):

1. `preserve_original_json_text_baseline`
2. `json_loads_baseline`
3. `json_loads_strict_false_demo`
4. `object_pairs_duplicate_key_detector`
5. `parse_float_decimal_demo`
6. `parse_int_policy_demo`
7. `parse_constant_reject_nonfinite_demo`
8. `dumps_allow_nan_policy_checker`
9. `unicode_normalization_observer`
10. `encoder_roundtrip_caveat_checker`
11. `top_level_scalar_policy_checker`
12. `trailing_comma_comment_negative_checker`
13. `tiny_schema_policy_checker`
14. `naive_regex_json_detector`
15. `json_lines_and_streaming_caveat_marker`
16. `external_interoperability_not_tested_marker`

## Results

```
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
naive_regex_json_detector: 31/55 correct  ← expected failures
json_lines_and_streaming_caveat_marker: 55/55 correct
external_interoperability_not_tested_marker: 55/55 correct
```

The naive regex detector fails 24/55 cases – top-level scalars, Unicode escapes, trailing garbage, syntax errors, numeric edge cases, JSON Lines – exactly as expected.

## Scope and safety

This is a **toy local lab**, NOT a production parser, security scanner, API gateway, schema validator, data-loss detector, or cross-language interoperability proof.

- Synthetic data only: `example_user`, `test_order`, `fictional_event`, `toy_invoice`, `demo_config`, `sample_metric`, `synthetic_profile`, `example_note`
- No real API responses, customer records, logs, credentials, JWTs, package metadata, or scraped examples
- No external JSON libraries: no orjson, ujson, simplejson, rapidjson, simdjson
- No schema validators: no jsonschema, pydantic, marshmallow
- No alternative formats: no cbor2, protobuf, msgpack, yaml
- No data science: no pandas, numpy, scipy
- No test frameworks: no pytest, hypothesis
- No network: no requests, curl, web APIs, downloading JSONTestSuite
- No external runtimes: no jq, node, Rust, Go
- Python stdlib only

**Do not claim this lab proves a real service is secure, interoperable, standards-compliant, lossless, schema-valid, or production-ready.**

The lab distinguishes carefully between:
- what HN commenters discussed
- what the seriot.ch article tested across many parsers
- what RFC 8259 / ECMA-404 says
- what Python's stdlib `json` module exposes
- what this toy lab can actually prove

Parsing JSON is not the same as validating application semantics. Duplicate keys can be silently collapsed unless you preserve pairs. Numbers can lose precision unless you choose a policy. Python accepts NaN/Infinity by default – that's an interoperability footgun, use `parse_constant` to reject. Encoders and decoders have strictness knobs. Top-level scalars are valid JSON today. Comments and trailing commas are NOT JSON. Unicode escapes, surrogate pairs, normalization, BOMs, and control characters need explicit handling.

## Running the lab

```bash
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
python3 run_lab.py
```

Outputs:
- `RESULTS.md` – summary tables
- `results_rows.json` / `results_rows.csv` – per-case/per-method artifact
- `VERIFY.md` – fresh-clone verification transcript

Python 3.12+, stdlib only, zero external dependencies, zero network calls, zero subprocesses.

## References

- HN thread: https://news.ycombinator.com/item?id=40555431
- Article: https://seriot.ch/projects/parsing_json.html
- RFC 8259: https://www.rfc-editor.org/rfc/rfc8259
- ECMA-404: https://ecma-international.org/publications-and-standards/standards/ecma-404/
- Python json docs: https://docs.python.org/3/library/json.html
