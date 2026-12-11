---
name: bengali-exam-prep
description: "Use when the user asks for the next day's HSC Chemistry study pack, a revision pack, board-style creative questions (সৃজনশীল), or 'আজকের পড়া' / 'কালকের প্যাক' in Bengali — build one study pack in Bengali: plan the day, write the concept notes, write 5 timed board-style creative questions with full answers, and close with a 30-minute night revision, for the HSC Chemistry 1st and 2nd Paper exams on 30 November 2026, targeting 90%+ marks. Do NOT use for other subjects, for English-medium study material, for verbatim board questions (the CQs are MODELLED on the 2023–2025 board pattern, never copied word for word), or as a substitute for solving real past board papers."
---

# Bengali Exam Prep (Muse)

Systematizes the user's real HSC Chemistry workflow: one study pack per day, delivered one day early, in Bengali, under `~/workspace/goals/hsc-chemistry-19-day-study-plan/files/`. A pack is not a summary. It is a day of study in a file: concept notes the user memorizes, a traps list of the exact mistakes the board punishes, 5 timed creative questions with full answers, and a night revision that re-tests without answers.

## Facts that never change (grounded in the delivered packs)

- Exams: HSC Chemistry 1st and 2nd Paper, **30 November 2026**. Target: **90%+ marks**.
- Goal: `goal_c6f302092be9`, slug `hsc-chemistry-19-day-study-plan`.
- Packs live at `~/workspace/goals/hsc-chemistry-19-day-study-plan/files/`, named `day-NN-<slug>.md` (e.g. `day-06-organic-1.md`). Evening revision files are named `day-NN-evening-revision-no-answers.md`.
- **Delivery rule: one day early.** The pack for tomorrow is delivered today. The pack states this in a blockquote at the top, and states clearly that today's work is still today's day — never let the two days blur.
- **Language rule: Bengali script throughout** (never Roman Bengali). Chemical formulas, equations, and IUPAC names stay in standard notation. Numbers stay as data: percentages, temperatures, pressures, conditions.
- **CQ rule: the 5 creative questions are MODELLED on the 2023–2025 board pattern, NOT verbatim.** Every pack carries that disclaimer in the exact wording below. Never present a modelled question as a real board question.

## The loop

