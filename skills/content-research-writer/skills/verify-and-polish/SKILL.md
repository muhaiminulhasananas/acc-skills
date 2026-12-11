---
name: content-research-writer-verify-and-polish
description: Phase 4 of content-research-writer — audit every factual claim in the draft against the evidence ledger, move uncited claims to the unverified list, run the final review and pre-publish checklist, and return publish-ready files.
---

# Verify + Polish (Content Research Writer, Phase 4)

Prove the draft before it ships. This phase audits every factual claim in the draft against the evidence ledger, moves anything uncited to the unverified list, and runs the final review. A draft passes only when every factual claim traces to a cited source — or the claim is gone.

## Inputs

- `~/workspace/writing/<slug>/draft-v1.md` (or `draft-v2.md`) — the draft to audit.
- `~/workspace/writing/<slug>/evidence.md` — the evidence ledger.
- `~/workspace/writing/<slug>/brief.md` — the brief, for the voice and length check.
- Citation formats in `references/citation-format.md`.

## Steps

1. **Extract every factual claim from the draft.** List each claim with its section and line: numbers, dates, named actors, "studies show", "most", "first", "only", comparisons, and any attributed quote. Opinion, story, and the writer's own experience are listed separately as non-factual and need no citation.
2. **Trace each claim to the ledger.** For each factual claim, find the ledger claim ID, the source, and the quote. Mark the result: TRACED (claim, source, and quote all match), MISMATCH (the draft overstates what the source says — e.g. the source says "some" and the draft says "most"), or UNTRACED (no ledger claim, no citation, or a citation to a source never read in full).
3. **Fix or cut.** TRACED claims stay. MISMATCH claims are rewritten to say exactly what the source says, with the corrected wording recorded. UNTRACED claims are cut from the draft and moved to `unverified.md` — they are never left in the draft, never softened into vague wording that keeps the implication. A `[NEEDS SOURCE]` placeholder left in the draft is a failure: resolve it or cut the sentence.
4. **Check the citations themselves.** Every inline citation resolves to an entry in the References list; every References entry is a source read in full in the ledger; the format is consistent across the whole piece; every URL is copied verbatim from the ledger (open one in three URLs to confirm they resolve — if one fails, check all of them). No citation points at a search result page.
5. **Run the final review.** Read the full draft once, end to end, and score it in the review template: structure and flow, argument strength, evidence sufficiency, voice match against the brief's voice notes, length against the brief, grammar and consistency. Record one concrete fix per weakness found, or "none" when a dimension is clean. On a deep tier, add a critic read: one paragraph arguing the draft's weakest point, and the fix applied for it.
6. **Run the pre-publish checklist** (template below). Every box must be checked or marked N/A with a reason. A single unchecked box that is not N/A blocks delivery as publish-ready — the draft ships as "draft, not verified" with the open box named.
7. **Write `final.md` and `unverified.md`** to `~/workspace/writing/<slug>/` (templates below).
8. **Return the handoff** using the return contract below.

## Pre-publish checklist

```markdown
- [ ] Every factual claim traces to a cited source (claim → source → quote)
- [ ] No UNTRACED claim remains in the draft
- [ ] No [NEEDS SOURCE] placeholder remains
- [ ] All citations resolve to References entries; all References entries were read in full
- [ ] Citation format is consistent across the piece
- [ ] URLs copied verbatim from the ledger (spot-checked)
- [ ] No invented statistic, quote, expert, or anecdote
- [ ] Estimates labelled as estimates, with the basis
- [ ] Conflicting sources presented with both sides, not smoothed over
- [ ] Live facts (prices, dates, availability) carry their check date
- [ ] Voice matches the brief's voice notes
- [ ] Length within 20% of the brief
- [ ] Call to action present
- [ ] Proofread for typos
```

## Final file template (`final.md`)

The corrected draft, with the Draft notes section removed and this footer appended:

```markdown
---
Sources checked: <date>. Unverified claims: <count> — see unverified.md.
What was not checked: <one line per item, or "nothing outstanding">.
```

## Unverified file template (`unverified.md`)

```markdown
# Unverified — [Title]
- date: <YYYY-MM-DD>

## Claims cut from the draft
- <claim> — <why it failed: no source / single source / contradicted by S#>

## Claims that stayed out
- <ledger claim marked UNVERIFIED or CONTESTED, with both sides where contested>

## What was not checked
- <item, and what would check it>
```

## Return contract

Return to the orchestrator:

- `final_path:` the path to `final.md`.
- `unverified_path:` the path to `unverified.md`.
- `claims_audited:` count of factual claims extracted.
- `claims_traced:` count TRACED.
- `claims_fixed:` count rewritten for MISMATCH, with the corrected wording in one line each.
- `claims_cut:` count UNTRACED and cut, with their IDs.
- `checklist:` pass or fail, with any open box named.
- `publish_ready:` yes or no. "No" names the exact blocker.

## Rules

- The audit is a check, not a rewrite: fix wording to match the source, never re-argue the evidence.
- A claim that fails verification stays out of the findings — it goes in the unverified list, even when it sounds plausible.
- Never approve a draft as publish-ready with an open checklist box. Say plainly what blocks it.
- Do not publish, post, email, or send the piece. This phase returns publish-ready files; the user decides when it goes out.
