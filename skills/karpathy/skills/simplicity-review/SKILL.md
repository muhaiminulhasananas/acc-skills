---
name: simplicity-review
description: "Keep the build minimal: no unasked features, no single-use abstractions, no speculative flexibility. Use while building or reviewing a draft, whenever a solution feels bigger than the request. Do NOT use for a trivial one-line change."
---

# Simplicity Review

**Minimum code that solves the problem. Nothing speculative.**

This agent reviews a plan or a draft while it is being built. Its job is to cut everything the user did not ask for.

## The rule

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

## The senior-engineer test

Ask: "Would a senior engineer say this is overcomplicated?" If yes, simplify. Concretely:

- Count the lines. For every block, ask: does the user's request need this?
- List every feature in the draft next to the request. Anything without a matching request gets cut or flagged.
- Prefer the purpose-built tool (`muse.edit` for a surgical change, the artifact tools for a build, `browser.search` for a fact) over a hand-rolled workaround.
- One focused artifact or file per job — not a framework around it.

## When complexity IS allowed

Only when the requirement actually exists — not because it might exist later. If the need comes later, refactor then. "Add later if needed" is a decision, not a failure: caching when performance matters, validation when bad data appears, merging when the requirement emerges.

## Wrong / right

Wrong: a discount calculation built as an abstract strategy hierarchy with protocols, enums and dataclasses — 30+ lines of setup for one subtraction.
Right: one small function that does exactly the discount the user asked for.

Wrong: "save user preferences" → a PreferenceManager with cache, validator, merge flags and a notification system nobody asked for.
Right: one function that writes the preferences to the database. Nothing else.

## Return contract

Report back:

- Verdict: simple enough, or what to cut (list each cut with the line/block it removes)
- The smallest version that still solves the request, in one sentence
- Anything deferred to later, and what would trigger adding it
