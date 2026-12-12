# continuous-learning-v2 — detailed reference 9

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _collect_pending_instincts

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _collect_pending_instincts** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `ALLOWED_INSTINCT_EXTENSIONS`, `age_days`, `parent_dir`, `pending_dir`, `is_file`, `file_path`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `ALLOWED_INSTINCT_EXTENSIONS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `age_days` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parent_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `pending_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `file_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cmd_prune

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: cmd_prune**, write the expected behaviour down first in terms of `cmd_prune`, `max_age`, `dry_run`, `age_days`, `pruned_items`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `cmd_prune` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `max_age` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `age_days` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `pruned_items` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _warn_if_python_eol

_Source area: `scripts/instinct-cli.py`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Implementation unit: _warn_if_python_eol**, the concrete surface is `CLV2_SKIP_PYTHON_EOL_NOTICE`, `ArgumentParser`, `version_info`, `add_subparsers`, `status_parser`, `add_parser`.

**Key specifics to preserve**

- `CLV2_SKIP_PYTHON_EOL_NOTICE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ArgumentParser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `version_info` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_subparsers` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `status_parser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_parser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: main

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: main** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `--dry-run`, `--force`, `--min-confidence`, `--scope`, `ArgumentParser`, `add_subparsers`, `status_parser`, `add_parser`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `--dry-run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--force` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--min-confidence` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--scope` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ArgumentParser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_subparsers` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `status_parser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_parser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `import_parser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_argument` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of instinct-cli.py

_Source area: `scripts/instinct-cli.py`._

Start **Command and environment surface of instinct-cli.py** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `--domain`, `--dry-run`, `--force`, `--generate`, `--limit`, `--max-age`, `--min-confidence`, `--output` must keep their documented meaning.

## Command and environment surface of migrate-homunculus.sh

_Source area: `scripts/migrate-homunculus.sh`._

Start **Command and environment surface of migrate-homunculus.sh** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `CLV2_CONFIG`, `SC1091` must keep their documented meaning.

**Key specifics to preserve**

- `CLV2_CONFIG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SC1091` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: project_tree

_Source area: `scripts/test_parse_instinct.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: project_tree**, write the expected behaviour down first in terms of `project_tree`, `tmp_path`, `projects_dir`, `global_personal`, `global_inherited`, `global_evolved`, `exist_ok`, `registry_file`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: patch_globals

_Source area: `scripts/test_parse_instinct.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: patch_globals**, write the expected behaviour down first in terms of `HOMUNCULUS_DIR`, `PROJECTS_DIR`, `REGISTRY_FILE`, `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_EVOLVED_DIR`, `GLOBAL_OBSERVATIONS_FILE`, `patch_globals`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `HOMUNCULUS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REGISTRY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_PERSONAL_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INHERITED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_EVOLVED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_OBSERVATIONS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_tree` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _make_project

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: _make_project** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `project_dir`, `projects_dir`, `personal_dir`, `inherited_dir`, `exist_ok`, `instincts_personal`, `instincts_inherited`, `evolved_d`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `project_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `personal_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `inherited_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `exist_ok` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_inherited` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `evolved_d` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `github.com/test/test-project.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_multiple_instincts_preserve_content

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_multiple_instincts_preserve_content** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `MULTI_SECTION`, `SAMPLE_INSTINCT_YAML`, `test_multiple_instincts_preserve_content`, `parse_instinct_file`, `test_single_instinct_preserves_content`, `test_parse_initial_utf8_bom`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `MULTI_SECTION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_multiple_instincts_preserve_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_single_instinct_preserves_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_initial_utf8_bom` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_single_instinct_preserves_content

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_single_instinct_preserves_content** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_single_instinct_preserves_content`, `parse_instinct_file`, `test_parse_initial_utf8_bom`, `test_parse_preserves_bom_inside_content`, `test_load_instinct_file_with_utf` must keep their documented meaning.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_single_instinct_preserves_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_initial_utf8_bom` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_preserves_bom_inside_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_instinct_file_with_utf` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_initial_utf8_bom

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_parse_initial_utf8_bom**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_parse_initial_utf8_bom`, `parse_instinct_file`, `test_parse_preserves_bom_inside_content`, `test_load_instinct_file_with_utf8_bom`, `tmp_path`, `write_text`, `test_empty_content_no_error`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_parse_preserves_bom_inside_content

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_parse_preserves_bom_inside_content**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_parse_preserves_bom_inside_content`, `parse_instinct_file`, `test_load_instinct_file_with_utf8_bom`, `tmp_path`, `write_text`, `test_empty_content_no_error`, `test_parse_no_id_skipped`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_instinct_file_with_utf8_bom

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_instinct_file_with_utf8_bom** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_instinct_file_with_utf8_bom`, `tmp_path`, `write_text`, `test_empty_content_no_error`, `parse_instinct_file`, `test_parse_no_id_skipped`, `test_parse_confidence_is_float`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.
