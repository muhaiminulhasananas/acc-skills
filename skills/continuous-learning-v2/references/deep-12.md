# continuous-learning-v2 — detailed reference 12

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_load_from_nonexistent_dir

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_from_nonexistent_dir** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_from_nonexistent_dir`, `tmp_path`, `test_load_annotates_metadata`, `yaml_file`, `write_text`, `test_load_defaults_scope_from_label`, `scope_label`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_from_nonexistent_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_annotates_metadata` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yaml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_defaults_scope_from_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scope_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `no_scope_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_annotates_metadata

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_load_annotates_metadata**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `test_load_annotates_metadata`, `tmp_path`, `yaml_file`, `write_text`, `test_load_defaults_scope_from_label`, `scope_label`, `no_scope_yaml`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_defaults_scope_from_label

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_load_defaults_scope_from_label** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SAMPLE_INSTINCT_YAML`, `test_load_defaults_scope_from_label`, `tmp_path`, `scope_label`, `no_scope_yaml`, `write_text`, `test_load_preserves_explicit_scope`, `yaml_file` must keep their documented meaning.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_defaults_scope_from_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scope_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `no_scope_yaml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_preserves_explicit_scope` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yaml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_handles_corrupt_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_preserves_explicit_scope

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_preserves_explicit_scope** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_preserves_explicit_scope`, `tmp_path`, `yaml_file`, `write_text`, `scope_label`, `test_load_handles_corrupt_file`, `parse_instinct_file`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_preserves_explicit_scope` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yaml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scope_label` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_handles_corrupt_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_handles_corrupt_file

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_handles_corrupt_file** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_handles_corrupt_file`, `tmp_path`, `parse_instinct_file`, `write_text`, `test_load_supports_yml_extension`, `yml_file`, `test_load_supports_md_extension`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_handles_corrupt_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_supports_yml_extension` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_supports_md_extension` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `md_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_supports_yml_extension

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_supports_yml_extension** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_supports_yml_extension`, `tmp_path`, `yml_file`, `write_text`, `test_load_supports_md_extension`, `md_file`, `test_load_instincts_from_dir_uses_utf8_encoding`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_supports_md_extension

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_supports_md_extension** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_supports_md_extension`, `tmp_path`, `md_file`, `write_text`, `test_load_instincts_from_dir_uses_utf8_encoding`, `yaml_file`, `fake_read_text`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_instincts_from_dir_uses_utf8_encoding

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_instincts_from_dir_uses_utf8_encoding** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_INSTINCT_YAML`, `test_load_instincts_from_dir_uses_utf8_encoding`, `tmp_path`, `yaml_file`, `write_text`, `fake_read_text`, `read_text`, `load_all_instincts`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_instincts_from_dir_uses_utf8_encoding` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `yaml_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fake_read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_all_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_all_project_and_global` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_all_project_and_global

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_load_all_project_and_global**, write the expected behaviour down first in terms of `SAMPLE_INSTINCT_YAML`, `SAMPLE_GLOBAL_INSTINCT_YAML`, `test_load_all_project_and_global`, `patch_globals`, `instincts_personal`, `write_text`, `global_personal`, `load_all_instincts`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_all_project_overrides_global

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_load_all_project_overrides_global**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `SAMPLE_GLOBAL_INSTINCT_YAML`, `test_load_all_project_overrides_global`, `patch_globals`, `proj_yaml`, `glob_yaml`, `instincts_personal`, `write_text`.

## Implementation unit: test_load_all_global_only

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_load_all_global_only** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SAMPLE_GLOBAL_INSTINCT_YAML`, `test_load_all_global_only`, `patch_globals`, `global_personal`, `write_text`, `global_project`, `project_dir`, `instincts_personal`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: test_load_project_only_excludes_global

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_load_project_only_excludes_global**, the concrete surface is `SAMPLE_INSTINCT_YAML`, `SAMPLE_GLOBAL_INSTINCT_YAML`, `test_load_project_only_excludes_global`, `patch_globals`, `load_project_only_instincts`, `instincts_personal`, `write_text`, `global_personal`.

## Implementation unit: test_load_project_only_global_fallback_loads_global

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_load_project_only_global_fallback_loads_global**, write the expected behaviour down first in terms of `SAMPLE_GLOBAL_INSTINCT_YAML`, `test_load_project_only_global_fallback_loads_global`, `patch_globals`, `global_personal`, `write_text`, `global_project`, `project_dir`, `instincts_personal`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SAMPLE_GLOBAL_INSTINCT_YAML` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_load_project_only_global_fallback_loads_global` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `patch_globals` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_personal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instincts_inherited` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_inherited` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_load_all_empty

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_load_all_empty**, the concrete surface is `SimpleNamespace`, `test_load_all_empty`, `patch_globals`, `load_all_instincts`, `cmd_status`, `test_cmd_status_no_instincts`, `detect_project`, `test_cmd_status_with_instincts`.
