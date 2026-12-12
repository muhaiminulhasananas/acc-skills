# continuous-learning-v2 — detailed reference 7

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: cmd_import

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: cmd_import**, write the expected behaviour down first in terms of `ValueError`, `cmd_import`, `detect_project`, `target_scope`, `must_exist`, `is_fil`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: cmd_export

_Source area: `scripts/instinct-cli.py`._

A release is a reproducible artifact plus evidence it was tested in an environment like the user's. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run. Applied to **Implementation unit: cmd_export**, the concrete surface is `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `cmd_export`, `detect_project`, `load_project_only_instincts`, `load_all_instincts`, `min_confidence`.

## Implementation unit: _truncate_slug

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _truncate_slug**, write the expected behaviour down first in terms of `max_length`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `max_length` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _evolved_skill_name

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _evolved_skill_name**, write the expected behaviour down first in terms of `EVOLVED_SKILL_SLUG_LENGTH`, `EVOLVED_COMMAND_SLUG_LENGTH`, `EVOLVED_AGENT_SLUG_LENGTH`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `EVOLVED_SKILL_SLUG_LENGTH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `EVOLVED_COMMAND_SLUG_LENGTH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `EVOLVED_AGENT_SLUG_LENGTH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _evolved_command_name

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _evolved_command_name**, the concrete surface is `EVOLVED_COMMAND_SLUG_LENGTH`, `EVOLVED_AGENT_SLUG_LENGTH`, `PREVIEW_LIMIT`.

## Implementation unit: _evolved_agent_name

_Source area: `scripts/instinct-cli.py`._

Start **Implementation unit: _evolved_agent_name** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `EVOLVED_AGENT_SLUG_LENGTH`, `PREVIEW_LIMIT`, `slug_fn` must keep their documented meaning.

**Key specifics to preserve**

- `EVOLVED_AGENT_SLUG_LENGTH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PREVIEW_LIMIT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `slug_fn` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _print_preview_remainder

_Source area: `scripts/instinct-cli.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: _print_preview_remainder**, the concrete surface is `slug_fn`.

## Implementation unit: _assign_unique_slugs

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _assign_unique_slugs**, write the expected behaviour down first in terms of `slug_fn`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _trigger_keywords

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: _trigger_keywords** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `TRIGGER_STOP_WORDS`, `shared_keywords`, `best_index`, `best_score`, `best_sh`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `TRIGGER_STOP_WORDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `shared_keywords` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_index` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_score` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _cluster_by_keyword_overlap

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _cluster_by_keyword_overlap**, write the expected behaviour down first in terms of `shared_keywords`, `best_index`, `best_score`, `best_shared`, `cluster_keywords`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `shared_keywords` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_index` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_score` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `best_shared` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cluster_keywords` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cmd_evolve

_Source area: `scripts/instinct-cli.py`._

**Implementation unit: cmd_evolve** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `EVOLVE`, `ANALYSIS`, `cmd_evolve`, `detect_project`, `load_all_instincts`, `project_instincts`, `global_instincts`, `by_domain`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _find_cross_project_instincts

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _find_cross_project_instincts**, write the expected behaviour down first in terms of `PROJECTS_DIR`, `project_id`, `load_registry`, `cross_project`, `project_dir`, `personal_dir`, `inherited_dir`, `seen_in_project`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `PROJECTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `load_registry` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cross_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `personal_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `inherited_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `seen_in_project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _show_promotion_candidates

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _show_promotion_candidates**, write the expected behaviour down first in terms of `GLOBAL_PERSONAL_DIR`, `GLOBAL_INHERITED_DIR`, `PROMOTE_CONFIDENCE_THRESHOLD`, `global_instincts`, `global_ids`, `avg_conf`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `GLOBAL_PERSONAL_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GLOBAL_INHERITED_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROMOTE_CONFIDENCE_THRESHOLD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_instincts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `global_ids` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `avg_conf` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _frontmatter_scalar

_Source area: `scripts/instinct-cli.py`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: _frontmatter_scalar**, write the expected behaviour down first in terms of `parsed_key`, `instinct_id`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.
