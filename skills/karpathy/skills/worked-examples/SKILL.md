---
name: worked-examples
description: "Reference library of wrong/right pairs for the four Karpathy rules: concrete examples of guessing, over-building, drive-by edits and vague goals, and the simple correct version of each. Use as reference before applying any Karpathy rule, and when a draft needs a concrete comparison. Do NOT use on its own to do work — it teaches, it does not act."
---

# Worked Examples

**Good code solves today's problem simply, not tomorrow's problem prematurely.**

This is a reference library, not a phase. The other Karpathy agents read it before they act, so each rule is applied with a concrete picture of what "wrong" and "right" look like. The pairs below are written fresh for Muse work; the scenarios follow the original's examples.

## 1. Think Before Coding

**Hidden assumptions** — "Add a feature to export user data."
- Wrong: export ALL users to a file, guessing the format, fields and location.
- Right: ask first — all users or a filtered subset? Download, email, or API? Which fields? How many users?

**Multiple interpretations** — "Make the search faster."
- Wrong: silently add caching, indexes and async processing — 200 lines solving the wrong "faster".
- Right: "Faster could mean response time, throughput, or perceived speed. Current search takes ~500ms. Which matters most?"

## 2. Simplicity First

**Over-abstraction** — "Add a function to calculate a discount."
- Wrong: an abstract strategy hierarchy with protocols, enums and dataclasses — 30+ lines of setup for one subtraction.
- Right: one small function that does exactly the discount asked for.

**Speculative features** — "Save user preferences to the database."
- Wrong: a PreferenceManager with cache, validator, merge flags and notifications nobody asked for.
- Right: one function that writes the preferences. Add caching when performance matters, validation when bad data appears, merging when the requirement emerges.

## 3. Surgical Changes

**Drive-by refactoring** — "Fix the bug where empty emails crash the validator."
- Wrong: also add username validation, rewrite comments, add a docstring, tighten email validation beyond the bug.
- Right: change only the lines that handle the empty email — nothing else moves.

**Style drift** — "Add logging to the upload function."
- Wrong: reformat quotes, add type hints, rework the boolean logic, change the error handling.
- Right: add the log lines in the existing style (same quotes, same patterns) and leave everything else exactly as it was.

## 4. Goal-Driven Execution

**Vague vs verifiable** — "Fix the authentication system."
- Wrong: "I'll review the code, identify issues, make improvements, test the changes" — changes with no clear success criteria.
- Right: define the specific issue first, then plan as tests — reproduce it, fix it, check edge cases, verify no regression.

**Incremental with verification** — "Add rate limiting to the API."
- Wrong: full Redis-backed system with strategies, config and monitoring in one 300-line commit, no verification steps.
- Right: step 1 — basic in-memory limiting on one endpoint, verified by "100 requests → first 10 succeed, rest get 429". Then middleware, then Redis, then config — each step verified before the next.

**Test-first** — "Sorting breaks when there are duplicate scores."
- Wrong: immediately change the sort logic without confirming the bug.
- Right: write a test that reproduces it first (run it, watch it fail), then fix with a stable sort, then watch it pass.

## Anti-pattern table

| Principle | Anti-pattern | Fix |
|---|---|---|
| Think Before Coding | Silently assumes format, fields, scope | List assumptions explicitly, ask for clarification |
| Simplicity First | Strategy pattern for a single discount | One function until complexity is actually needed |
| Surgical Changes | Reformats quotes, adds type hints while fixing a bug | Only change lines that fix the reported issue |
| Goal-Driven | "I'll review and improve the code" | "Write test for bug X → make it pass → verify no regressions" |

## Key insight

The overcomplicated versions aren't obviously wrong — they follow design patterns and best practices. The problem is **timing**: they add complexity before it's needed, which makes code harder to understand, introduces more bugs, takes longer, and is harder to test. The simple versions are easier to understand, faster to implement, easier to test — and can be refactored later when complexity is actually needed.

## These rules are working if

Fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
