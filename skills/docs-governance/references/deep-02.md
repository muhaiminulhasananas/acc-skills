# docs-governance — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: apply_custom_roles

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: apply_custom_roles**, the concrete surface is `apply_custom_roles`, `is_absolute`, `resolved_within_root`.

## Implementation unit: validate_role_targets

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: validate_role_targets**, the concrete surface is `validate_role_targets`, `resolved_within_root`, `adr_dir`, `is_dir`, `is_file`.

## Implementation unit: load_roles

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: load_roles** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Concretely, `DEFAULT_ROLES`, `IGNORED_DIRS`, `load_roles`, `mapping_loaded`, `load_custom_roles`, `apply_custom_roles`, `validate_role_targets`, `role_path` must keep their documented meaning.

## Implementation unit: role_path

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: role_path**, write the expected behaviour down first in terms of `IGNORED_DIRS`, `role_path`, `markdown_files`, `relative_to`, `resolved_within_root`, `is_file`, `read_utf8`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: markdown_files

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: markdown_files**, write the expected behaviour down first in terms of `IGNORED_DIRS`, `markdown_files`, `relative_to`, `resolved_within_root`, `is_file`, `read_utf8`, `event_contents`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: event_contents

_Source area: `scripts/audit-docs.py`._

**Implementation unit: event_contents** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ENTRY_RE`, `GIT_TIMEOUT_SECONDS`, `CompletedProcess`, `SubprocessError`, `event_contents`, `run_git`, `capture_output`, `resolve_within_root`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: run_git

_Source area: `scripts/audit-docs.py`._

**Implementation unit: run_git** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `GIT_TIMEOUT_SECONDS`, `CompletedProcess`, `SubprocessError`, `run_git`, `capture_output`, `resolve_within_root`, `resolved_within_root`, `resolve_target`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: resolve_within_root

_Source area: `scripts/audit-docs.py`._

**Implementation unit: resolve_within_root** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `resolve_within_root`, `resolved_within_root`, `resolve_target`, `check_markdown_links`, `skip_templates`, `relative_to`, `read_text`, `markdown_link_targets`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: resolve_target

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: resolve_target** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `resolve_target`, `resolve_within_root`, `check_markdown_links`, `skip_templates`, `relative_to`, `read_text`, `markdown_link_targets`, `normalize_link_target` must keep their documented meaning.

## Implementation unit: check_markdown_links

_Source area: `scripts/audit-docs.py`._

**Implementation unit: check_markdown_links** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `check_markdown_links`, `skip_templates`, `relative_to`, `read_text`, `markdown_link_targets`, `normalize_link_target`, `resolve_target`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: plausible_code_path

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: plausible_code_path**, the concrete surface is `IGNORED_REFERENCE_MARKERS`, `plausible_code_path`, `plausible_deletion_path`, `is_absolute`.

## Implementation unit: plausible_deletion_path

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: plausible_deletion_path** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `IGNORED_REFERENCE_MARKERS`, `plausible_deletion_path`, `is_absolute`, `check_spine_paths`, `role_path` must keep their documented meaning.

## Implementation unit: check_spine_paths

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: check_spine_paths** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `CODE_PATH_RE`, `check_spine_paths`, `role_path`, `source_text`, `read_utf8`, `without_fenced_code`, `plausible_code_path`, `resolve_within_root` must keep their documented meaning.

**Key specifics to preserve**

- `CODE_PATH_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `check_spine_paths` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `role_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_utf8` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `without_fenced_code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `plausible_code_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `resolve_within_root` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `relative_to` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: check_status_resurrection

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: check_status_resurrection**, write the expected behaviour down first in terms of `DOTALL`, `IGNORECASE`, `CODE_PATH_RE`, `check_status_resurrection`, `role_path`, `read_utf8`, `plausible_deletion_path`, `resolve_within_root`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.
