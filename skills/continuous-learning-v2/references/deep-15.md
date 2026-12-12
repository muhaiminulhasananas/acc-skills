# continuous-learning-v2 — detailed reference 15

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_update_registry_heals_malformed_entry

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_update_registry_heals_malformed_entry**, the concrete surface is `test_update_registry_heals_malformed_entry`, `patch_globals`, `registry_file`, `write_text`, `read_text`, `created_at`, `last_seen`, `test_update_registry_heals_non_dict_registry`.

**Key specifics to preserve**

- `test_update_registry_heals_malformed_entry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `created_at` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_update_registry_heals_non_dict_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `example.com/repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_update_registry_heals_non_dict_registry

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_update_registry_heals_non_dict_registry** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `test_update_registry_heals_non_dict_registry`, `patch_globals`, `registry_file`, `write_text`, `read_text`, `created_at`, `last_seen`, `test_write_registry_atomic_no_tmp_leftovers`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_write_registry_atomic_no_tmp_leftovers

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_write_registry_atomic_no_tmp_leftovers** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `test_write_registry_atomic_no_tmp_leftovers`, `patch_globals`, `registry_file`, `read_text`, `test_remove_project_storage_deletes_contained_dir`, `projects_dir`, `write_text`, `test_rem` must keep their documented meaning.

## Implementation unit: test_remove_project_storage_deletes_contained_dir

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_remove_project_storage_deletes_contained_dir**, write the expected behaviour down first in terms of `PROJECTS_DIR`, `ValueError`, `test_remove_project_storage_deletes_contained_dir`, `patch_globals`, `projects_dir`, `write_text`, `test_remove_project_storage_missing_dir_is_noop`, `test_remove_project_storage_blocks_traversal`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_remove_project_storage_missing_dir_is_noop

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_remove_project_storage_missing_dir_is_noop** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `PROJECTS_DIR`, `ValueError`, `test_remove_project_storage_missing_dir_is_noop`, `patch_globals`, `test_remove_project_storage_blocks_traversal`, `test_remove_project_storage_blocks_root_itself`, `cmd_prune`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `PROJECTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_remove_project_storage_missing_dir_is_noop` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_remove_project_storage_blocks_traversal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_remove_project_storage_blocks_root_itself` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_prune` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_remove_project_storage_blocks_traversal

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_remove_project_storage_blocks_traversal**, the concrete surface is `PROJECTS_DIR`, `ValueError`, `test_remove_project_storage_blocks_traversal`, `patch_globals`, `test_remove_project_storage_blocks_root_itself`, `cmd_prune`.

## Implementation unit: test_remove_project_storage_blocks_root_itself

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_remove_project_storage_blocks_root_itself** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ValueError`, `test_remove_project_storage_blocks_root_itself`, `patch_globals`, `cmd_prune`, `test_normalize_remote_url_empty_returns_empty`, `test_normalize_remote_url_scp_form`, `git stripped` must keep their documented meaning.

## Implementation unit: test_normalize_remote_url_empty_returns_empty

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_normalize_remote_url_empty_returns_empty**, write the expected behaviour down first in terms of `GitHub`, `test_normalize_remote_url_empty_returns_empty`, `test_normalize_remote_url_scp_form`, `test_normalize_remote_url_https_strips_credentials_and_scheme`, `test_normalize_remote_url_network_is_lowercased`, `test_normalize_remote_url_trailing_slash_and_dotgit_stripped`, `test_normalize_remote_url_fil`, `Test/Repo.git`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `GitHub` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_empty_returns_empty` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_scp_form` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_https_strips_credentials_and_scheme` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_network_is_lowercased` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_trailing_slash_and_dotgit_stripped` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_fil` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `Test/Repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/test/repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/a/b.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_normalize_remote_url_scp_form

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_normalize_remote_url_scp_form** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `GitHub`, `test_normalize_remote_url_scp_form`, `test_normalize_remote_url_https_strips_credentials_and_scheme`, `test_normalize_remote_url_network_is_lowercased`, `test_normalize_remote_url_trailing_slash_and_dotgit_stripped`, `test_normalize_remote_url_file_scheme_preserves_case`, `Test/Repo.git`, `github.com/test/repo.git`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `GitHub` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_scp_form` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_https_strips_credentials_and_scheme` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_network_is_lowercased` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_trailing_slash_and_dotgit_stripped` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_file_scheme_preserves_case` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `Test/Repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/test/repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/a/b.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git stripped` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_normalize_remote_url_https_strips_credentials_and_scheme

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_normalize_remote_url_https_strips_credentials_and_scheme** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `GitHub`, `test_normalize_remote_url_https_strips_credentials_and_scheme`, `test_normalize_remote_url_network_is_lowercased`, `test_normalize_remote_url_trailing_slash_and_dotgit_stripped`, `test_normalize_remote_url_file_scheme_preserves_case`, `test_normalize_remote_url_idempotent`, `github.com/test/repo.git`, `github.com/a/b.git` must keep their documented meaning.

## Implementation unit: test_normalize_remote_url_network_is_lowercased

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_normalize_remote_url_network_is_lowercased**, write the expected behaviour down first in terms of `GitHub`, `test_normalize_remote_url_network_is_lowercased`, `test_normalize_remote_url_trailing_slash_and_dotgit_stripped`, `test_normalize_remote_url_file_scheme_preserves_case`, `test_normalize_remote_url_idempotent`, `test_promote_specific_dry_run_writes_nothing`, `patch_globals`, `dry_run`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_normalize_remote_url_trailing_slash_and_dotgit_stripped

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_normalize_remote_url_trailing_slash_and_dotgit_stripped** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_normalize_remote_url_trailing_slash_and_dotgit_stripped`, `test_normalize_remote_url_file_scheme_preserves_case`, `test_normalize_remote_url_idempotent`, `test_promote_specific_dry_run_writes_nothing`, `patch_globals`, `dry_run`, `instincts_personal` must keep their documented meaning.

## Implementation unit: test_normalize_remote_url_file_scheme_preserves_case

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_normalize_remote_url_file_scheme_preserves_case** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_normalize_remote_url_file_scheme_preserves_case`, `test_normalize_remote_url_idempotent`, `test_promote_specific_dry_run_writes_nothing`, `patch_globals`, `dry_run`, `instincts_personal`, `write_text` must keep their documented meaning.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_file_scheme_preserves_case` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_idempotent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_promote_specific_dry_run_writes_nothing` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/Test/Repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_normalize_remote_url_idempotent

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_normalize_remote_url_idempotent**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `test_normalize_remote_url_idempotent`, `test_promote_specific_dry_run_writes_nothing`, `patch_globals`, `dry_run`, `instincts_personal`, `write_text`, `global_personal`.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_normalize_remote_url_idempotent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_promote_specific_dry_run_writes_nothing` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_projects_delete_rejects_invalid_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/Test/Repo.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
