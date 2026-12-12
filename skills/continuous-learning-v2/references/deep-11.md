# continuous-learning-v2 — detailed reference 11

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_validate_rejects_var_log

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_validate_rejects_var_log** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `ValueError`, `test_validate_rejects_var_log`, `test_validate_rejects_usr`, `test_validate_rejects_proc`, `test_validate_must_exist_fails`, `tmp_path`, `must_exist`, `test_validate_home_expansion`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_var_log` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_usr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_rejects_proc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_must_exist_fails` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_home_expansion` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_relative_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_validate_rejects_usr

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_validate_rejects_usr**, the concrete surface is `ValueError`, `test_validate_rejects_usr`, `test_validate_rejects_proc`, `test_validate_must_exist_fails`, `tmp_path`, `must_exist`, `test_validate_home_expansion`, `test_validate_relative_path`.

## Implementation unit: test_validate_rejects_proc

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_validate_rejects_proc**, write the expected behaviour down first in terms of `ValueError`, `test_validate_rejects_proc`, `test_validate_must_exist_fails`, `tmp_path`, `must_exist`, `test_validate_home_expansion`, `test_validate_relative_path`, `test_file`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_validate_must_exist_fails

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_validate_must_exist_fails**, the concrete surface is `ValueError`, `test_validate_must_exist_fails`, `tmp_path`, `must_exist`, `test_validate_home_expansion`, `test_validate_relative_path`, `test_file`, `write_text`.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_must_exist_fails` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_home_expansion` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_relative_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_import_url_rejects_http` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_validate_home_expansion

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_validate_home_expansion** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ValueError`, `test_validate_home_expansion`, `tmp_path`, `test_validate_relative_path`, `test_file`, `write_text`, `must_exist`, `test_validate_import_url_rejects_http` must keep their documented meaning.

## Implementation unit: test_validate_relative_path

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_validate_relative_path** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ValueError`, `test_validate_relative_path`, `tmp_path`, `test_file`, `write_text`, `must_exist`, `test_validate_import_url_rejects_http`, `test_validate_import_url_rejects_private_hosts` must keep their documented meaning.

## Implementation unit: test_validate_import_url_rejects_http

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_validate_import_url_rejects_http**, write the expected behaviour down first in terms of `ValueError`, `test_validate_import_url_rejects_http`, `test_validate_import_url_rejects_private_hosts`, `test_validate_import_url_allows_public_https`, `example.com/instincts.yaml`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_validate_import_url_rejects_private_hosts

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_validate_import_url_rejects_private_hosts** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `ValueError`, `test_validate_import_url_rejects_private_hosts`, `test_validate_import_url_allows_public_https`, `detect_project`, `test_detect`, `example.com/instincts.yaml`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_import_url_rejects_private_hosts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_validate_import_url_allows_public_https` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_detect` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `example.com/instincts.yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_validate_import_url_allows_public_https

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_validate_import_url_allows_public_https**, write the expected behaviour down first in terms of `CLAUDE_PROJECT_DIR`, `FileNotFoundError`, `test_validate_import_url_allows_public_https`, `detect_project`, `test_detect_project_global_fallback`, `patch_globals`, `mock_run`, `example.com/instincts.yaml`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_detect_project_global_fallback

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_detect_project_global_fallback**, the concrete surface is `CLAUDE_PROJECT_DIR`, `FileNotFoundError`, `SimpleNamespace`, `test_detect_project_global_fallback`, `patch_globals`, `mock_run`, `detect_project`, `test_detect_project_from_env`.

## Implementation unit: test_detect_project_from_env

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_detect_project_from_env** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `CLAUDE_PROJECT_DIR`, `SimpleNamespace`, `test_detect_project_from_env`, `patch_globals`, `tmp_path`, `fake_repo`, `mock_run`, `detect_project` must keep their documented meaning.

## Implementation unit: test_detect_project_git_timeout

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_detect_project_git_timeout**, write the expected behaviour down first in terms of `CLAUDE_PROJECT_DIR`, `TimeoutExpired`, `SimpleNamespace`, `test_detect_project_git_timeout`, `patch_globals`, `mock_run`, `detect_project`, `test_detect_project_creates_directories`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TimeoutExpired` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_detect_project_git_timeout` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `mock_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_detect_project_creates_directories` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fake_repo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_detect_project_creates_directories

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_detect_project_creates_directories** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `CLAUDE_PROJECT_DIR`, `SimpleNamespace`, `test_detect_project_creates_directories`, `patch_globals`, `tmp_path`, `detect_project`, `fake_repo`, `mock_run` must keep their documented meaning.

## Implementation unit: test_load_from_empty_dir

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_load_from_empty_dir**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_load_from_empty_dir`, `tmp_path`, `test_load_from_nonexistent_dir`, `test_load_annotates_metadata`, `yaml_file`, `write_text`, `test_load_defaults_scope_from_label`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_from_empty_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_from_nonexistent_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_annotates_metadata` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yaml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_defaults_scope_from_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scope_l` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
