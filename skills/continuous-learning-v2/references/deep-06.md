# continuous-learning-v2 — detailed reference 6

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _write_registry

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _write_registry**, write the expected behaviour down first in terms of `_update_registry`, `projects delete/gc/merge`, `REGISTRY_FILE`, `tmp_file`, `project_id`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `_update_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects delete/gc/merge` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REGISTRY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_project_id

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _validate_project_id**, write the expected behaviour down first in terms of `---`, `***`, `or`, `___`, `project_id`, `parse_instinct_file`, `in_frontmatter`, `content_lines`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `---` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `***` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `or` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `___` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `in_frontmatter` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `content_lines` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: parse_instinct_file

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: parse_instinct_file** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `---`, `***`, `or`, `___`, `parse_instinct_file`, `in_frontmatter`, `content_lines`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `---` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `***` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `or` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `___` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_instinct_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `in_frontmatter` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `content_lines` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _load_instincts_from_dir

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _load_instincts_from_dir** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. The identifiers that pin it down are `ALLOWED_INSTINCT_EXTENSIONS`, `source_type`, `scope_label`, `is_file`, `read_text`, `parse_instinct_file`. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Implementation unit: _project_counts

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _project_counts** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `PROJECTS_DIR`, `project_id`, `project_dir`, `personal_dir`, `inherited_dir`, `observations_file`, `personal_count`, `inherited_count` must keep their documented meaning.

## Implementation unit: _remove_project_storage

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _remove_project_storage**, write the expected behaviour down first in terms of `PROJECTS_DIR`, `ValueError`, `project_id`, `projects_root`, `project_dir`, `source_type`, `instinct_dir`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _project_instinct_ids

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _project_instinct_ids** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `ALLOWED_INSTINCT_EXTENSIONS`, `UnicodeDecodeError`, `project_dir`, `source_type`, `instinct_dir`, `from_dir`, `into_dir`, `existing_ids`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _merge_instinct_dir

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _merge_instinct_dir** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `ALLOWED_INSTINCT_EXTENSIONS`, `UnicodeDecodeError`, `from_dir`, `into_dir`, `existing_ids`, `exist_ok`, `file_path`, `is_file` must keep their documented meaning.

## Implementation unit: _append_observations

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _append_observations** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `UnicodeDecodeError`, `from_project_dir`, `into_project_dir`, `from_file`, `into_file`, `exist_ok`, `read_text`, `load_all_instincts`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: load_all_instincts

_Source area: `scripts/instinct-cli.py`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Implementation unit: load_all_instincts**, the concrete surface is `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `load_all_instincts`, `include_global`, `instincts_personal`, `instincts_inherited`, `global_instincts`.

## Implementation unit: load_project_only_instincts

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: load_project_only_instincts** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. The identifiers that pin it down are `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `load_project_only_instincts`, `load_all_instincts`, `include_global`, `cmd_status`, `detect_project`, `git project`. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Key specifics to preserve**

- `GLOBAL_PERSONAL_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INHERITED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_project_only_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_all_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `include_global` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cmd_status

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: cmd_status** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `GLOBAL_PERSONAL_DIR`, `INSTINCT`, `STATUS`, `cmd_status`, `detect_project`, `load_all_instincts`, `instincts_personal`, `project_instincts` must keep their documented meaning.

## Implementation unit: _warn_legacy_data

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _warn_legacy_data** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `HOMUNCULUS_DIR`, `CLV2_HOMUNCULUS_DIR`, `LEGACY`, `DATA`, `DETECTED`, `PermissionError`, `legacy_dir`, `is_dir` must keep their documented meaning.

**Key specifics to preserve**

- `HOMUNCULUS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_HOMUNCULUS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LEGACY` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DATA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DETECTED` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PermissionError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `legacy_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `legacy_files` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _print_instincts_by_domain

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _print_instincts_by_domain** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `by_domain`, `domain_instincts`, `conf_bar`, `scope_tag`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.
