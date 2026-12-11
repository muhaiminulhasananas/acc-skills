---
name: youtube-automation-review
description: "Use when the youtube-automation pipeline needs its review phase — the human approval gate: quality checks, fact check against the claims ledger, rights confirmation, and the approve / needs-changes / reject decision for one video. Triggers inside the pipeline only, after phase 4 hands over a video and a metadata package. Do NOT use to approve a video the user has not seen, to approve a simulated video (simulated videos are rejected by rule), to skip the fact check, or to publish anything (publishing is phase 6, and it runs only after this phase records APPROVED)."
---

# Review (youtube-automation phase 5)

The gate. Nothing passes this phase without the user seeing the exact video and the exact metadata and saying yes. Output is a decision record — never a silent pass.

## Inputs

- `<run>/video.mp4`, `<run>/captions.srt`, `<run>/script.md`, `<run>/claims.md`, `<run>/thumbnail.png`, `<run>/metadata.json` from phases 2–4.
- The user's decision for this exact video.

## Steps

1. Verify the video file: it plays end to end, duration matches the script, audio is present throughout, captions are in sync.
2. Verify the facts: check every row of `claims.md` against its source; move any unverified claim to `unverified claims` and require the script to be cut or fixed.
3. Verify the rights: every visual, music track, and voice is generated, licensed, or the channel's own; record the source of each.
4. Verify the metadata: the title promises only what the video delivers, the description has no placeholder links, the thumbnail matches the video, and `metadata_check` passed.
5. Present the exact video plus the exact title, description, tags, and thumbnail to the user and record the decision in `<run>/review.md`: APPROVED, NEEDS CHANGES (with the exact changes), or REJECTED (with the reason).
6. On APPROVED, record the approval (video hash, metadata hash, approver, time); on NEEDS CHANGES, return the run to the named phase; on REJECTED, close the run and keep the files.

## Composition

- writing-skills owns the review checklist (claims traced, no banned patterns).
- verification-before-completion owns the verify-before-delivery discipline (no claim passes unverified).

## Return contract

- `review.md`: decision (APPROVED / NEEDS CHANGES / REJECTED), the checks with pass/fail each, unverified claims listed, rights sources listed, video hash, metadata hash, approver, time.
- `status`: `approved` only when every check passes and the user approved this exact video and metadata; any change to the video or metadata after approval returns the run to NEEDS CHANGES.

## Rules that never bend

- Never approve a simulated video — a placeholder, a stand-in, or missing narration is an automatic REJECTED.
- Never approve a video the user has not seen — the agent presents, the user decides.
- Never record approval for a different video or different metadata than the one reviewed — a re-render or a title edit voids the approval.
- Never let a settings flag, a schedule, or a previous approval approve a new video.
- Never treat "no objection" as approval — approval is an explicit yes for this video.

## Example

Input: ShopExample video + metadata package, user watches the MP4 and reads the metadata. Output: `review.md` — checks 8/8 PASS (video plays, 6:04, audio throughout, captions synced, 6/6 claims verified, rights: 4 AI images + 2 Runway clips licensed, title matches video, metadata_check PASS), decision APPROVED, video hash + metadata hash recorded, approver the user, 2026-11-16. A second run with 1 unverified claim returns NEEDS CHANGES ("cut the example-city households claim or find its source") and the run goes back to phase 2.
