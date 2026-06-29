# LAB_NOTES.md

## Case expectation gotchas (2026-06-29)

Initial case expectations in `generate_cases.py` had 4 mismatches vs actual Python `json.loads` behavior:

1. **c20_control_char_strict_false** – JSON text is a literal unescaped control character `"\x01"`. Initially marked `valid=True` with `strictness_obs="strict_false_accepts"`. Reality: `json.loads` with default `strict=True` rejects this (correctly – invalid JSON per RFC 8259). Fixed: marked `valid=False`, `error_class="JSONDecodeError"`. The `json_loads_strict_false_demo` method still demonstrates that `strict=False` would accept it.

2. **c21_bom_caveat** – JSON text is `"\ufeff{\"a\":1}"` (UTF-8 BOM prefix). Initially marked `valid=True`, `strictness_obs="bom_accepted"`. Reality: Python `json.loads` rejects the BOM at the start of the string with `JSONDecodeError`. Fixed: marked `valid=False`, `error_class="JSONDecodeError"`, `error_reason="bom_not_allowed"`, `strictness_obs="bom_rejected"`.

3. **c35_nan_infinity** – JSON text is `"NaN"`. Initially marked `valid=False`, `error_class="JSONDecodeError"`, `error_reason="nan_not_json"`. Reality: Python `json.loads` **accepts NaN/Infinity by default** – that's the interoperability footgun discussed in the HN thread. Fixed: marked `valid=True`, `parsed_type="float"`, `numeric_obs="nan_accepted_default"`.

4. **c36_parse_constant_reject** – JSON text is `"NaN"` (same as c35). Initially marked `valid=False`, `error_class="ValueError"`, `error_reason="parse_constant_reject"`. Reality: baseline `json.loads` accepts NaN. The `parse_constant_reject_nonfinite_demo` method DOES reject NaN when `parse_constant` is set, but baseline parsers accept it. Fixed: marked `valid=True` in case metadata, with `numeric_obs="nonfinite_rejected_with_parse_constant"`. The method-level scoring in `run_lab.py` treats rejection as correct for this case.

**Lesson:** Always run the baseline parser against all cases and verify pass/fail counts match expectations BEFORE writing README/RESULTS. Case metadata should match actual stdlib behavior, not spec-ideal behavior. The footgun (NaN accepted by default) is documented in the case `numeric_obs` field, not by marking the case invalid.

After fixing `generate_cases.py`: all 15 stdlib methods score 55/55 correct, naive regex 31/55 (24 expected failures). Results are reproducible via fresh clone.
