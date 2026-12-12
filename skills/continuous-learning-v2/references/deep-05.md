# continuous-learning-v2 — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _confidence_bar

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _confidence_bar**, write the expected behaviour down first in terms of `HOMUNCULUS_DIR`, `PROJECTS_DIR`, `REGISTRY_FILE`, `GLOBAL_INSTINCTS_DIR`, `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_EVOLVED_DIR`, `GLOBAL_OBSERVATIONS_FILE`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _project_hash

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _project_hash**, write the expected behaviour down first in terms of `HOMUNCULUS_DIR`, `PROJECTS_DIR`, `REGISTRY_FILE`, `GLOBAL_INSTINCTS_DIR`, `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_EVOLVED_DIR`, `GLOBAL_OBSERVATIONS_FILE`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `HOMUNCULUS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REGISTRY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INSTINCTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_PERSONAL_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INHERITED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_EVOLVED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_OBSERVATIONS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROMOTE_CONFIDENCE_THRESHOLD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROMOTE_MIN_PROJECTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _ensure_global_dirs

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _ensure_global_dirs**, write the expected behaviour down first in terms of `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_EVOLVED_DIR`, `PROJECTS_DIR`, `ValueError`, `exist_ok`, `path_str`, `must_exist`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _validate_file_path

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _validate_file_path**, the concrete surface is `ValueError`, `path_str`, `must_exist`, `blocked_prefixes`, `path_s`.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `path_str` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `must_exist` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `blocked_prefixes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `path_s` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_instinct_id

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _validate_instinct_id**, the concrete surface is `ValueError`, `instinct_id`, `addr_infos`.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instinct_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `addr_infos` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_import_url

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _validate_import_url** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `SOCK_STREAM`, `ValueError`, `addr_infos`, `ip_address`, `is_private`, `is_loopback`, `is_link_local` must keep their documented meaning.

**Key specifics to preserve**

- `SOCK_STREAM` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `addr_infos` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ip_address` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_private` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_loopback` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_link_local` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _fetch_import_url

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _fetch_import_url** is where this skill earns its keep: treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce.. The identifiers that pin it down are `ValueError`, `max_bytes`, `content_type`.

## Implementation unit: _yaml_quote

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _yaml_quote** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `ANSI`, `ASCII`, `PIPE`, `capture_output`, `git prints` must keep their documented meaning.

## Implementation unit: _git_repo_root

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _git_repo_root**, the concrete surface is `--show-toplevel`, `--porcelain`, `TimeoutExpired`, `FileNotFoundError`, `project_root`.

## Implementation unit: _main_worktree_root

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _main_worktree_root**, write the expected behaviour down first in terms of `CLV2_NO_PROJECT`, `--porcelain`, `TimeoutExpired`, `FileNotFoundError`, `project_root`, `main_root`, `detect_project`, `project_dir`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `CLV2_NO_PROJECT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--porcelain` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TimeoutExpired` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FileNotFoundError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_root` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `main_root` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `detect_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: detect_project

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: detect_project**, write the expected behaviour down first in terms of `CLV2_NO_PROJECT`, `HOMUNCULUS_DIR`, `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_EVOLVED_DIR`, `GLOBAL_OBSERVATIONS_FILE`, `CLAUDE_PROJECT_DIR`, `detect_project`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _registry_lock

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _registry_lock** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `_update_registry`, `_write_registry`, `) so`, `projects delete/gc/merge`, `projects.json`, `fcntl`, `REGISTRY_FILE`, `LOCK_EX` must keep their documented meaning.

**Key specifics to preserve**

- `_update_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `_write_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `) so` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects delete/gc/merge` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fcntl` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REGISTRY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOCK_EX` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOCK_UN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `exist_ok` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _update_registry

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _update_registry**, the concrete surface is `REGISTRY_FILE`, `FileNotFoundError`, `created_at`.

## Implementation unit: load_registry

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: load_registry** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Concretely, `_update_registry`, `projects delete/gc/merge`, `REGISTRY_FILE`, `FileNotFoundError`, `load_registry`, `tmp_file`, `project_id` must keep their documented meaning.

**Key specifics to preserve**

- `_update_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `projects delete/gc/merge` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REGISTRY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FileNotFoundError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_file` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
