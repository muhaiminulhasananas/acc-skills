---
name: improve-codebase-architecture-reporting
description: Phase 4 of improve-codebase-architecture — build the visual report as a durable artifact: one card per candidate with before/after diagrams, strength badges, and a top recommendation.
---

# Reporting (Improve Codebase Architecture, Phase 4)

Build the visual report as an artifact — durable, shareable, and self-contained. No CDN dependencies: inline CSS and hand-built SVG only, so the report renders anywhere, offline included. (The original's CDN-based report broke offline; this is the deliberate fix.)

## Inputs

- Analysis's verdict: candidates with files, problem, solution, wins, badges, ADR callouts, and the top recommendation.
- Repo name and the scan date.

## Steps

1. **Build with the artifact tools.** One page: a header (repo name, date, a compact legend — solid box = module, dashed line = seam, red arrow = leakage, thick dark box = deep module), then one card per candidate, then the top recommendation section. No introduction paragraph — straight into the candidates.
2. **One card per candidate**, in this order:
   - **Title** — short, names the deepening (e.g. "Collapse the Order intake pipeline").
   - **Badge row** — strength (`Strong` = emerald, `Worth exploring` = amber, `Speculative` = slate) plus a tag for the dependency category (`in-process`, `local-substitutable`, `ports & adapters`, `mock`) when it applies.
   - **Files** — monospaced list of the modules involved.
   - **Before / After diagram** — the centrepiece, side by side. Pick the pattern that fits: call-graph collapse (nested boxes → one box, internals faded), cross-section (thin layers → one thick band), or mass diagram (interface rectangle nearly as tall as implementation → short interface, tall implementation). Hand-built divs + inline SVG; vary the patterns, don't make every diagram look the same. Keep diagrams ~320px tall.
   - **Problem** — one sentence. What hurts.
   - **Solution** — one sentence. What changes.
   - **Wins** — bullets, ≤6 words each, in glossary terms ("Tests hit one interface", "Pricing logic stops leaking").
   - **ADR callout** (if any) — one line in an amber-tinted box.
3. **Top recommendation section.** One larger card: candidate name, one sentence on why, anchor link to its card. That's it.
4. **Verify before delivering.** Read the finished artifact back and check every candidate, file list, and badge matches analysis's verdict. A diagram that needs a paragraph to be understood gets redrawn, not explained.

## Return contract

Return to the coordinator, in a few lines:

- `report:` the artifact link/path and the candidate count.
- `top_recommendation:` the candidate named in the final section.
- `verified:` yes/no — read-back check passed.

## Rules

- Prose is sparse and plain; the diagrams carry the weight. Use the vocabulary exactly (module, interface, depth, seam, adapter, leverage, locality) — never component, service, API, boundary, layer, or wrapper for those meanings.
- No paragraphs of explanation. If a sentence could be a bullet, make it a bullet. If a bullet could be cut, cut it.
- No hedging, no throat-clearing, no "it's worth noting that…".
- The report lives outside the repo (an artifact, not a repo file). Nothing in the repo changes in this phase.
