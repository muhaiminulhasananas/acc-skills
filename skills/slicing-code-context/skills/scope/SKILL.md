---
name: slicing-scope
description: "Phase 1 of slicing-code-context: turn the coding task into anchors (files, symbols, error text), pick the effort tier and token budget, and set stop conditions. Use when a slicing run starts, before any file is mapped."
---

# Phase 1 — Scope

Turn the task into something sliceable: anchors, a tier, a budget, and stop conditions. Nothing is read in full here — this phase only decides what the next phases will look at.

## Inputs

- The task as the user stated it (one line, verbatim).
- The repo root (default: the current working directory; ask only if it is genuinely ambiguous).
- Anything durable memory already knows about this codebase (`muse.memory_search` first — ShopExample model, ExampleApp structure — so the slice doesn't re-derive what is already known).

## Steps

1. **Restate the task in one line.** If the task names a file, function, route, or error, that is anchor #1. If it names only a symptom ("toggle does nothing"), list the 2–4 most likely anchor candidates and mark them CANDIDATE, not confirmed.
2. **Extract anchors.** Each anchor is one of:
   - a symbol: `function/class/route name` (exact spelling from the task or from a first grep — never guessed);
   - a file path (exact, from the task or from `ls`);
   - an error text or stack-trace line (verbatim, with the `file:line` it points to).
   - Record each anchor with its source: "user-named", "grep hit", or "memory".
3. **Pick the tier** from the main skill's table (quick / standard / deep). Default standard. Quick only when there are 1–2 obvious anchors; deep only for refactors, unfamiliar codebases, or cross-cutting changes.
4. **Set the budget** (estimated tokens): quick ≤ 4,000; standard ≤ 12,000; deep ≤ 25,000. Record the tier and budget in the run record.
5. **Set stop conditions** and write them down:
   - If the anchor neighbourhood alone exceeds the budget, escalate one tier, once. If it still exceeds, stop and ask the user which part matters most — never silently drop anchors.
   - If no anchor can be confirmed by grep (zero hits), stop and report "no anchor found" with the exact queries tried — do not guess a file.
   - Max 3 grep rounds to confirm anchors. After that, report what was tried.

## Return schema (hand to phase 2)

```json
{
  "task": "<one line, verbatim>",
  "tier": "quick | standard | deep",
  "budget_tokens": 4000,
  "anchors": [
    {"kind": "symbol | file | error", "value": "<exact>", "source": "user-named | grep | memory", "status": "confirmed | candidate"}
  ],
  "repo_root": "<path>",
  "stop_conditions": ["<condition>", "..."]
}
```

## Rules

- Never read a whole file in this phase. `grep`/`ls` only.
- Never invent an anchor. An anchor with no source is not an anchor.
- Never claim a token count — budgets are estimates (`wc -c / 4`), labelled as such.
