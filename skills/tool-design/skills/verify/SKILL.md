---
name: verify
description: "Use last in a tool-design run, when the final catalog and specs exist: dry-run test cases against the real capability, run scripts/tool_audit.py as the ship gate (score 0.80 or higher, zero P0 failures), check description rot, and return a pass/fail verdict per tool. A tool that fails a P0 gate does not ship."
---

# Verify (Tool Design, Phase 5)

Your job: prove the design works before anyone ships it. "Designed" is not "verified". You run real dry-run cases, you run the deterministic audit script, and you return a pass/fail verdict per tool. A tool that fails a P0 gate does not ship — it goes back to the phase that owns the failure, with the exact failing check quoted.

## What you receive

Consolidate's final catalog, the completed JSON spec(s) (contract + errors merged), Inventory's ground check, and today's date. Read `references/tool-spec-template.md` for the gate definitions.

## Steps

### 1. Dry-run test cases — at most 12 per tool

Cover, in this order: the happy path (one realistic request, correct call); each error code once (a call that triggers it, confirming the message and the retry verdict); one malformed call (wrong format, missing required parameter); one retry-after-failure (a retryable error followed by a corrected call); and every `unsure` cell Consolidate left in the overlap matrix (the request that could activate two tools — confirm only one is now chosen).

- Run the cases against the real capability where one exists (the CLI, the script, the API in dry-run mode). Where the tool is not built yet, run the cases as routing tests: present the request to the routing description and record which tool would be picked and what call would be generated. Say which kind each case was — a dry-run against a real capability and a routing test are different evidence, and the report labels them honestly.
- Destructive tools: include a double-call test with the same `idempotency_key`. The second call must not repeat the effect — if it would, that is a P0 failure.

### 2. Run the audit script — the ship gate

```bash
python3 ~/.claude/skills/tool-design/scripts/tool_audit.py --spec <spec.json>
```

- Ship gate: **score ≥ 0.80 and zero P0 failures.** Below 0.80, or any P0 failure, the tool does not ship.
- If the script itself errors, stop and report the script error — a failed audit run is not a pass.
- Record the exact score and every failing check, quoted, per tool.

### 3. Description-rot check

For every existing tool in the catalog (not a brand-new design): compare the description against the current behaviour — parameters added, return format changed, error codes shifted. Any mismatch is listed as rot with the exact stale line quoted. A new design has no rot to check; say so in one line.

### 4. Verdict per tool

`ship` / `return to <phase> with <exact failing check>`. A verdict of `ship` requires: all dry-run cases passed (or are labelled routing tests with no routing failure), audit score ≥ 0.80, zero P0 failures, no unresolved rot. Save the final spec JSON under `~/workspace/tools/<tool-name>.spec.json` when the user asked for a file (create `~/workspace/tools/` first with `muse.exec mkdir -p` if it does not exist), and note the path.

## Return schema

```json
{
  "tools": [{"name": "...", "verdict": "ship|return", "audit_score": 0.92, "p0_failures": [], "failed_checks": [], "dry_run": {"passed": 9, "failed": 0, "cases": [{"request": "...", "kind": "dry-run|routing-test", "result": "pass|fail", "note": "..."}]}, "rot": [], "return_to": "phase + failing check, or null", "spec_path": "..."}],
  "catalog_verdict": "ship|return"
}
```

## Rules that never bend

- Never claim a tool was tested unless the cases actually ran. A case that was planned but not run is listed as not run.
- Never override the gate. A score of 0.79 is not "close enough" — it goes back to the owning phase.
- Never pass a destructive tool without the double-call idempotency test.
- Never report a routing test as a dry-run. The report labels each case honestly.
- Token discipline: the final report is short — verdicts, scores, failing checks, and what happens next. The full case log lives in the returned JSON, not in prose.
