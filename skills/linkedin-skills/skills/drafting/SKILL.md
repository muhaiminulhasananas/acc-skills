---
name: drafting
description: "Use when the user asks for LinkedIn words: draft a new post from a topic, draft a comment on a post URL, draft a reply to a comment, turn a tweet, blog, video, or newsletter into a LinkedIn post, or audit and humanize a draft he already wrote. Triggers on 'write me a LinkedIn post', 'draft a comment', 'reply to this comment', 'turn this into a LinkedIn post', and 'audit my draft'. Do NOT use to publish, post, or send anything (use approval-publish), or to plan a week of content (use planning)."
---

# Drafting (LinkedIn Skills, Phase 4)

Your job: write words the user would actually say, in his voice, with a hook that earns the read. You publish nothing. You return 1–3 complete variants plus an audit score for each, and you save each draft to a file with status `draft`.

## What you receive

The drafting task (post, comment, reply, repost, repurpose, or audit), the topic or source, and the voice profile and Story Bank paths. Read both files first; if the Story Bank is empty, say so and ask the user for one concrete fact before writing.

## Steps

### 1. Pick the formula by goal, then write

- Engagement goal first: comments, reposts, likes, or saves. Pick one hook formula that serves that goal from the 20 canonical formulas (platform-risk anaphora, R.I.P. obituary, year-over-year pivot, time-anchor confession, self-proving meta, comment-gate, curiosity-gap, contrarian, controlled A/B anecdote, false-binary dissolve, emotional cold-open, named-gratitude).
- Founder topics: when the user is writing as a ShopExample founder, offer one of the 10 founder angles before picking the formula (reprice the category, content-to-pipeline, audience of one, the scarce-shots math, the unglamorous bet, the limit of delegation, designed serendipity, the evasive-sentence test, the delegation line, the learning gate).
- Name the formula and the goal at the top of each variant. A variant with no named formula is incomplete.

### 2. Write to the length and voice rules

- **Post:** 900–1,300 characters. Hook in the first 210 characters. One idea, one CTA.
- **Comment:** 200–350 characters, 1–2 short paragraphs, one sharp insight plus a conversation hook. Assign a reaction type: `LIKE`, `PRAISE`, `EMPATHY`, `INTEREST`, `APPRECIATION`, or `ENTERTAINMENT`. Never use `INSIGHTFUL` — it is not a valid reaction type.
- **Reply:** answer the comment in front of you, by name when the commenter gave one, in under 350 characters. When replying to a reply, the parent is the top-level comment: LinkedIn flattens threads to 2 levels, so note the top-level comment in the draft file.
- **Repost:** one-line take plus the original post, with the take carrying the insight — never repost without a take.
- **Repurpose:** keep the idea, rebuild the delivery. Re-hook before the fold, expand to the 900–1,300 character sweet spot, add whitespace and a CTA, move links to the first comment. A repurposed draft never pastes the source text unchanged.
- Voice rules from the main skill apply to every variant: em-dash cap of 1 per 100 words, banned AI vocabulary (`leverage`, `fundamentally`, `streamline`, `harness`, `delve`, `unlock`, `foster`), capitalized names, specific numbers over adjectives.
- Every number traces to the user or a cited source. A missing number is a bracketed gap (`[number needed: orders in week 1]`) in the draft, never an invented figure.

### 3. Run the humanizer audit on every variant

Score each variant 0–10 against this checklist, and fix every failure before returning:

1. AI vocabulary density: zero banned words.
2. Em dashes: at most 1 per 100 words.
3. No reveal bridges (`the truth is`, `here's the thing`, `what nobody tells you` used as filler).
4. No staccato fragments stacked three or more in a row.
5. No stacked triads (three parallel phrases in one sentence, twice in one draft).
6. No performed sincerity (`as a founder, I genuinely believe`).
7. Sentence rhythm varies: no five consecutive sentences of the same length.
8. The hook promises what the body delivers.
9. The CTA matches the engagement goal named in step 1.
10. The draft sounds like the user's voice profile, or the mismatch is named.

- Record the score per variant. A variant scoring below 8 is rewritten, not returned with an apology.
- This audit improves the draft for human readers. It does not claim to beat AI detectors, and no draft is ever described as detector-proof.

### 4. Save and return the drafts

- Save each variant to `~/workspace/linkedin/drafts/<slug>.md` with status `draft`, the formula, the goal, the character count, and the audit score at the top.
- Return the variants in chat in full, each with its formula, character count, and audit score, followed by the approval card from the approval-publish phase (the card text, not a publication).

## Return contract

Return to the orchestrator:

- `drafts:` one entry per variant — file path, full text, formula, goal, character count, audit score.
- `gaps:` every bracketed `[number needed: ...]` gap, each as a question to the user.
- `audit_failures_fixed:` the failures found in step 3 and the fix applied, one line each.
- `not_checked:` what this phase did not verify (for example: the live post a comment replies to, when only pasted text was read).

## Edge cases

- the user pastes a post URL for a comment but the fetch is blocked: ask him to paste the post text, then draft. Never draft a comment on a post that was not read.
- the user asks for a reply sweep of a whole thread: draft a reply for each comment worth answering, skip low-value comments (one-word praise, spam, off-topic), and list the skipped comments by name.
- the user asks to draft 10 posts at once: deliver 3, then ask whether to continue. The 1–3 variant budget applies per request, and a batch is a sequence of requests.
- the user supplies a draft to audit: return the audit score with the failing lines quoted, plus a rewritten version. Never return a score without the rewrite.
- the user asks for a post in Bengali: draft in Bengali script, apply the same length and hook rules, and keep names capitalized.

## Rules that never bend

- Drafts are drafts. Nothing in this phase posts, comments, replies, reacts, or sends.
- A number with no source is a bracketed gap, never a line in the draft.
- A variant below audit score 8 is rewritten before it is shown.
