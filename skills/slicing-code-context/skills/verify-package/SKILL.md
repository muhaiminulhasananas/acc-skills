---
name: slicing-verify-package
description: "Phase 4 of slicing-code-context: run the verification gate on the slice (every symbol re-checked against the files on disk with scripts/slice_check.py), then write the slice manifest. Use last, after expand-trim; nothing ships unverified."
---

# Phase 4 — Verify–Package

Prove the slice is real, then package it as the manifest the coding agent will actually read. A slice that has not passed verify is a draft, not a slice — say so in the file header until it passes.

## Inputs

- Phase 3 return (included ranges, dropped list, estimated tokens, budget) and the run record (task, tier, MAP.md). On quick tier, phase 3 is skipped: the included ranges come straight from the phase 2 map (anchor files and anchor symbol ranges only), and the dropped list is whatever the map excluded.

## Steps

1. **Write the draft manifest** from `references/slice-manifest-template.md` to `~/workspace/slices/<task-slug>/SLICE.md`: task, tier, budget, included ranges with reasons, dropped list, what was not checked.
2. **Run the deterministic checker:** `python3 ~/.claude/skills/slicing-code-context/scripts/slice_check.py ~/workspace/slices/<task-slug>/SLICE.md`. It checks, without any model call: every listed file exists; every listed symbol appears in its file; line ranges are inside the file; estimated tokens are recomputed from bytes. Fix what it flags — never edit the checker to make a failing slice pass.
3. **Spot-check by hand (2–4 probes):** pick the anchor and one hop-1 caller and one hop-1 callee; open each listed range with `muse.read` and confirm the symbol is really there and the range covers its full body. If a range cuts a function body in half, extend the range and re-run the checker.
4. **Repair loop, max 2 attempts.** If the checker or a probe fails twice, keep the fuller slice (restore the cut items that failed), mark the manifest "UNVERIFIED — kept fuller slice", and tell the user instead of trimming harder.
5. **Stamp the manifest VERIFIED** (or UNVERIFIED with the reason), with the checker's output pasted in the verification section. Report the summary in chat: files included, estimated tokens vs budget, files/symbols dropped, what was not checked.

## Return schema (final report)

```json
{
  "manifest": "~/workspace/slices/<task-slug>/SLICE.md",
  "verified": true,
  "files_included": 0,
  "symbols_included": 0,
  "estimated_tokens": 0,
  "budget_tokens": 12000,
  "dropped_count": 0,
  "checker_output": "<verbatim output of slice_check.py>",
  "not_checked": ["<item>", "..."]
}
```

## Rules

- Never claim what wasn't run or seen. A manifest entry with no verified `file:line` is UNVERIFIED and does not go in the slice.
- Never present a quick-tier slice as verified beyond its tier: the manifest states the tier, and quick-tier manifests carry the line "quick tier — anchors only, no transitive check".
- No secrets in the manifest: no passwords, tokens, API keys, or PINs. If kept code references a secret, list the reference name only.
- The manifest lives under `~/workspace/slices/<task-slug>/`, never in `/tmp` and never in chat alone. Chat gets the summary; the manifest is the durable copy.
