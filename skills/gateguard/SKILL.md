---
name: gateguard
description: A fact-forcing gate before edits — the first edit/write/destructive command on a target is paused until the agent states concrete facts (who imports this, what schema/data it touches, the user's exact instruction), then proceeds. Use when configuring a pre-action hook, exempting paths, or handling first-touch denials in an agent workflow. Improves quality by forcing investigation before mutation.
---

# GateGuard: Facts Before Edits

Agents edit too early: they open a file, pattern-match a fix, and change
code whose callers, data shape, and actual instruction they never checked.
GateGuard inserts one deliberate pause — the first mutation attempt on a
target is denied until the agent presents concrete facts, after which the
retry proceeds. The denial is not punishment; it is a forcing function for
the investigation that should have happened anyway.

## How the gate works

- **First edit per file**: before editing, state (1) what imports/uses this
  file, (2) the relevant data schema or interface it must keep honouring,
  (3) the user's instruction verbatim, and how this change serves it.
- **First new file**: state why it must exist, what existing module it
  belongs with (or why none fits), and who will call it.
- **Destructive commands** (deletes, force-pushes, drops, mass rewrites):
  gated every time, not once — state exactly what will be destroyed, what
  depends on it, and the recovery path.
- **Routine commands**: gated once per session at most; friction must stay
  proportional to risk or users disable the gate entirely.

Facts must be concrete and checkable — names of importers found by search,
the actual schema fields, the quoted instruction. "I understand the
codebase" is not a fact. If a fact can't be produced, that is the signal to
investigate before editing, which is the gate working as intended.

## Configuring it

Implement as a pre-tool hook in your agent harness: intercept edit/write/
shell tools, check whether the target has been "cleared" this session, deny
with a prompt listing the required facts, and clear the target once the
agent retries with facts presented. Practical controls:

- **Exemptions** for paths where the gate adds no value (generated files,
  lockfiles, scratch dirs) via glob patterns — keep the list short and
  reviewed; every exemption is a hole.
- **Graduated strictness**: full gate on source, lighter on docs/tests,
  off in throwaway sandboxes.
- **Kill switch**: an environment variable to disable entirely, for
  emergencies and for measuring the gate's effect.
- **Metrics**: log denials, facts presented, and whether the subsequent
  edit changed from the first attempt — that delta is the gate's value.

## Edge cases to handle deliberately

- **Parallel batches**: if one call edits several files, gate each new
  target; partial application must not leave a half-edited tree when one
  file is denied. Prefer denying the batch with the full fact list.
- **Already investigated**: credit prior search in the session — if the
  agent already read the importers, the facts are present; don't force
  theatre.
- **Comment/whitespace-only edits**: low risk; a lighter gate (or none) is
  reasonable, but decide explicitly.
- **Sensitive targets** (auth, billing, migrations, secrets handling):
  always full gate, no exemptions, destructive rules apply.
- **Path identity**: canonicalise paths (symlinks, relative vs absolute) so
  the same file can't be re-gated or, worse, bypass by aliasing.

## Anti-patterns

- Facts copied from the file being edited without checking callers.
- Gating reads as well as writes; investigation must stay free.
- Exemption lists that grow until the gate covers nothing important.
- Treating denial as failure to route around (renaming files, using shell
  redirection to dodge the edit tool) instead of a prompt to investigate.

## Example

Agent attempts to edit `billing/tax.ts`. Gate denies: list importers,
schema, instruction. Agent searches: three importers, one assumes rates in
percent not fractions; instruction was "fix rounding on invoices". The
retry edits with that constraint honoured — a bug the first attempt would
have shipped.

## Verification gate

Gate demonstrably denies a first-touch edit, accepts a retry with concrete
facts, exempts only listed paths, always gates destructive commands, and
can be disabled via the kill switch. Metrics show denials leading to
changed edits, not just delays.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- GateGuard — Fact-Forcing Pre-Action Gate
- When to Activate
- Core Concept
- Evidence
- Gate Types
- Edit / MultiEdit Gate (first edit per file)
- Write Gate (first new file creation)
- Questions fit the change
- Questions by target class
- Destructive Bash Gate (every destructive command)
- Routine Bash Gate (once per session)
- Parallel Batches and Partial Application
- What Counts as Already Done
- Order of checks
- Sensitive targets
- Hard-linked targets
- Prior-search credit
- Comment and whitespace-only edits
- Same-turn sibling creation collapse
- Canonical path keys
- In-session counters
- Compatibility and limits
- Quick Start
- Option A: Use the ECC hook (zero install)
- Option B: Full package with config
- Anti-Patterns
- Best Practices
- Related Skills
