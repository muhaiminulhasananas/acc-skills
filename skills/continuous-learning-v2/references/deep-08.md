# continuous-learning-v2 — detailed reference 8

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _remove_instinct_blocks

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _remove_instinct_blocks** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `instinct_id`, `block_start`, `frontmatter_end`, `next_block_start`, `block_id` must keep their documented meaning.

## Implementation unit: _write_text_atomic

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _write_text_atomic** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `FileNotFoundError`, `file_path`, `temp_fd`, `temp_name`, `temp_file`, `source_file_str`, `instinct_id`, `source_file` must keep their documented meaning.

**Key specifics to preserve**

- `FileNotFoundError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `file_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `temp_fd` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `temp_name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `temp_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_file_str` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instinct_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _remove_instinct_from_source

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _remove_instinct_from_source**, the concrete surface is `source_file_str`, `instinct_id`, `source_file`, `read_text`, `remaining_content`, `cmd_promote`.

**Key specifics to preserve**

- `source_file_str` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instinct_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `remaining_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_promote` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cmd_promote

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: cmd_promote** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `cmd_promote`, `detect_project`, `instinct_id`, `dry_run`, `project_instincts`, `load_project_only_instincts`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `cmd_promote` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instinct_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_project_only_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _promote_specific

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _promote_specific**, the concrete surface is `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `instinct_id`, `dry_run`, `project_instincts`, `load_project_only_instincts`, `global_instincts`.

## Implementation unit: _promote_auto

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _promote_auto**, the concrete surface is `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `PROMOTE_CONFIDENCE_THRESHOLD`, `PROMOTE_MIN_PROJECTS`, `dry_run`, `global_instincts`, `global_ids`, `avg_conf`.

**Key specifics to preserve**

- `GLOBAL_PERSONAL_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INHERITED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROMOTE_CONFIDENCE_THRESHOLD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROMOTE_MIN_PROJECTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_ids` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `avg_conf` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `avg_confidence` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cmd_projects

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: cmd_projects** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `KNOWN`, `PROJECTS`, `PROJECTS_DIR`, `cmd_projects`, `project_action`, `load_registry`, `last_seen`, `project_dir` must keep their documented meaning.

**Key specifics to preserve**

- `KNOWN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_projects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_action` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `last_seen` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `personal_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git repo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _cmd_projects_delete

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _cmd_projects_delete** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `PROJECTS_DIR`, `load_registry`, `project_id`, `dry_run` must keep their documented meaning.

## Implementation unit: _cmd_projects_gc

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _cmd_projects_gc**, the concrete surface is `load_registry`, `project_id`, `dry_run`.

## Implementation unit: _cmd_projects_merge

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _cmd_projects_merge** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `from_id`, `into_id`, `load_registry`, `from_counts`, `into_counts` must keep their documented meaning.

## Implementation unit: _evolved_description

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _evolved_description**, the concrete surface is `description`, `name`, `:`, `skill_candida`.

## Implementation unit: _generate_evolved

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _generate_evolved**, write the expected behaviour down first in terms of `limit`, `--limit`, `skill_candidates`, `workflow_instincts`, `agent_candidates`, `evolved_dir`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _collect_pending_dirs

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _collect_pending_dirs**, the concrete surface is `GLOBAL_INSTINCTS_DIR`, `PROJECTS_DIR`, `UnicodeDecodeError`, `global_pending`, `is_dir`, `project_dir`, `file_path`, `read_text`.

## Implementation unit: _parse_created_date

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _parse_created_date** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `UnicodeDecodeError`, `file_path`, `read_text`, `in_frontmatter`, `date_str`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.
