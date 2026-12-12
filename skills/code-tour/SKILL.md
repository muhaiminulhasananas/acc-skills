---
name: code-tour
description: Create CodeTour .tour files — persona-targeted, step-by-step walkthroughs anchored to real files, lines, selections, or patterns. Use for onboarding tours, architecture walkthroughs, PR tours, incident/RCA tours, security reviews, or reusable "explain how this subsystem works" artefacts.
---

# Code Tour

A tour is a narrative path through real code for a specific reader — not a file listing with captions. It lives in `.tours/<persona>-<focus>.tour` as JSON and opens each step at a verified anchor. This skill creates tour files only; it doesn't modify source.

## 1. Discover before writing

Read the README, entry points, config, and folder shape; for PR tours, the diff first. Don't draft steps until you can already explain the flow without the tour.

## 2. Pick persona and depth

| Request | Persona | Steps |
|---|---|---|
| onboarding / new joiner | new-joiner | 9–13 |
| quick tour | vibecoder | 5–8 |
| architecture | architect | 14–18 |
| tour this PR | pr-reviewer | 7–11 |
| why did this break | rca-investigator | 7–11 |
| security review | security-reviewer | 7–11 |
| explain this feature | feature-explainer | 7–11 |

Persona decides vocabulary, assumed knowledge, and which gotchas matter. A tour written for "an engineer" serves nobody.

## 3. Verify every anchor

Each file path exists; each line/selection is in range and shows what the description claims; pattern anchors match exactly one intended place. Never guess line numbers. For volatile files prefer `pattern` anchors over lines.

**The `ref` trap:** `ref` pins steps to a git revision. If it isn't the reader's checkout, files open from that revision — and a PR's new files don't exist on the base branch, so pointing a PR tour at the base breaks every new-file step. PR tour → PR branch. Onboarding → the branch readers will be on, or omit `ref` to read from disk. When unsure, omit. Verify each referenced file exists at the chosen ref.

## 4. Write steps as a story

Arc: orientation → module map → core execution path → edge case/gotcha → what the reader can now do. Step types: `directory` to orient, `file`+`line` as the default, `selection` when one block matters, `pattern` when lines drift, `uri` for PRs/issues/docs, content-only sparingly and never first (anchor step one to something real).

Each description answers four things compactly: **situation** (what you're looking at), **mechanism** (how it works), **implication** (why this persona cares), **gotcha** (what a smart reader would miss). Name concrete functions/paths; "handles business logic" is filler.

```json
{
  "$schema": "https://aka.ms/codetour-schema",
  "title": "Payments request path",
  "description": "How a payment moves from HTTP entry to ledger write.",
  "steps": [
    { "directory": "src", "title": "Source root",
      "description": "Runtime code only; scripts and fixtures live elsewhere." },
    { "file": "src/server.ts", "line": 12, "title": "Entry point",
      "description": "Middleware (auth, rate limit) is wired before any route, so handlers can assume an authenticated caller. Gotcha: health checks bypass auth by design." },
    { "title": "Next steps",
      "description": "You can now trace any payment end to end; start with the idempotency check in the ledger writer." }
  ]
}
```

## 5. Validate before delivering

- [ ] JSON parses; schema fields correct
- [ ] Every path/line/selection/pattern verified against the working tree (and `ref`, if set)
- [ ] First step anchored; step count fits persona
- [ ] Steps depend on each other narratively — reordering would break the story
- [ ] Descriptions grounded in the actual code at the anchor, not the filename

## When not to use

One-off explanation in chat (just answer), prose documentation requests (write docs), implementation work (do the work), broad onboarding without a tour artefact (`codebase-onboarding`).

## Pitfalls

Flat inventories; generic descriptions; guessed anchors; PR tours pinned to base branch; monorepo tours that try to cover everything instead of the relevant packages; closing with a recap instead of a capability.

## Deep-dive reference

See [`references/tour-authoring-and-validation.md`](references/tour-authoring-and-validation.md) for persona sizing, the `ref` trap, step types, SMIG writing, mechanical validation script.
