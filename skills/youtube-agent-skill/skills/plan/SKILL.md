---
name: youtube-agent-skill-plan
description: "Use when the youtube-agent-skill needs its plan phase — planning a week or a month of YouTube uploads sized to the creator's actual hours, researching what is working in the niche ranked by own-channel multiple, or auditing a channel end to end and naming the one fix that matters. Triggers inside the skill only, when the ask is 'plan my week', 'content calendar', 'what should I post', 'what is working right now', 'find viral videos in my niche', 'audit my channel', or 'why is my channel not growing'. Do NOT use for writing a single script (run the script phase), for publishing or scheduling (use youtube-automation phases 5-6), or for ranking videos by raw view count."
---

# Plan (youtube-agent-skill phase 6)

A plan that does not fit the week is a list of regrets. An audit that lists twenty problems is a way of avoiding the one that matters.

## Inputs

- For a week plan: how many hours the creator actually has, and what is already half-made.
- For niche research: a collected list of videos (at least four per channel) as JSON — channel, title, views, URL, duration — from public listings only.
- For an audit: the last ten titles, thumbnails at feed size, the first fifteen seconds of the three most recent videos, upload rhythm, and a retention export when one exists.

## Steps

1. Ask the two questions before writing any plan: how many hours do you actually have, and what is already half-made.
2. Shape the week: one anchor — the video the week is for, getting the most time, going out on the day the channel's own analytics say is best (ask for that, never assume Tuesday); one cheap one — built from something that exists, a clip, a reaction, a follow-up to the comment that got the most replies last week; Shorts from the anchor — three, cut from the long video, not written separately (the shorts phase finds them). Three uploads on a seven-day week, not seven. The empty days are what make the filled ones survive a bad week.
3. Hand back a table: day, format, working title, the one sentence it promises, and what already exists for it. Then the honest line at the bottom — how many hours this costs, and what to drop first when the week goes wrong.
4. For niche research, run `scripts/swipe.py` on the collected list (default threshold 1.5x own-channel median). Raw view counts rank channel size, not ideas. The multiple over each channel's own median is the signal, and the tool skips any channel with fewer than four videos collected and says so. The formula line is a judgement about the title, matched against `references/hooks.json` — never a claim about why the video worked. Hand back the top five with their multiples and formulas, the ONE structural thing they share, and the harder line: which of those the creator could actually make this week, in their voice, with what they have.
5. For an audit, look in this order: the last ten titles as a set (read them as a list, the way the channel page shows them — run them through `scripts/title.py`; a channel where every title is the same shape has a format problem, not a title problem); the thumbnails at feed size (shrink them — what survives; when three are unreadable at that size, that is the fix and nothing else matters yet); the first fifteen seconds of the three most recent (transcribe them and score with `scripts/hookscore.py` — this is where most channels lose); upload rhythm — not frequency, consistency (six videos in one week and then nothing for a month is worse than one a fortnight forever); the retention shape, when an export exists (the edit phase reads it).
6. Hand back the single biggest fix, named, with what to do this week; three things that are already working, stated with specifics ("your energy is good" is not an observation); and what NOT to do yet, and why. Never open an audit with praise that is not meant, and never end one with a list of twenty things.

## Return contract

- `plan.md`: table (day, format, working title, one-sentence promise, what already exists), total hours, and what to drop first.
- `swipe.md`: top five outliers with multiples and formulas, the one structural thing they share, and which one the creator could make this week.
- `audit.md`: the single biggest fix with this week's action, three specific things already working, what not to do yet and why.

## Rules that never bend

- Never plan a daily posting schedule. Three uploads on a seven-day week, not seven.
- Never rank niche videos by raw view count. The multiple over the channel's own median is the signal.
- Never collect niche data from a logged-in session or with the user's credentials. Public listings only.
- Never end an audit with a list of twenty things. One fix, three things working, what not to do yet.
- Never invent a number, a result, or a source in a plan, a swipe file, or an audit.

## Example

Input: "I have 6 hours this week, plan my uploads. ShopExample channel, example-city launch." Output: `plan.md` — anchor Tue "ধানমন্ডিতে ১০ মিনিটে ডেলিভারি — আসল খরচ কত?" (3 h, script exists from the script phase), cheap Thu "Express vs Quick: konta kokhon?" (1 h, built from the anchor's cut footage), 3 Shorts Fri–Sun from the anchor (1 h total); total 5 h, drop first the Sunday Short when the week goes wrong. `swipe.md` — 12 collected videos across 3 channels, top outlier 4.2x median ("Dhaka's Fastest Delivery Tested", The Statistic); shared structure — a number in the first three words of the title; makeable this week — the anchor, in the creator's voice, with the example-city numbers already sourced.
