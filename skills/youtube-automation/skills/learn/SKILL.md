---
name: youtube-automation-learn
description: "Use when the youtube-automation pipeline needs its learn phase — reading a published video's real analytics (views, watch time, retention curve, click-through rate, subscribers, comments) and turning them into lessons that change the next video, only after the user approves each lesson. Triggers inside the pipeline only, after phase 6 records a receipt, at the 24-hour and 7-day marks. Do NOT use for analytics on an unpublished video (nothing to measure), for inventing performance numbers (only measured data counts), for auto-applying lessons (every lesson needs approval), or for reading another channel's private analytics (only the user's own channel)."
---

# Learn (youtube-automation phase 7)

Measure what happened, then change the next video — with the user's approval for every change. Output is a performance report plus lessons — never an auto-applied change.

## Inputs

- `<run>/receipt.md` from phase 6 (video ID, publish time).
- The measurement window: 24 hours or 7 days after publication.
- Channel history: past performance snapshots and past lessons.

## Steps

1. Check the connection first: when the YouTube connection does not exist, stop with status `not connected` and the exact unblock step; never invent analytics.
2. Read the video's real analytics with social-content-performance: views, watch time, average view duration, click-through rate, subscribers gained and lost, and the audience-retention curve.
3. Map the retention curve onto the script sections and name the strongest section and the section that lost the most viewers.
4. Read the comments (public comments only) and list the repeated questions and requests.
5. Compare the video against the channel's own history and write the lessons: what to repeat, what to fix, and one experiment to try next (title variant, thumbnail variant, hook change, or length change).
6. Present the report and the lessons to the user; record only the lessons the user approves in `<run>/learn.md`, and feed approved lessons into the next phase-1 brief.

## Composition

- social-content-performance owns the analytics read (views, reach, engagement, follower growth, best time to post, what to post next).
- video-transcript-downloader owns the retention-mapped transcript when the script needs to be re-checked against what was actually said.

## Return contract

- `learn.md`: measured numbers with the window (24 h or 7 d), retention by section, top comments and questions, lessons proposed, lessons approved by the user, and the experiment for the next video.
- `status`: `measured` (real analytics read), or `not connected` (connection gate), or `too early` (before the 24-hour mark) — never `measured` without real data.
- `lessons`: each lesson carries the evidence behind it and the user's approval; an unapproved lesson never changes the next brief.

## Rules that never bend

- Never invent, estimate, or simulate analytics — a number that was not read from YouTube Analytics is not reported.
- Never let simulated or placeholder data enter the learning loop.
- Never auto-apply a lesson — the user approves each one, and only approved lessons reach the next brief.
- Never run an experiment (title or thumbnail change on a live video) without the user's explicit approval for that exact change.
- Never read another channel's private analytics — only the user's own channel, through his own connection.
- Never promise that a lesson guarantees views.

## Example

Input: ShopExample video published 2026-11-20, 24-hour window, connection exists. Output: `learn.md` — 1,240 views, 3:12 average view duration (52% of 6:04), CTR 6.8%, +18 subscribers, retention: section 2 (express tier) held 71%, section 3 (rider pay) dropped to 44%; top comment question: "Gazipur kobe asbe?"; lessons proposed: (1) open with the express-tier price next time, (2) answer the Gazipur question in the next video; user approved both; experiment: thumbnail variant with the price on it. A second run with no connection returns `not connected` and measures nothing.
