# docs-governance — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: combined_history_events

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: combined_history_events**, the concrete surface is `HEAD`, `--verify`, `combined_history_events`, `active_path`, `archive_path`, `active_text`, `read_utf8`, `archive_text`.

## Implementation unit: previous_history_events

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: previous_history_events** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `HEAD`, `--verify`, `--error-unmatch`, `previous_history_events`, `run_git`, `previous_events`, `history_archive`, `event_contents` must keep their documented meaning.

**Key specifics to preserve**

- `HEAD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--verify` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--error-unmatch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `previous_history_events` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `run_git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `previous_events` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `history_archive` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `event_contents` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `check_derived_history_index` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: check_derived_history_index

_Source area: `scripts/audit-docs.py`._

**Implementation unit: check_derived_history_index** is where this skill earns its keep: read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. The identifiers that pin it down are `--error-unmatch`, `check_derived_history_index`, `run_git`, `check_log`, `active_path`, `role_path`, `archive_path`, `history_archive`. Deterministic normalisation makes comparisons reproducible.

## Implementation unit: check_log

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: check_log**, the concrete surface is `HEAD`, `check_log`, `active_path`, `role_path`, `archive_path`, `history_archive`, `combined_history_events`, `active_events`.

## Implementation unit: parse_adr_status

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: parse_adr_status**, write the expected behaviour down first in terms of `?([a-z]+)`, `ADR_INLINE_SUCCESSOR_RE`, `parse_adr_status`, `inline_adr_successor`, `adr_identifier`, `indexed_adr_paths`, `index_text`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: inline_adr_successor

_Source area: `scripts/audit-docs.py`._

**Implementation unit: inline_adr_successor** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ADR_INLINE_SUCCESSOR_RE`, `inline_adr_successor`, `adr_identifier`, `indexed_adr_paths`, `index_text`, `markdown_link_targets`, `normalize_link_target`, `resolve_target`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: adr_identifier

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: adr_identifier**, the concrete surface is `adr_identifier`, `indexed_adr_paths`, `index_text`, `markdown_link_targets`, `normalize_link_target`, `resolve_target`, `relative_to`.

## Implementation unit: indexed_adr_paths

_Source area: `scripts/audit-docs.py`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. For **Implementation unit: indexed_adr_paths**, write the expected behaviour down first in terms of `indexed_adr_paths`, `index_text`, `markdown_link_targets`, `normalize_link_target`, `resolve_target`, `relative_to`, `collect_adr_sources`, `adr_dir`, then implement to that note. Deterministic normalisation makes comparisons reproducible.

## Implementation unit: collect_adr_sources

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: collect_adr_sources**, write the expected behaviour down first in terms of `collect_adr_sources`, `adr_dir`, `index_resolved`, `resolved_within_root`, `relative_to`, `is_file`, `read_utf8`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: report_unindexed_adrs

_Source area: `scripts/audit-docs.py`._

**Implementation unit: report_unindexed_adrs** is where this skill earns its keep: read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. The identifiers that pin it down are `report_unindexed_adrs`, `indexed_paths`, `relative_to`, `check_adr_lifecycle`, `adr_dir`, `statuses_supported`, `parse_adr_status`. Deterministic normalisation makes comparisons reproducible.

## Implementation unit: check_adr_lifecycle

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: check_adr_lifecycle**, write the expected behaviour down first in terms of `check_adr_lifecycle`, `adr_dir`, `statuses_supported`, `parse_adr_status`, `relative_to`, `inline_adr_successor`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `check_adr_lifecycle` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `adr_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `statuses_supported` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_adr_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `relative_to` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `inline_adr_successor` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: check_adr

_Source area: `scripts/audit-docs.py`._

Start **Implementation unit: check_adr** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `DEFAULT_ROLES`, `check_adr`, `adr_dir`, `role_path`, `adr_index`, `index_text`, `read_utf8`, `indexed_paths` must keep their documented meaning.

**Key specifics to preserve**

- `DEFAULT_ROLES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `check_adr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `adr_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `role_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `adr_index` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `index_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_utf8` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `indexed_paths` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `indexed_adr_paths` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `collect_adr_sources` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: check_test_ids

_Source area: `scripts/audit-docs.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: check_test_ids**, write the expected behaviour down first in terms of `TEST_ID_RE`, `TEST`, `check_test_ids`, `tests_file`, `role_path`, `relative_to`, `read_text`, `tests_text`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: check_orphans

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: check_orphans**, the concrete surface is `check_orphans`, `relative_to`, `all_text`, `read_text`, `as_posix`.
