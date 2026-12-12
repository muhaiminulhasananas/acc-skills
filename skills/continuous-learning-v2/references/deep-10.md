# continuous-learning-v2 — detailed reference 10

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_empty_content_no_error

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_empty_content_no_error** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_empty_content_no_error`, `parse_instinct_file`, `test_parse_no_id_skipped`, `test_parse_confidence_is_float` must keep their documented meaning.

## Implementation unit: test_parse_no_id_skipped

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_parse_no_id_skipped**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_parse_no_id_skipped`, `parse_instinct_file`, `test_parse_confidence_is_float`, `test_parse_invalid_confidence_uses_default`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_parse_confidence_is_float

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_parse_confidence_is_float** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_parse_confidence_is_float`, `parse_instinct_file`, `test_parse_invalid_confidence_uses_default`, `test_parse_confidence_preserves_valid_range` must keep their documented meaning.

## Implementation unit: test_parse_invalid_confidence_uses_default

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_parse_invalid_confidence_uses_default**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_parse_invalid_confidence_uses_default`, `parse_instinct_file`, `test_parse_confidence_preserves_valid_range`, `test_quoted_instinct_strings_roundtrip`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_invalid_confidence_uses_default` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_confidence_preserves_valid_range` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_quoted_instinct_strings_roundtrip` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_confidence_preserves_valid_range

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_parse_confidence_preserves_valid_range**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `test_parse_confidence_preserves_valid_range`, `parse_instinct_file`, `test_quoted_instinct_strings_roundtrip`, `test_parse_quoted_instinct_decodes_newline_escape`.

## Implementation unit: test_quoted_instinct_strings_roundtrip

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_quoted_instinct_strings_roundtrip** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_quoted_instinct_strings_roundtrip`, `parse_instinct_file`, `test_parse_quoted_instinct_decodes_newline_escape`, `test_unicode_controls_are_escaped_for_yaml`, `test_parse_quoted_instinct_preserves_legacy_escape`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `test_quoted_instinct_strings_roundtrip` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_quoted_instinct_decodes_newline_escape` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_unicode_controls_are_escaped_for_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_quoted_instinct_preserves_legacy_escape` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_quoted_instinct_decodes_newline_escape

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_parse_quoted_instinct_decodes_newline_escape** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_parse_quoted_instinct_decodes_newline_escape`, `parse_instinct_file`, `test_unicode_controls_are_escaped_for_yaml`, `test_parse_quoted_instinct_preserves_legacy_escape`, `test_parse_trigger_strips_quotes` must keep their documented meaning.

## Implementation unit: test_unicode_controls_are_escaped_for_yaml

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_unicode_controls_are_escaped_for_yaml** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_unicode_controls_are_escaped_for_yaml`, `test_parse_quoted_instinct_preserves_legacy_escape`, `parse_instinct_file`, `test_parse_trigger_strips_quotes`, `test_parse_empty_string`, `test_parse_garbage_input`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_parse_quoted_instinct_preserves_legacy_escape

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_parse_quoted_instinct_preserves_legacy_escape** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_parse_quoted_instinct_preserves_legacy_escape`, `parse_instinct_file`, `test_parse_trigger_strips_quotes`, `test_parse_empty_string`, `test_parse_garbage_input`, `test_validate_normal_path`, `tmp_path`, `test_file`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_parse_trigger_strips_quotes

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_parse_trigger_strips_quotes** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `ValueError`, `test_parse_trigger_strips_quotes`, `parse_instinct_file`, `test_parse_empty_string`, `test_parse_garbage_input`, `test_validate_normal_path`, `tmp_path`, `test_file`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_trigger_strips_quotes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_empty_string` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_garbage_input` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_normal_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_empty_string

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_parse_empty_string**, the concrete surface is `ValueError`, `test_parse_empty_string`, `parse_instinct_file`, `test_parse_garbage_input`, `test_validate_normal_path`, `tmp_path`, `test_file`, `write_text`.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_empty_string` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_garbage_input` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_normal_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_etc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_garbage_input

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_parse_garbage_input** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `ValueError`, `test_parse_garbage_input`, `parse_instinct_file`, `test_validate_normal_path`, `tmp_path`, `test_file`, `write_text`, `must_exist`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_validate_normal_path

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_validate_normal_path**, write the expected behaviour down first in terms of `ValueError`, `test_validate_normal_path`, `tmp_path`, `test_file`, `write_text`, `must_exist`, `test_validate_rejects_etc`, `test_validate_rejects_var_log`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_validate_rejects_etc

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_validate_rejects_etc** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ValueError`, `test_validate_rejects_etc`, `test_validate_rejects_var_log`, `test_validate_rejects_usr`, `test_validate_rejects_proc`, `test_validate_must_exist_fails`, `tmp_path`, `must_exist` must keep their documented meaning.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_etc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_var_log` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_usr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_proc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_must_exist_fails` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_home_expansion` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
