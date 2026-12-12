# docs-governance — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: normalize_link_target

_Source area: `scripts/markdown_links.py`._

Start **Implementation unit: normalize_link_target** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `EXTERNAL_URI_RE`, `normalize_link_target`, `is_unc_path` must keep their documented meaning.

## Command and environment surface of markdown_links.py

_Source area: `scripts/markdown_links.py`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Command and environment surface of markdown_links.py**, the concrete surface is `EXTERNAL_URI_RE`, `IGNORECASE`, `INLINE_LINK_START_RE`, `LINK_TITLE_RE`, `REFERENCE_DEFINITION_RE`, `REFERENCE_USAGE_RE`.

**Key specifics to preserve**

- `EXTERNAL_URI_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `IGNORECASE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `INLINE_LINK_START_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LINK_TITLE_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REFERENCE_DEFINITION_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REFERENCE_USAGE_RE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: AuditReport

_Source area: `scripts/module_audit.py`._

**Implementation unit: AuditReport** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `AuditReport`, `TypeVar`, `LinkChecker`, `skip_templates`, `carrier_candidates`, `check_modules`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: LinkChecker

_Source area: `scripts/module_audit.py`._

**Implementation unit: LinkChecker** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `LinkChecker`, `skip_templates`, `carrier_candidates`, `check_modules`, `resolve_source`, `read_source`, `check_links`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: carrier_candidates

_Source area: `scripts/module_audit.py`._

Separate gathering evidence from judging it. For **Implementation unit: carrier_candidates**, write the expected behaviour down first in terms of `LinkChecker`, `carrier_candidates`, `check_modules`, `resolve_source`, `read_source`, `check_links`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: check_modules

_Source area: `scripts/module_audit.py`._

**Implementation unit: check_modules** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `AGENTS`, `LinkChecker`, `check_modules`, `resolve_source`, `read_source`, `check_links`, `is_absolute`, `is_dir`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Command and environment surface of module_audit.py

_Source area: `scripts/module_audit.py`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of module_audit.py**, write the expected behaviour down first in terms of `AGENTS`, `CONTEXT`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Documentation Artifact-Role Contract

_Source area: `references/artifact-role-contract.md`._

**Documentation Artifact-Role Contract** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Role Registry

_Source area: `references/artifact-role-contract.md`._

**Role Registry** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `constitution`, `CLAUDE.md`, `map`, `CLAUDE_MAP.md`, `status`, `PROJECT_STATUS.md`, `history`, `PROJECT_LOG.md`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Mapping File

_Source area: `references/artifact-role-contract.md`._

**Mapping File** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `.governance/docs-map.json`, `AGENTS`, `adr_dir`, `adr_index`, `docs/architecture.md`, `docs/roadmap.md`, `docs/decisions.md`, `docs/architecture/decisions/README.md`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Progressive Adoption

_Source area: `references/artifact-role-contract.md`._

**Progressive Adoption** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Audit Contract

_Source area: `references/artifact-role-contract.md`._

Separate gathering evidence from judging it. For **Audit Contract**, write the expected behaviour down first in terms of `HEAD`, `--module`, `modules`, `full`, `AGENTS.md`, `CONTEXT.md`, `scheme://`, `data`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.
