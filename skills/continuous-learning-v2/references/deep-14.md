# continuous-learning-v2 — detailed reference 14

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_promote_auto_dry_run

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_promote_auto_dry_run**, the concrete surface is `test_promote_auto_dry_run`, `patch_globals`, `high_conf_yaml`, `instincts_personal`, `write_text`, `last_seen`.

**Key specifics to preserve**

- `test_promote_auto_dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `high_conf_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_promote_auto_writes_file

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_promote_auto_writes_file** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_promote_auto_writes_file`, `patch_globals`, `high_conf_yaml`, `instincts_personal`, `write_text`, `last_seen`, `registry_file`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `test_promote_auto_writes_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `high_conf_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_promote_auto_skips_invalid_id

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_promote_auto_skips_invalid_id** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_promote_auto_skips_invalid_id`, `patch_globals`, `bad_id_yaml`, `instincts_personal`, `write_text`, `last_seen`, `registry_file`, `dry_run` must keep their documented meaning.

**Key specifics to preserve**

- `test_promote_auto_skips_invalid_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `bad_id_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_find_cross_project_empty_registry

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_find_cross_project_empty_registry**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_find_cross_project_empty_registry`, `patch_globals`, `registry_file`, `write_text`, `test_find_cross_project_single_project`, `instincts_personal`, `last_seen`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_find_cross_project_empty_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_find_cross_project_single_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_find_cross_project_shared_instinct` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_find_cross_project_single_project

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_find_cross_project_single_project** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_find_cross_project_single_project`, `patch_globals`, `instincts_personal`, `write_text`, `last_seen`, `registry_file`, `test_find_cross_project_shared_instinct` must keep their documented meaning.

## Implementation unit: test_find_cross_project_shared_instinct

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_find_cross_project_shared_instinct**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `test_find_cross_project_shared_instinct`, `patch_globals`, `instincts_personal`, `write_text`, `last_seen`, `registry_file`.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_find_cross_project_shared_instinct` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_registry_missing_file

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_load_registry_missing_file** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_load_registry_missing_file`, `patch_globals`, `load_registry`, `test_load_registry_corrupt_json`, `registry_file`, `write_text`, `test_load_registry_valid`, `test_load_registry_uses_utf8_encoding` must keep their documented meaning.

**Key specifics to preserve**

- `test_load_registry_missing_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_registry_corrupt_json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_registry_valid` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_registry_uses_utf8_encoding` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fake_open` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_instinct_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_registry_corrupt_json

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_load_registry_corrupt_json**, the concrete surface is `test_load_registry_corrupt_json`, `patch_globals`, `registry_file`, `write_text`, `load_registry`, `test_load_registry_valid`, `test_load_registry_uses_utf8_encoding`, `fake_open`.

## Implementation unit: test_load_registry_valid

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_load_registry_valid** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_load_registry_valid`, `patch_globals`, `registry_file`, `write_text`, `load_registry`, `test_load_registry_uses_utf8_encoding`, `fake_open`, `test_validate_instinct_id` must keep their documented meaning.

## Implementation unit: test_load_registry_uses_utf8_encoding

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_registry_uses_utf8_encoding** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_load_registry_uses_utf8_encoding`, `fake_open`, `load_registry`, `test_validate_instinct_id`, `id_1`, `test_update_registry_atomic_replaces_file`, `patch_globals`, `registry_file`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_validate_instinct_id

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_validate_instinct_id**, write the expected behaviour down first in terms of `test_validate_instinct_id`, `id_1`, `test_update_registry_atomic_replaces_file`, `patch_globals`, `registry_file`, `read_text`, `test_update_registry_matches_shell_schema`, `created_at`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_update_registry_atomic_replaces_file

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_update_registry_atomic_replaces_file**, write the expected behaviour down first in terms of `test_update_registry_atomic_replaces_file`, `patch_globals`, `registry_file`, `read_text`, `test_update_registry_matches_shell_schema`, `created_at`, `last_seen`, `example.com/repo.git`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_update_registry_matches_shell_schema

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_update_registry_matches_shell_schema**, write the expected behaviour down first in terms of `now`, `test_update_registry_matches_shell_schema`, `patch_globals`, `created_at`, `last_seen`, `registry_file`, `read_text`, `example.com/repo.git`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `now` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_update_registry_matches_shell_schema` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `created_at` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `example.com/repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_update_registry_preserves_created_at

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_update_registry_preserves_created_at**, the concrete surface is `test_update_registry_preserves_created_at`, `patch_globals`, `created_at`, `last_seen`, `registry_file`, `read_text`, `test_update_registry_heals_malformed_entry`, `example.com/repo.git`.
