---
name: bengali-exam-prep-plan
description: "Use when starting a bengali-exam-prep pack — fix the day number, chapter, and topics, compute the days-to-exam countdown, set the day routine, and hand over what yesterday covered so tonight's revision is planned. Phase 1 of bengali-exam-prep."
---

# Plan (Bengali Exam Prep, Phase 1)

Decide what the pack covers before a single note is written. A pack with the wrong day, the wrong chapter, or a blurred today/tomorrow boundary is wrong even if the chemistry is right.

## Inputs

- The user's request: which day ("Day 7-এর প্যাক দাও"), or which chapter/topic ("জৈব রসায়ন ২ দাও").
- The plan state: the 19-day plan in `~/workspace/goals/hsc-chemistry-19-day-study-plan/`, the delivered packs in `files/`, and the memory record of which days are confirmed finished.
- Today's date, in Asia/Dhaka.

## Steps

1. Read the delivered packs in `files/` and list which days exist. The next pack is the lowest missing day number — unless the user names a day or chapter explicitly.
2. Fix the day number, paper (১ম পত্র / ২য় পত্র), chapter, and 3–5 topics for the pack. Check the topics against the 19-day plan — do not invent a chapter order the plan does not have.
3. Compute the countdown: days from the pack's date to 30 November 2026. Write it as "পরীক্ষা <X> দিন পরে (৩০ নভেম্বর ২০২৬)".
4. Set the day routine: morning 2.5 hours new topics + notes, afternoon 2 hours board CQs (timed), night 1–1.5 hours MCQ + yesterday's revision. Name yesterday's topics in the routine line — they are tonight's revision material.
5. Confirm yesterday's completion state from memory. If a past day's completion is unconfirmed, flag it for the coordinator to ask — do not mark it finished.
6. State the one-day-early boundary in one sentence for the pack header: "আগামীকালের প্যাক, একদিন আগেই দেওয়া — আজ <আজকের তারিখ>-এর কাজ Day N-1-ই (<গতকালের বিষয়>), আজকের পড়া Day N-1-ই, এটা কালকের।"

## Return contract

Return to the coordinator:

- `day:` N, `paper:` ১ম/২য় পত্র, `chapter:` name, `topics:` the 3–5 topics.
- `pack_date:` the date the pack is for, `countdown:` X days to 30 November 2026.
- `yesterday:` day number + topics (tonight's revision material).
- `routine:` the three blocks (morning/afternoon/night) with the skill named for the afternoon block.
- `unconfirmed_days:` any past day whose completion is unconfirmed, or "none".
- `boundary_sentence:` the one-day-early sentence for the header.

## Rules

- Never deliver a pack for the wrong day. If the user says "আজকের পড়া", that is today's day — not tomorrow's pack.
- Never guess the chapter order. If the plan does not state what comes next, ask the user instead of inventing a sequence.
- Never mark a day finished on assumption. Completion is the user's word.
- The countdown is computed from the pack's date, not from today — the pack is for tomorrow.
