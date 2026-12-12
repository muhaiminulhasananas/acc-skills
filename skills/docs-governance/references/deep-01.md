# docs-governance — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Documentation Governance Router

_Source area: `SKILL.md`._

Start **Documentation Governance Router** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## When to Activate

_Source area: `SKILL.md`._

Start **When to Activate** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Role Contract

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. For **Role Contract**, write the expected behaviour down first in terms of `.governance/docs-map.json`, `references/artifact-role-contract.md`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Intent Routing

_Source area: `SKILL.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Intent Routing**, write the expected behaviour down first in terms of `living-docs-governance`, `architecture-decision-records`, `ai-regression-testing`, `loop-design-check`, `TEST`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Read-Only Audit

_Source area: `SKILL.md`._

Start **Read-Only Audit** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `spine`, `context`, `adr`, `artifacts`, `modules`, `full`, `--module`, `AGENTS.md` must keep their documented meaning.

## When to Use

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. For **When to Use**, write the expected behaviour down first, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## How It Works

_Source area: `SKILL.md`._

Start **How It Works** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Examples

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Examples**, the concrete surface is `living-docs-governance`, `architecture-decision-records`, `--scope artifacts`, `--scope adr`, `--scope`.

## Boundaries

_Source area: `SKILL.md`._

**Boundaries** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Procedure**

1. Record each observation with its source and time.
2. Classify findings against the criteria, not by gut feel.
3. Keep unverified claims labelled as unverified.
4. End with a decision, owners and next steps.
5. State the scope and the criteria before collecting evidence.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: Report

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. For **Implementation unit: Report**, write the expected behaviour down first in terms of `WARN`, `ValueError`, `RuntimeError`, `resolved_within_root`, `read_utf8`, `read_text`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: diagnostic

_Source area: `scripts/audit-docs.py`._

**Implementation unit: diagnostic** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ValueError`, `RuntimeError`, `UnicodeError`, `resolved_within_root`, `read_utf8`, `read_text`, `load_custom_roles`, `mapping_path`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: resolved_within_root

_Source area: `scripts/audit-docs.py`._

**Implementation unit: resolved_within_root** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ValueError`, `RuntimeError`, `UnicodeError`, `resolved_within_root`, `read_utf8`, `read_text`, `load_custom_roles`, `mapping_path`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: read_utf8

_Source area: `scripts/audit-docs.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: read_utf8**, the concrete surface is `UnicodeError`, `read_utf8`, `read_text`, `load_custom_roles`, `mapping_path`, `mapping_present`, `is_symlink`, `mapping_source`.

## Implementation unit: load_custom_roles

_Source area: `scripts/audit-docs.py`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Implementation unit: load_custom_roles**, write the expected behaviour down first in terms of `UnicodeError`, `load_custom_roles`, `mapping_path`, `mapping_present`, `is_symlink`, `mapping_source`, `resolved_within_root`, `is_file`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.
