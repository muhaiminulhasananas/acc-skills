---
name: money-printer-turbo-review
description: "Use when the money-printer-turbo pipeline needs its review phase — the human approval gate: quality checks, fact check against the claims ledger, rights confirmation, and the present-for-approval decision for one finished short video. Triggers inside the pipeline only, after phase 4 hands over a verified video file and render report. Do NOT use to approve a video the user has not seen, to approve a video with unverified claims or unlicensed footage, to skip the fact check, or to publish anything (publishing is a separate task through youtube-automation or social-auto-upload, and it runs only after this phase records approval)."
---

# Review (money-printer-turbo phase 5)

The gate. Nothing passes this phase without the user seeing the exact video and saying yes. Output is a decision record — never a silent pass.

## Inputs

- `<run>/video.mp4`, `<run>/captions.srt`, `<run>/render.json` from phase 4.
- `<run>/script.md`, `<run>/claims.md`, `<run>/footage.md`, `<run>/audio.md` from phases 1–3.
- The user's decision for this exact video.

## Steps

1. Verify the video file: it plays end to end, duration matches the narration, audio is present throughout, subtitles are in sync and legible on the checked frames.
2. Verify the facts: check every row of `claims.md` against its source; move any unverified claim to `unverified claims` and require the script to be cut or fixed.
3. Verify the rights: every visual, music track, and voice is the user's own, openly licensed with licence recorded, or generated through a licensed route; record the source of each.
4. Verify the originality: the video adds something of the user's own — his numbers, his angle, his voice — and is not a re-read of someone else's material. Fully automated faceless content risks demonetization and channel action, so a video with no original contribution returns NEEDS CHANGES with the exact contribution required.
5. Present the exact video to the user and record the decision in `<run>/review.md`: PRESENTED FOR APPROVAL, APPROVED (with video hash, approver, time), NEEDS CHANGES (with the exact changes), or REJECTED (with the reason).
6. On NEEDS CHANGES, return the run to the named phase; on REJECTED, close the run and keep the files. A re-render or a script edit voids any earlier approval.

## Composition

- writing-skills owns the review checklist (claims traced, no banned patterns).
- verification-before-completion owns the verify-before-delivery discipline (no claim passes unverified).

## Return contract

- `review.md`: decision (PRESENTED FOR APPROVAL / APPROVED / NEEDS CHANGES / REJECTED), the checks with pass/fail each, unverified claims listed, rights sources listed, originality note, video hash, approver, time.
- `status`: `approved` only when every check passes and the user approved this exact video; any change to the video after approval returns the run to NEEDS CHANGES.

## Rules that never bend

- Never approve a video the user has not seen — the agent presents, the user decides.
- Never approve a video with an unverified claim or unlicensed footage.
- Never record approval for a different video than the one reviewed — a re-render voids the approval.
- Never let a settings flag, a schedule, or a previous approval approve a new video.
- Never treat "no objection" as approval — approval is an explicit yes for this video.
- Never publish from this phase. Publishing is a separate task through youtube-automation or social-auto-upload.

## Example

Input: ShopExample medicine video + render report, user watches the MP4. Output: `review.md` — checks 10/10 PASS (video plays, 30.9 s, audio throughout, captions synced, 4/4 claims verified, rights: 6 Commons clips with CC licences + CC0 music + own narration, originality: ShopExample's own numbers and tiers, no clickbait), decision PRESENTED FOR APPROVAL (no APPROVED recorded — the user has not seen it yet, which is the gate working correctly). A second run with 1 unverified claim returns NEEDS CHANGES ("cut the delivery-time claim or find its source") and the run goes back to phase 1.
