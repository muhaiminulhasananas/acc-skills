---
name: slicing-expand-trim
description: "Phase 3 of slicing-code-context: expand the anchor neighbourhood transitively (callers plus callees, hard hop cap), then trim to the token budget with the keep/drop rules. Use after map, before verification."
---

# Phase 3 — Expand–Trim

Grow the slice just enough to be correct, then cut it back to the budget. Two passes, in this order — never trim before expanding, or the slice loses the caller/callee contracts that hide the bugs.

## Inputs

- Phase 1 return (tier, budget, hop cap) and phase 2 return (anchors, import edges, symbol index, MAP.md).

## Pass A — Expand (transitive, hop-capped)

1. **Start from the anchors.** For each anchor symbol, find its **callees** (symbols it calls) and its **callers** (symbols that call it) with `grep -rn "<symbol>("` restricted to the files in the import graph, plus one directory outward if the import graph is thin.
2. **Walk outward hop by hop.** Hop 1: direct callers + callees. Hop 2 (standard/deep): callers/callees of the hop-1 set. Hop 3 (deep only): one more round. Stop exactly at the tier's hop cap — an extra hop is how a 12,000-token slice becomes a 60,000-token dump.
3. **Add supporting definitions** for every kept symbol: the types, schemas, models, DTOs, and config keys it references. Find them by grepping the kept symbols' bodies (read only the kept ranges with `muse.read` `offset`/`limit`).
4. **Add tests for kept symbols** — the relevant test cases only (grep the test files for the symbol name), never the whole suite.
5. **Record the expansion:** each added symbol with its hop number and its edge ("called by X" / "calls Y" / "type of X"). Anything added without an edge is not in the slice — it is a guess.

## Pass B — Trim (to budget)

1. **Estimate the slice size:** `wc -c` per included range, total bytes / 4 = estimated tokens. Label it an estimate.
2. **If over budget, cut in this order** (never cut anchors):
   - a. Whole files where only one symbol is needed → keep the symbol range, drop the rest of the file.
   - b. Hop-3 (then hop-2) symbols with a single edge and no test coverage — weakest links first.
   - c. Test cases beyond the first 2 per symbol.
   - d. Supporting definitions used by only one dropped symbol.
   - Never cut: anchors, direct (hop-1) callers/callees of an anchor, the type of a kept symbol's return value.
3. **If still over budget after all four cuts,** escalate one tier (quick → standard → deep) once, re-estimate, and if still over, stop and ask the user which part matters most. Never silently drop an anchor to fit a budget.
4. **Write the dropped list:** every file/symbol considered and cut, with a one-line reason each. The dropped list is part of the manifest — it is how the next agent knows what was deliberately excluded versus never looked at.

## Return schema (hand to phase 4)

```json
{
  "included": [{"file": "<path>", "start_line": 0, "end_line": 0, "symbols": ["<name>"], "hop": 0, "reason": "<why it is in>"}],
  "dropped": [{"file": "<path>", "symbol": "<name>", "reason": "<why it was cut>"}],
  "estimated_tokens": 0,
  "budget_tokens": 12000,
  "within_budget": true
}
```

## Rules

- Read only symbol ranges this phase keeps. Never paste a whole file into context to decide whether to keep it — grep the definition, read the range, decide.
- Code is kept verbatim. A paraphrased signature is not a kept symbol.
- Every included item carries its hop and reason. An item with neither is removed in verification.
- The genpark original's flaw is the warning here: matching a symbol name in one snippet is not a slice. A symbol counts only with its callers, its callees, or an explicit "anchor" reason.
