---
name: improve-codebase-architecture-scanning
description: Phase 2 of improve-codebase-architecture — walk the scoped code with fresh context, note where understanding or testing hurts, and apply the deletion test.
---

# Scanning (Improve Codebase Architecture, Phase 2)

Walk the codebase. Do not follow rigid heuristics; explore organically and note where you experience friction. Use the vocabulary from the main skill exactly: module, interface, depth, seam, adapter, leverage, locality.

## Inputs

- Scoping's verdict: scope paths, hot spots, glossary nouns, ADRs.
- The repo path.

## Steps

1. **Read, don't grep blindly.** Use `muse.read` for the modules in scope and `muse.exec` (`git diff --stat`, `find`, `wc -l`, import/call graphs via `grep`) to see size and coupling. Start at the hot spots.
2. **Note friction, in five forms:**
   - Understanding one concept requires bouncing between many small modules.
   - A module is **shallow**: its interface is nearly as complex as its implementation.
   - Pure functions were extracted just for testability, but the real bugs hide in how callers use them (no **locality**).
   - Tightly-coupled modules **leak across their seams** (one module's internals shape another's behaviour).
   - A part is untested, or hard to test through its current interface.
3. **Apply the deletion test to each suspicion.** Would deleting this module concentrate its complexity behind a smaller interface, or just spread it across the callers? Keep only "concentrates". Drop the rest and say, in one line each, why they were dropped.
4. **Check the seam count.** One adapter on a seam = hypothetical; two adapters = real. A seam with no adapter and no second implementation is a candidate for collapse, not deepening — note it as such.

## Return contract

Return to the coordinator, in a few lines:

- `friction:` one line per finding — the module(s), the friction form, the files involved.
- `passed_deletion_test:` the findings that passed, with the one-line reason.
- `dropped:` the suspicions that failed the deletion test, one line each on why.
- `seams:` notable seams and their adapter counts.

## Rules

- Explore, don't audit by checklist. A checklist finds style issues; friction is felt while reading.
- Never propose a fix here — findings only. Analysis turns findings into candidates.
- Never change code. Read-only in this phase: `muse.read` and `muse.exec` for inspection only.
- If the scope turns out too big to read in one pass, narrow it to the worst hot spots and say what was left unscanned.
