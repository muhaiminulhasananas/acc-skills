# Phases, Output Shape, Self-Check, Examples

Catalogue/rules: `references/catalogue-and-rules.md`.

## Phases

**0 — Read the plan.** Missing/empty → report and stop.
**1 — Decompose.** Step units in priority order: explicit numbering
(`## Step N`, `### Phase N`, `## N. ...`, top-level ordered list) → "Step"
column in a table → `---`-separated blocks with verb-led headings → each H2
as one step. Per step extract `id` (1-based), `title` (≤80 chars), `intent`
(1–3 sentences), `tags`.
**2 — Classify.** Primary tag by precedence/overrides → command. Carried →
Phase 3. Fails closed → `BLOCKED — <command> cannot carry plan scope` plus
exact documented manual form (PR number/URL, path, or pattern from the step
when present).
**3 — Compress** task description per the rules (marker, acceptance,
inherited out-of-scope only, 200–600 chars, one line, escaped quotes,
untrusted-text screen).
**4 — Output** (below). **5 — Self-check** before emitting (below).

## Output shape

Header: plan path, step count, scope, emitted/blocked counts. Steps
overview table (`# | Title | Tags | Command | Status`) listing **every**
step regardless of `--scope`. Per-step blocks (count follows `--scope`):
title (with `(blocked)` suffix where applicable), intent, tags, command
rationale, then either a bash block with the emitted command or a text block
with the BLOCKED line and manual form. Final Batch execution block
aggregates emitted commands in order for one paste; blocked steps excluded
and listed above it with manual notes. Overview-only mode: no per-step
blocks, no Batch block.

## Self-check (run before emitting)

- [ ] Every command from the catalogue; no legacy shims, no `/orchestrate`
      or `/ecc:orchestrate` anywhere in output.
- [ ] Emitted commands all scope-carrying; descriptions start with
      `[Plan: <path>#step-<id>]`, include 1–3 acceptance items; out-of-scope
      only when inherited.
- [ ] Quoted descriptions single-line, double-quoted, `\"` escaped,
      200–600 chars, no secret/destructive/exfiltration/injection content.
- [ ] No invented `--mode`/`--gate`/`--agents=` flags.
- [ ] Non-carrying steps BLOCKED with exact manual form; none in Batch.
- [ ] Emitted/blocked counts match per-step statuses.
- [ ] Overview lists all steps; detail-block count matches `--scope`.

## Edge cases

- **No clear steps:** H2/H3 splitting first; still ambiguous → report "no
  structured steps detected" with the document outline, ask user to confirm
  running by outline. Lack of numbering alone is not a skip condition.
- **Large plan (>1500 lines):** overview-only mode — overview table only,
  ask user to narrow with `--scope`; skip detail and Batch blocks.
- **Step too broad** ("complete all backend work"): don't force one command;
  propose splitting into N.a/N.b with a concrete split.
- **All steps blocked:** say so explicitly at the top, keep overview with
  manual notes, skip Batch. Valid result: the plan maps to commands without
  scoped arguments.
- **Dry run:** decomposition + rationale only; emitting commands defeats it.

## Examples

**Feature+security+db (emitted).** "Encrypt sensitive UserProfile fields":
tags impl, security, db → impl wins by override; `/orch-add-feature` with
description carrying EncryptedString SQLAlchemy type, AES-GCM migration of
`birth_datetime`/`location`, key from env var; acceptance: roundtrip tests,
alembic upgrade/downgrade clean on empty DB, no plaintext after migrate;
out-of-scope inherited (cross-tenant sharing). Rationale notes security and
schema concerns travel in the description for the command's own pipeline.

**Fix (emitted).** "Fix the poller crash on empty NWS response" → fix →
`/orch-fix-defect` with acceptance: failing regression test reproduces,
fix passes it, diff reviewed for error-handling gaps.

**Test (fails closed).** "Add tests for the parser" → test →
`BLOCKED — /test-coverage cannot carry plan scope; run manually if wanted:
/test-coverage`, excluded from Batch. Contrast impl+test creating a
deliverable, which emits.

**Build-verb.** "Build a new authentication API" → impl (feature verb);
"Fix CI compile error" → build, fails closed, manual `/build-fix`.

## Notes

Generative only — never invoke any command from inside the skill. Argument
forms derive from command files; on drift fix the skill (registry test
enforces). Match the plan document's language in task descriptions. No
"Co-Authored-By" lines or emoji unless the user asks.
