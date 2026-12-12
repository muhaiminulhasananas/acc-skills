# docs-governance — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: check_spine

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: check_spine**, the concrete surface is `check_spine`, `role_path`, `check_spine_paths`, `check_status_resurrection`, `check_log`, `check_context`.

## Implementation unit: check_context

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: check_context**, the concrete surface is `check_context`, `role_path`, `check_artifacts`, `markdown_files`, `check_markdown_links`.

## Implementation unit: check_artifacts

_Source area: `scripts/audit-docs.py`._

Friction should be proportional to risk: pause once before the first mutation of a target to force concrete facts, gate destructive commands every time, and keep reads completely free so investigation is never discouraged. Applied to **Implementation unit: check_artifacts**, the concrete surface is `--root`, `--scope`, `--module`, `ArgumentParser`, `check_artifacts`, `role_path`, `markdown_files`, `check_markdown_links`.

## Implementation unit: main

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: main**, the concrete surface is `--root`, `--scope`, `--module`, `--log-threshold`, `ArgumentParser`, `add_argument`, `parse_args`, `is_dir`.

## Command and environment surface of audit-docs.py

_Source area: `scripts/audit-docs.py`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of audit-docs.py**, write the expected behaviour down first in terms of `--error-unmatch`, `--log-threshold`, `--module`, `--root`, `--scope`, `--verify`, `ADR_INLINE_SUCCESSOR_RE`, `ADR_TARGET_RE`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Implementation unit: without_fenced_code

_Source area: `scripts/markdown_links.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: without_fenced_code**, the concrete surface is `without_fenced_code`, `fence_character`, `fence_length`, `in_comment`, `after_blank`.

**Key specifics to preserve**

- `without_fenced_code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fence_character` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fence_length` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `in_comment` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `after_blank` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _is_escaped

_Source area: `scripts/markdown_links.py`._

Separate gathering evidence from judging it. For **Implementation unit: _is_escaped**, write the expected behaviour down first in terms of `start`, `closing`, `<!--`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: _html_comment_end

_Source area: `scripts/markdown_links.py`._

Start **Implementation unit: _html_comment_end** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `start`, `closing`, `<!--`, `previous_line` must keep their documented meaning.

## Implementation unit: without_inline_code_and_html_comments

_Source area: `scripts/markdown_links.py`._

Separate gathering evidence from judging it. For **Implementation unit: without_inline_code_and_html_comments**, write the expected behaviour down first in terms of `<!--`, `-->`, `<!-->`, `<!--->`, `_html_comment_end`, `\\<!--`, `CommonMark`, `without_inline_code_and_html_comments`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: inline_link_targets

_Source area: `scripts/markdown_links.py`._

Separate gathering evidence from judging it. For **Implementation unit: inline_link_targets**, write the expected behaviour down first in terms of `INLINE_LINK_START_RE`, `inline_link_targets`, `saw_closing`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: normalize_reference_label

_Source area: `scripts/markdown_links.py`._

Separate gathering evidence from judging it. For **Implementation unit: normalize_reference_label**, write the expected behaviour down first in terms of `REFERENCE_DEFINITION_RE`, `REFERENCE_USAGE_RE`, `normalize_reference_label`, `reference_link_targets`, `definition_matches`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: reference_link_targets

_Source area: `scripts/markdown_links.py`._

**Implementation unit: reference_link_targets** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `REFERENCE_DEFINITION_RE`, `REFERENCE_USAGE_RE`, `reference_link_targets`, `definition_matches`, `normalize_reference_label`, `markdown_link_targets`, `without_inline_co`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: markdown_link_targets

_Source area: `scripts/markdown_links.py`._

**Implementation unit: markdown_link_targets** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `LINK_TITLE_RE`, `markdown_link_targets`, `without_inline_code_and_html_comments`, `without_fenced_code`, `inline_link_targets`, `reference_link_targets`, `normalize_link_target`, `is_unc_path`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `LINK_TITLE_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `markdown_link_targets` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `without_inline_code_and_html_comments` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `without_fenced_code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `inline_link_targets` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reference_link_targets` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `normalize_link_target` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_unc_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _without_title

_Source area: `scripts/markdown_links.py`._

Start **Implementation unit: _without_title** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `LINK_TITLE_RE`, `EXTERNAL_URI_RE`, `normalize_link_target`, `is_unc_path` must keep their documented meaning.
