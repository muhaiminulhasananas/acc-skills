# continuous-learning-v2 — detailed reference 13

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_cmd_status_no_instincts

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_cmd_status_no_instincts**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `SAMPLE_GLOBAL_INSTINCT_YAML`, `SimpleNamespace`, `test_cmd_status_no_instincts`, `patch_globals`, `detect_project`, `cmd_status`, `test_cmd_status_with_instincts`.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SAMPLE_GLOBAL_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_status_no_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_status_with_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_cmd_status_with_instincts

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_cmd_status_with_instincts** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `SAMPLE_GLOBAL_INSTINCT_YAML`, `INSTINCT`, `STATUS`, `PROJECT`, `SCOPED`, `GLOBAL`, `SimpleNamespace`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_cmd_status_handles_nonfinite_confidence

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_cmd_status_handles_nonfinite_confidence** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_cmd_status_handles_nonfinite_confidence`, `patch_globals`, `detect_project`, `instincts_personal`, `write_text`, `cmd_status`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_confidence_bar_uses_unicode_when_supported

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_confidence_bar_uses_unicode_when_supported**, write the expected behaviour down first in terms of `SimpleNamespace`, `test_confidence_bar_uses_unicode_when_supported`, `test_confidence_bar_uses_ascii_when_stream_rejects_block_glyphs`, `test_print_instincts_by_domain_is_cp1252_safe`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_confidence_bar_uses_ascii_when_stream_rejects_block_glyphs

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_confidence_bar_uses_ascii_when_stream_rejects_block_glyphs**, the concrete surface is `SimpleNamespace`, `test_confidence_bar_uses_ascii_when_stream_rejects_block_glyphs`, `test_print_instincts_by_domain_is_cp1252_safe`, `test_cmd_status_return`.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_confidence_bar_uses_ascii_when_stream_rejects_block_glyphs` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_print_instincts_by_domain_is_cp1252_safe` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_status_return` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_print_instincts_by_domain_is_cp1252_safe

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_print_instincts_by_domain_is_cp1252_safe** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SimpleNamespace`, `test_print_instincts_by_domain_is_cp1252_safe`, `test_cmd_status_returns_int`, `patch_globals`, `cmd_status`, `detect_project` must keep their documented meaning.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_print_instincts_by_domain_is_cp1252_safe` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_status_returns_int` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_cmd_status_returns_int

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_cmd_status_returns_int** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SimpleNamespace`, `test_cmd_status_returns_int`, `patch_globals`, `cmd_status`, `detect_project`, `cmd_projects`, `test_cmd_projects_empty_registry`, `test_cmd_projects_with_registry`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_status_returns_int` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_projects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_projects_empty_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_projects_with_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_cmd_projects_empty_registry

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_cmd_projects_empty_registry**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_cmd_projects_empty_registry`, `patch_globals`, `cmd_projects`, `test_cmd_projects_with_registry`, `instincts_personal`, `write_text`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_projects_empty_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_projects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_projects_with_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_cmd_projects_with_registry

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_cmd_projects_with_registry** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_cmd_projects_with_registry`, `patch_globals`, `instincts_personal`, `write_text`, `last_seen`, `registry_file` must keep their documented meaning.

## Implementation unit: test_promote_specific_not_found

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_promote_specific_not_found**, the concrete surface is `test_promote_specific_not_found`, `patch_globals`, `test_promote_specific_rejects_invalid_id`, `test_promote_specific_already_global`.

## Implementation unit: test_promote_specific_rejects_invalid_id

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_promote_specific_rejects_invalid_id**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `test_promote_specific_rejects_invalid_id`, `patch_globals`, `test_promote_specific_already_global`, `instincts_personal`, `write_text`, `global_yaml`, `global_personal`.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_promote_specific_rejects_invalid_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_promote_specific_already_global` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_promote_specific_already_global

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_promote_specific_already_global**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `SAMPLE_INSTINCT_Y`, `--force`, `test_promote_specific_already_global`, `patch_globals`, `instincts_personal`, `write_text`, `global_yaml`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_promote_specific_success

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_promote_specific_success**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `--force`, `test_promote_specific_success`, `patch_globals`, `instincts_personal`, `write_text`, `promoted_file`, `global_personal`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_promote_auto_no_candidates

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_promote_auto_no_candidates**, the concrete surface is `test_promote_auto_no_candidates`, `patch_globals`, `registry_file`, `write_text`, `dry_run`, `test_promote_auto_dry_run`, `high_conf_yaml`.
