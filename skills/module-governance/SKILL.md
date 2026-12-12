---
name: module-governance
description: Set up or maintain a business module's local agent instructions, domain-context links, and interface ownership when implementing a new module or changing its responsibilities — reusing project-level rules instead of duplicating them. Use for new modules and confirmed boundary changes, not ordinary bug fixes or styling.
---

# Module Governance

A module needs local working rules only where it genuinely differs from the project: its responsibilities, state ownership, public interface, and verification entry points. This skill connects those local rules to the project's existing glossary, contracts, and decisions — it is orchestration, not a documentation generator and not a second architecture methodology.

## When it applies — and when it doesn't

Applies: implementing a new business module; documenting an existing one on request; a confirmed responsibility/boundary change needing local instructions updated.

Doesn't: ordinary bug fixes, styling, internal refactors with unchanged boundaries, a new directory/component inheriting parent conventions, or read-only design discussion/audit (inspect and report; create nothing). Triggering this skill grants no permission for unrelated code, commits, or business decisions.

## Workflow

### 1. Discover the boundary before writing anything
Read project and ancestor instruction files, the project map, requirements, relevant code, and contracts. Establish: responsibilities, explicit non-responsibilities, state/data ownership, actual consumers. A directory name does not establish a bounded context. Surface material ambiguities (who owns this state? is this rule ours or theirs?) instead of inventing business rules to fill a template. For boundary *changes*, analyse impact on consumers first, under whatever read-only/approval constraints that analysis carries.

### 2. Separate global from local
- Project-level instructions own global constraints, module navigation, cross-module collaboration rules.
- A local instruction file (in whatever surface the harness actually reads — `AGENTS.md`, `CLAUDE.md`, or equivalent; don't maintain two copies) owns only module-specific additions. Local rules may tighten, never waive, project rules.
- If parent instructions already cover the module and nothing local is missing, link and stop — a redundant local file is future drift. Don't claim nested instruction files auto-load unless the harness really does that.

### 3. Reuse existing knowledge owners
Link, don't copy:

| Information | Owner |
|---|---|
| Domain terms and concept relationships | Existing glossary/context doc |
| Hard-to-reverse decisions and rationale | ADR/decision log |
| Cross-boundary machine-checkable interfaces | Contract definitions |
| Navigation and doc lifecycle | Project map/status (see `living-docs-governance`) |
| Consumer impact of a boundary change | Change-impact analysis |

Terminology lives in the glossary, not in the instruction file. Frontend and backend of one business context can share a glossary; UI working rules may be local without spawning a glossary per page.

### 4. Maintain only what's authorised
Within the requested module work, write the smallest missing local rules and confirmed context entries. No empty files to satisfy a two-file quota. If implementation doesn't exist yet, label the boundary "confirmed design, code unverified" — prose alone never proves doc/code consistency. New top-level artifacts follow the project's existing approval convention.

### 5. Verify meaning and links
- Compare each claimed owner, interface, and constraint against code and contracts; report contradictions for the owner to resolve rather than rewriting rules to match an accidental implementation.
- Resolve relative links from each referencing document's directory (not the shell's cwd) and check they land on the intended owner — an existing same-named file can still be the wrong target.
- Run the project's docs/link audit if one exists, scoped to the module, and confirm it actually scanned the changed files. If no audit exists or a target is excluded, report it as unverified. Passing business tests proves nothing about links.

## Examples

- **"Implement an inventory module"** → discover boundary, add local rules only for new constraints, reuse glossary + API contract, link from project map, verify links and code.
- **"Should payments be its own module?"** → options and evidence only; no files, no implied approval.
- **"Fix the inventory badge colour"** → fix it; generate no governance documents.
- **"Audit module docs"** → read-only audit; a missing local file is a finding, not permission to create it.

## Verification gate

- [ ] Boundary (responsibilities, non-responsibilities, state ownership, consumers) evidenced from code/contracts, ambiguities surfaced.
- [ ] Local rules contain only module-specific additions; no duplicated global rules, glossary, contracts, or ADR bodies.
- [ ] Single instruction surface per module; harness loading behaviour stated accurately.
- [ ] Links resolve from their documents' directories to the correct owners; audit run or unverified items named.
- [ ] Delivery report lists canonical paths, scope, changes, verification evidence, open ownership questions.

## Pitfalls

- Mandatory instruction/context file pair for every folder or page.
- Copying global constraints locally, where they will silently go stale.
- Treating documentation checks as proof the module works.
- Inventing domain rules to complete a template.
- Installing hooks or claiming automatic loading without real harness wiring.
