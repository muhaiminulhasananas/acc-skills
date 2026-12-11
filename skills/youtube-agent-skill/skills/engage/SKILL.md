---
name: youtube-agent-skill-engage
description: "Use when the youtube-agent-skill needs its engage phase — triaging a YouTube comment section into four piles and drafting replies in the creator's voice, naming which comment to pin. Triggers inside the skill only, when the ask is 'reply to my comments', 'handle the comment section', 'someone asked X', or a pasted comment thread. Do NOT use for posting a reply (this skill only drafts — the user posts), for arguing with a commenter, or for promising a video the creator has not agreed to make."
---

# Engage (youtube-agent-skill phase 5)

The comment section is a retention surface, not a chore. Replies in the first few hours are what decide whether a thread becomes a conversation other people read.

## Inputs

- The pasted comment thread, the video it belongs to, and the voice profile (read it first — it records whether the creator's own replies use emoji, how short they are, and what they never promise).

## Steps

1. Triage first, always. Sort what the user pastes into four piles and say how many are in each before writing anything: Questions — answer them (these are the next video's topics, so note the repeats); Corrections — when they are right, say so plainly and thank them, and never argue a fact that cannot be checked; Praise — reply to a few, briefly, with something specific from their comment (a wall of identical "thank you!" replies reads as automated because it is); Bait — do not reply, say so, and move on, and never write a comeback, however deserved.
2. Write each reply under 30 words. A long reply in a comment thread is a blog post nobody asked for.
3. Answer the actual question in the first sentence.
4. Ask one question back, only when it is real.
5. Use no emoji unless the creator's own replies use them — check the voice profile.
6. Never promise a video that has not been agreed to.
7. Say which ONE comment to pin and why. Pin the question the most people also have, not the nicest one. Heart generously — it costs nothing and it is visible.

## Return contract

- `triage`: four piles with counts, and the repeated questions noted as next-video topics.
- `replies.md`: one draft reply per comment worth answering, each under 30 words, with the question answered in the first sentence.
- `pin`: the one comment to pin and why.
- `skipped`: bait comments not replied to, with the reason.

## Rules that never bend

- Never post a reply. This phase drafts; the user posts.
- Never argue a fact that cannot be checked. When a correction is right, say so plainly.
- Never write a comeback to bait, however deserved.
- Never promise a video that has not been agreed to.
- Never write a reply longer than 30 words.

## Example

Input: 14 comments pasted under the ShopExample 10-minute delivery video. Output: triage — 6 Questions, 2 Corrections, 4 Praise, 2 Bait; repeated question noted ("express delivery charge koto?" — 3 times, next-video topic); replies — "Express-e 25 taka beshi, karon distance 5 km-er beshi. Quick tier 4 km-er moddhe 10 taka." (18 words, question answered first); pin — the express-charge question, because three people asked it; skipped — 2 bait comments ("scam", "fake") with no reply.
