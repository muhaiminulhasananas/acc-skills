# continuous-learning-v2 — detailed reference 16

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_promote_specific_dry_run_writes_nothing

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_promote_specific_dry_run_writes_nothing** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_promote_specific_dry_run_writes_nothing`, `patch_globals`, `dry_run`, `instincts_personal`, `write_text`, `global_personal`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_projects_delete_rejects_invalid_id

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_delete_rejects_invalid_id**, write the expected behaviour down first in terms of `SimpleNamespace`, `test_projects_delete_rejects_invalid_id`, `patch_globals`, `project_id`, `dry_run`, `test_projects_delete_not_found`, `test_projects_delete_dry_run_keeps_registry_and_storage`, `registry_file`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_projects_delete_not_found

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_projects_delete_not_found** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SimpleNamespace`, `test_projects_delete_not_found`, `patch_globals`, `project_id`, `dry_run`, `test_projects_delete_dry_run_keeps_registry_and_storage`, `registry_file`, `write_text` must keep their documented meaning.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_not_found` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_dry_run_keeps_registry_and_storage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_delete_dry_run_keeps_registry_and_storage

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_projects_delete_dry_run_keeps_registry_and_storage**, the concrete surface is `SimpleNamespace`, `test_projects_delete_dry_run_keeps_registry_and_storage`, `patch_globals`, `registry_file`, `write_text`, `project_id`, `dry_run`, `projects_dir`.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_dry_run_keeps_registry_and_storage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_force_removes_registry_and_storage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_delete_force_removes_registry_and_storage

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_delete_force_removes_registry_and_storage**, write the expected behaviour down first in terms of `SimpleNamespace`, `test_projects_delete_force_removes_registry_and_storage`, `patch_globals`, `registry_file`, `write_text`, `project_id`, `dry_run`, `projects_dir`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_force_removes_registry_and_storage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_gc_no_candidates` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_gc_no_candidates

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_gc_no_candidates**, write the expected behaviour down first in terms of `SimpleNamespace`, `test_projects_gc_no_candidates`, `patch_globals`, `registry_file`, `write_text`, `dry_run`, `test_projects_gc_dry_run_keeps_entry`, `read_text`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_gc_no_candidates` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_gc_dry_run_keeps_entry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_gc_force_removes_only_zero_v` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_gc_dry_run_keeps_entry

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_projects_gc_dry_run_keeps_entry** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_projects_gc_dry_run_keeps_entry`, `patch_globals`, `registry_file`, `write_text`, `dry_run`, `read_text`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_projects_gc_force_removes_only_zero_value

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_gc_force_removes_only_zero_value**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_projects_gc_force_removes_only_zero_value`, `patch_globals`, `instincts_personal`, `write_text`, `registry_file`, `dry_run`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_gc_force_removes_only_zero_value` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_merge_rejects_same_id

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_merge_rejects_same_id**, write the expected behaviour down first in terms of `SimpleNamespace`, `test_projects_merge_rejects_same_id`, `patch_globals`, `from_id`, `into_id`, `dry_run`, `test_projects_merge_missing_source`, `registry_file`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_projects_merge_missing_source

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_projects_merge_missing_source** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SimpleNamespace`, `test_projects_merge_missing_source`, `patch_globals`, `registry_file`, `write_text`, `from_id`, `into_id`, `dry_run`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_merge_missing_source` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `from_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `into_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_merge_missing_destination` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_merge_dry_run_no_changes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_projects_merge_missing_destination

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_projects_merge_missing_destination**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_projects_merge_missing_destination`, `patch_globals`, `registry_file`, `write_text`, `from_id`, `into_id`.

## Implementation unit: test_projects_merge_dry_run_no_changes

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_projects_merge_dry_run_no_changes** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_projects_merge_dry_run_no_changes`, `patch_globals`, `instincts_personal`, `write_text`, `registry_file`, `from_id`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_projects_merge_force_moves_and_removes_source

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_projects_merge_force_moves_and_removes_source**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `SimpleNamespace`, `test_projects_merge_force_moves_and_removes_source`, `patch_globals`, `instincts_personal`, `write_text`, `registry_file`, `from_id`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_parse_created_date_formats

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_parse_created_date_formats** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `MonkeyPatch`, `test_parse_created_date_formats`, `tmp_path`, `write_text`, `test_parse_created_date_falls_back_to_mtime`, `st_mtime`, `test_parse_created_date_missing_file_returns_none`, `test_pending_fractional_created_date_expires` must keep their documented meaning.
