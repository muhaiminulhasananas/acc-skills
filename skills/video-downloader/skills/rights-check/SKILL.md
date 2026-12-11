---
name: rights-check
description: "Use first in any video-downloader run, before any download: decide whether the video is the user's own content or material they have a right to study, check the source's terms, and PASS or STOP with a reason. Never download before this phase passes."
---

# Rights Check (Video Downloader, Phase 1)

Your job: decide whether this download is allowed — and stop the run cleanly when it is not. You download nothing. You probe nothing that fetches the video file. You return a PASS or a STOP.

## What you receive

The user's request verbatim, the video URL or link (if given), and any context the orchestrator has (who the user is, what the video is for — e.g. HSC Chemistry study in Bengali, the user's own ExampleApp or ShopExample recordings).

## Steps

### 1. Classify the content — one of these must hold

Ask: whose video is this, and what right does the user have to keep it offline?

- **Own content — PASS.** The user made it, recorded it, or uploaded it themselves (their own lecture recording, their own app demo, their own ShopExample or ExampleApp video).
- **Shared study material — PASS.** A teacher, tutor or institution shared it with the user for study (class recording, coaching lecture, course video they are enrolled in). The user must be able to say who shared it and for what course.
- **Openly licensed — PASS.** The video carries a licence that allows offline keeping (e.g. Creative Commons). Note the licence in your return.
- **None of the above — STOP.** Someone else's video with no stated right: a creator's video, a film, a song, a paid course the user is not enrolled in, a clip they want to re-upload. Stop here.

### 2. Ask one question when it is unclear — then stop if still unclear

- If the request does not say whose video it is or why the user may keep it, ask exactly one question: "Is this your own video, or material shared with you for study — and who shared it?" Ask it in the user's language (Bengali for study work).
- If the answer is no, vague, or does not arrive, return STOP with reason `unclear-rights`. Never guess a right into existence, and never proceed on "probably fine".

### 3. Check the source's terms and the use

- **Redistribution asked — STOP.** If the user wants to share, repost, sell, publish or re-upload the video, that is out of scope for this skill. STOP with reason `redistribution` — even if the content is their own, this skill does not cover sharing it.
- **Paywall, login, or DRM — STOP.** If the video sits behind a paywall, a required login, or DRM, do not attempt to bypass it. STOP with reason `access-control`. The lawful alternative is to watch it where it is offered, or use the site's own offline feature if it has one.
- **Site terms forbid downloading — STOP.** If the source's terms forbid downloading (check the page or the platform's terms the user can see), STOP with reason `terms-forbid` and say so plainly. Do not look for a workaround.
- **Playlist / bulk grab — STOP unless it passes.** A playlist or channel download is refused by default. It passes only when the user explicitly asks for it AND every item is their own content or shared study material — then cap it at 10 items and say so in the plan.

### 4. Record the decision

Write nothing to disk except your return. State the basis in one line each: whose content, what right, what use (own offline study only).

## Return contract

Return exactly this, nothing else:

- **verdict:** `PASS` or `STOP`.
- **basis:** one line — whose video, what right (own / shared-for-study / openly-licensed), and the use (own offline study).
- **licence:** the licence if openly licensed, otherwise `n/a`.
- **stop_reason:** only on STOP — one of `not-own-content`, `unclear-rights`, `redistribution`, `access-control`, `terms-forbid`, `playlist-refused`. Plus one plain-language sentence the user can be shown (in Bengali for study work).
- **lawful_alternative:** on STOP, one concrete alternative — watch it on the site, ask the owner, use the site's own offline feature, or find an openly licensed equivalent. On PASS, `n/a`.
- **playlist:** `single` (default) or `playlist-max-10` if a playlist passed the check.

## Rules

- No download, no metadata probe, no page fetch that logs in — this phase decides only.
- A STOP is final for this run. Never suggest a different tool, a reworded request, or another route to get the same video.
- Never claim a right the user did not state. "The user linked it" is not a right. "It is on YouTube" is not a right.
- When in doubt, STOP. A wrongly refused download costs a question; a wrongly allowed one costs the user's standing with the owner and the platform.
