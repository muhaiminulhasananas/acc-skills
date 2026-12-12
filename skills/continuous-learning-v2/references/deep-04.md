# continuous-learning-v2 — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _clv2_main_worktree_root

_Source area: `scripts/detect-project.sh`._

Start **Implementation unit: _clv2_main_worktree_root** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `CLV2_NO_PROJECT`, `CLAUDE_PROJECT_DIR`, `CLAUDE_PROJECT_`, `--porcelain`, `project_root`, `project_name`, `project_id`, `source_hint` must keep their documented meaning.

**Key specifics to preserve**

- `CLV2_NO_PROJECT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--porcelain` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_root` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hint` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_detect_project

_Source area: `scripts/detect-project.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _clv2_detect_project**, write the expected behaviour down first in terms of `global`, `CLV2_NO_PROJECT`, `CLAUDE_PROJECT_DIR`, `--show-toplevel`, `project_root`, `project_name`, `project_id`, `source_hint`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _clv2_update_project_registry

_Source area: `scripts/detect-project.sh`._

**Implementation unit: _clv2_update_project_registry** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `registry_path`, `project_dir`, `project_file`, `exist_ok`, `atomic_write_json`, `python injection`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: atomic_write_json

_Source area: `scripts/detect-project.sh`._

**Implementation unit: atomic_write_json** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `FileNotFoundError`, `atomic_write_json`, `tmp_path`, `registry_path`, `created_at`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `FileNotFoundError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `atomic_write_json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `registry_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `created_at` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_project_cache_remote

_Source area: `scripts/detect-project.sh`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _clv2_project_cache_remote**, the concrete surface is `BASH_REMATCH`, `CLV2_PROJECT_CACHE`, `BASH_VERSINFO`, `CLV2_NO_PROJECT`, `CLAUDE_PROJECT_DIR`.

## Implementation unit: _clv2_project_cache_prepare

_Source area: `scripts/detect-project.sh`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _clv2_project_cache_prepare**, the concrete surface is `CLV2_PROJECT_CACHE`, `BASH_VERSINFO`, `CLV2_NO_PROJECT`, `CLAUDE_PROJECT_DIR`, `git link`.

**Key specifics to preserve**

- `CLV2_PROJECT_CACHE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BASH_VERSINFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_NO_PROJECT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git link` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_project_cache_same_root

_Source area: `scripts/detect-project.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _clv2_project_cache_same_root**, write the expected behaviour down first in terms of `CLAUDE_PROJECT_DIR`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _clv2_project_cache_load

_Source area: `scripts/detect-project.sh`._

**Implementation unit: _clv2_project_cache_load** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Procedure**

1. Document assumptions so the decision can be audited later.
2. Build the load profile from interval data, not monthly totals.
3. Separate energy, demand, transmission, taxes and fees.
4. Model at least base, high-price and low-volume scenarios.
5. Price flexibility (swing, ratchets, termination) explicitly.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _clv2_project_cache_store

_Source area: `scripts/detect-project.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _clv2_project_cache_store**, write the expected behaviour down first in terms of `CLV2_NO_PROJECT`, `CLAUDE_PROJECT_DIR`, `git is`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `CLV2_NO_PROJECT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git is` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of detect-project.sh

_Source area: `scripts/detect-project.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of detect-project.sh**, write the expected behaviour down first in terms of `--porcelain`, `--show-toplevel`, `ASCII`, `BASH_REMATCH`, `BASH_SOURCE`, `BASH_VERSINFO`, `CLAUDE_PROJECT_DIR`, `CLV2_NO_PROJECT`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Implementation unit: _resolve_homunculus_dir

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _resolve_homunculus_dir** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `CLV2_HOMUNCULUS_DIR`, `XDG_DATA_HOME`, `is_absolute`, `remote_url`, `is_network`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _strip_remote_credentials

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _strip_remote_credentials** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `remote_url`, `is_network`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _normalize_remote_url

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _normalize_remote_url**, the concrete surface is `LookupError`, `UnicodeEncodeError`, `remote_url`, `is_network`.

**Key specifics to preserve**

- `LookupError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `UnicodeEncodeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `remote_url` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_network` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _stream_can_encode

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _stream_can_encode** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `HOMUNCULUS_DIR`, `PROJECTS_DIR`, `REGISTRY_FILE`, `LookupError`, `UnicodeEncodeError`, `TypeError`, `ValueError`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.
