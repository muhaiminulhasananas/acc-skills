---
name: draft
description: "TweetClaw phase 3 — compose, refine, and score tweets, replies, and threads as drafts only. Use when a tweetclaw task needs text written for X/Twitter."
---

# TweetClaw — Phase 3: Draft

Write the words. Drafts only — nothing is posted here.

## Input

The setup return + read findings (if any) + the user's brief: message, tone,
language, account, and any facts that must appear.

## Steps

1. **Ground the facts.** Use only facts from memory, the read phase, or the
   user's own words. Never invent a claim, a price, a date, a link, or a
   statistic. If a needed fact is missing, ask once or mark the draft with
   `[FACT NEEDED: ...]` — never fill it in with a guess.
2. **Compose max 3 variants.** Each variant: exact text, character count (X
   limit: 280 characters per post), and a 1–5 score on: clarity, tone fit,
   factual grounding, and hook. Keep variants genuinely different (angle, not
   wording shuffle).
3. **Threads:** number each post (1/n), each post ≤ 280 characters, each post
   self-contained enough to survive being read alone. Max 8 posts per thread
   unless the user asks for more.
4. **Replies:** quote or name the exact tweet being replied to (author +
   content or link). Match the tone of the conversation; disagree politely or
   not at all — never dunk, bait, or flame on the user's behalf.
5. **Revise max 2 rounds per variant.** After 2 rounds, stop and ask the user
   to pick a direction instead of iterating further.
6. **Save the draft.** `~/workspace/x/<slug>/draft.md` with all variants,
   scores, character counts, and the source facts behind each claim.

## Rules that never bend

- **No added payload.** Never add claims, links, mentions, hashtags, or media
  the user did not request. Media must be user-provided.
- **Language.** Draft in the language the user asked for. Bengali for the user's
  study/exam-adjacent work; for ShopExample or general posts, the language the
  user names — ask once if unclear, then stick to it.
- **No posting from this phase.** A finished draft goes to Approve & post.
  A draft is not an approval and not a post.
- **Style check (before calling a draft done):** would the user be comfortable
  with this under his own name, in public, a year from now? If not, say so and
  offer a safer variant.

## Return schema

```text
Variants: <3 max, each: exact text | chars | score (clarity/tone/facts/hook)>
Recommended: <variant # + one-line reason>
Facts used: <each fact + its source>
Facts missing: <[FACT NEEDED: ...] or none>
Evidence: <~/workspace/x/<slug>/draft.md>
Next phase: <approve-post | done — user only wanted a draft>
```