1. **Plan** — pick the day number, chapter, and topics; compute days-to-exam; fix the day routine; confirm what yesterday covered (it becomes tonight's revision).
2. **Pack** — write the concept notes in Bengali: one section per topic, each with definitions, conditions, equations, comparisons, and the "মুখস্থ করে ফেলো" (memorize this) imperative.
3. **Creative questions** — write 5 timed board-style CQs (25 minutes each), ক-খ-গ-ঘ (1+2+3+4 = 10 marks), each with a full answer. One CQ per major topic.
4. **Revision** — write the 30-minute night revision: re-do 3 (গ) parts without looking, memorize-from-memory list, rapid revision of 3 of yesterday's questions, and end with the two check-in questions (what stuck, is the day finished).

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order — the plan feeds the pack, the pack feeds the CQs, the CQs feed the revision. A subagent's "success" report is never evidence on its own — read the written pack file before delivering it.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Plan | `skills/plan/SKILL.md` | Day number, chapter, topics, countdown, routine, yesterday handover |
| 2. Pack | `skills/pack/SKILL.md` | Concept notes in Bengali, traps list, file layout |
| 3. Creative questions | `skills/creative-questions/SKILL.md` | 5 timed CQs (ক-খ-গ-ঘ) + full answers, modelled-not-verbatim rule |
| 4. Revision | `skills/revision/SKILL.md` | 30-minute night revision, no-answers re-do, check-in questions |

## The pack format (every pack, no exceptions)

```markdown
# Day N — HSC রসায়ন <পত্র>, <অধ্যায়>: <বিষয়>
তারিখ: <বার>, <তারিখ> — ১৯ দিনের মধ্যে Day N। পরীক্ষা <X> দিন পরে (৩০ নভেম্বর ২০২৬)।
লক্ষ্য: মোট ৯০%+ নম্বর। Day N এর রুটিন: সকালে ২.৫ ঘণ্টা নতুন টপিক + নোট, দুপুরে ২ ঘণ্টা বোর্ড সৃজনশীল + <দক্ষতা>, রাতে ১-১.৫ ঘণ্টা MCQ + গতকালের রিভিশন (Day N-1: <গতকালের বিষয়>)।

> আগামীকালের প্যাক, একদিন আগেই দেওয়া — আজ <আজকের তারিখ>-এর কাজ Day N-1-ই (<গতকালের বিষয়>), সেটা যাতে গুলিয়ে না যায়, এটা পরিষ্কার করে বলছি, আজকের পড়া Day N-1-ই, এটা কালকের।

## ১. মূল নোট — এগুলো মুখস্থ করে ফেলো
### <টপিক> — <এক লাইনের হুক>
- <সংজ্ঞা/নিয়ম, শর্ত ও সংখ্যাসহ>
- <সমীকরণ>
- সৃজনশীলের ফাঁদ: <নির্দিষ্ট ভুল ও কেন ভুল>
### সৃজনশীলের ফাঁদ
১. <ফাঁদ> — <পরিণতি>

## ২. ৫টি বোর্ড সৃজনশীল, সময় ধরে করো (প্রতিটি ২৫ মিনিট), তারপর মিলিয়ে নাও
> নোট: নিচের ৫টি সৃজনশীল ২০২৩–২০২৫ সালের <পত্র>-এর বোর্ড প্রশ্নের বারবার আসা ধরন অনুযায়ী সাজানো অনুশীলন প্রশ্ন — <বিষয়গুলো>। হুবহু বোর্ড প্রশ্নের শব্দ নয়, তবে প্রশ্নের কাঠামো (ক-খ-গ-ঘ) ও উত্তর লেখার ধরন বোর্ডের মতোই।

**প্রশ্ন ১, <শিরোনাম>।** <উদ্দীপক>
ক) <প্রশ্ন> (১)
খ) <প্রশ্ন> (২)
গ) <প্রশ্ন> (৩)
ঘ) <প্রশ্ন> (৪)
উত্তর: ক) ... খ) ... গ) ... ঘ) ...

## ৩. আজ রাতে, ৩০ মিনিট
- উত্তর না দেখে প্রশ্ন <ক>, <খ> ও <গ>-এর (গ) আবার করো, সমীকরণগুলো হাতে লিখে মুখস্থ করো।
- মুখস্থ থেকে লেখো: <৫টি মুখস্থ-আইটেম>।
- Day N-1-এর প্রশ্ন <ক>, <খ> ও <গ> একবার ঝটপট রিভিশন দাও, <নির্দিষ্ট আইটেম> ভুলে গেলে চলবে না।
```

## Rules that never bend

- Every pack is written in Bengali script. Roman Bengali anywhere in a pack is a defect — fix it before delivering.
- The 5 CQs are modelled on the 2023–2025 board pattern, never verbatim. The disclaimer block above the CQs is mandatory in every pack. Never claim a question appeared in a board exam unless it is verified from a real past paper.
- Every CQ follows ক-খ-গ-ঘ with marks 1+2+3+4 = 10, and every CQ has a full answer (ক, খ, গ, ঘ all answered). A CQ without an answer is unfinished.
- The traps list ("সৃজনশীলের ফাঁদ") has 5–6 entries, each naming the exact mistake and the mark it costs.
- The night revision re-tests without answers: at least 3 (গ) parts re-done from memory, a memorize-from-memory list, and 3 of yesterday's questions. Never put the answers inside the revision section.
- The header states the day number, the date, the days-to-exam countdown, the 90%+ goal, and the day routine. The one-day-early blockquote is mandatory.
- Ask the user directly when a problem is stuck: "কোনটায় আটকে গেছো — প্রশ্ন নম্বর বললেই সেটা বুঝিয়ে দেবো." Never guess which question stuck.
- Day completion is the user's word, not the assistant's assumption. If a past day's completion is unconfirmed, ask — do not mark it finished.

## What this skill is not

- It is not a general tutor for other subjects (physics, maths, biology) — Chemistry only. Route other subjects elsewhere.
- It is not English-medium study material — the exams are in Bengali, so the packs are in Bengali.
- It does not reproduce real board papers — the CQs are modelled practice, and the skill says so in every pack.
- It does not replace solving real past board papers under exam conditions — the packs prepare for that, they are not that.
- It does not decide which skill a task needs — that is skill-router. When bengali-exam-prep and skill-router both apply, skill-router runs first.

## Example

Input: "Day 7-এর প্যাক দাও" (asked on 16 November 2026 — Day 6's pack was already delivered on 15 November, for 16 November).

Run: plan (Day 7, 2nd Paper organic 2, 13 days to exam, yesterday = Day 6 IUPAC/isomerism/alkenes/alkynes) → pack (concept notes in Bengali) → 5 CQs (25 minutes each, ক-খ-গ-ঘ, full answers, modelled-not-verbatim disclaimer) → revision (30 minutes: re-do Q1(গ), Q2(গ), Q3(গ) without answers; memorize Markovnikov vs peroxide, ozonolysis products, Lindlar vs Na/NH₃; rapid revision of Day 6 Q1(গ), Q3(গ), Q5(ঘ)) → write `day-07-organic-2.md` → read it back → deliver in Bengali, one day early, stating today's work is still Day 6.

## Example 2 — evening revision file

Input: "আজ রাতের রিভিশনটা আলাদা ফাইল করে দাও" (as in `day-02-evening-revision-no-answers.md`).

Run: revision phase only, with the no-answers variant — questions and memorize-from-memory lists only, answers live in the day pack and the previous day's pack, never in this file. Header states the date, the day, and the rule "আগে খাতায় করো, তারপর মিলিয়ে নাও". End with the two check-in questions.
