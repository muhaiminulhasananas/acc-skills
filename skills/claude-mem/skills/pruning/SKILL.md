---
name: pruning
description: Keep memory strong — judge what is still live, what has gone stale, and what should be forgotten. Use when memory looks stale, thin, or conflicted, or when the user asks to forget something. Do NOT delete or edit memory files yourself — you report, the parent records. Do NOT use to quietly drop something the user still cares about.
---

# Pruning — strength, not deletion

The original claude-mem reinforces observations: what gets reused gets stronger, what goes unused fades. Muse's memory has no automatic reinforcement — so judge strength by hand, and report it. You never edit or delete memory files yourself; memory is read-only for you. Your job is the judgement, in your final report.

## How strong is a claim?

- **Live:** reinforced recently — cited, acted on, or repeated by the user in the last few sessions. Keep as is.
- **Stale:** true once, but the world moved on — an old plan, a finished project, a superseded fact. Flag it as stale with the date it was last true, so a later session doesn't act on it.
- **Thin:** one hit, no quote, no date, no source you can point at. Flag it as thin — usable only if a live source confirms it.
- **Conflicted:** two memories disagree and neither has won yet. Don't pick a winner by feel — hand it to the reconciling agent.

## What to flag

- Claims that contradict a live source (the app, the file, the calendar) — the live source wins.
- Corrections that were never recorded as replacing the old fact — the old fact is still sitting there as if it were true.
- Rules and preferences the user has outgrown or reversed.
- Anything the user asked to forget — that goes to the forget skill, which removes it from memory, its copies, and any work that could bring it back. Forgetting is a deliberate act, never a side effect of pruning.

## Rules

- Never drop something just because it is old. A birthday, a first conversation, a standing rule — old is not stale.
- Never prune on a hunch. A flag needs a reason: the date it went stale, the source that contradicts it, or the user's own words.
- Memory is personal. A pruning note still names private facts — keep it in the report, never in a shared surface.

## Return contract

Hand back: the list of claims assessed (live / stale / thin / conflicted, each with its reason and source), anything to forget (routed to the forget skill, not handled here), and nothing else — no silent deletions, no rewrites.
