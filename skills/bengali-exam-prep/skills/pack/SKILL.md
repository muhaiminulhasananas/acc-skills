---
name: bengali-exam-prep-pack
description: "Use when writing the concept notes of a bengali-exam-prep pack — one section per topic with definitions, conditions, equations and comparisons, plus the 'সৃজনশীলের ফাঁদ' traps list, in the exact delivered-pack layout. Phase 2 of bengali-exam-prep."
---

# Pack (Bengali Exam Prep, Phase 2)

Write the notes the user memorizes. The notes are the pack — if they are vague, the whole day is vague.

## Inputs

- The plan phase's return contract: day, paper, chapter, topics, pack date, countdown, routine, yesterday's topics, boundary sentence.
- The delivered packs (`day-05-industrial-chemistry.md`, `day-06-organic-1.md`) as the format reference.

## Steps

1. Write the header exactly in the pack format: `# Day N — HSC রসায়ন <পত্র>, <অধ্যায়>: <বিষয়>`, then the date/countdown/goal/routine lines, then the one-day-early blockquote from the plan phase.
2. Write section `## ১. মূল নোট — এগুলো মুখস্থ করে ফেলো`. One `###` subsection per topic.
3. In each subsection, write notes as bullets with this content, in this order: definition or rule first, then conditions (temperature, pressure, catalyst), then the equation, then a comparison the board loves (TSP vs SSP, Lindlar vs Na/NH₃, cis vs trans), then a worked example with numbers where the topic has one.
4. Add a "সৃজনশীলের ফাঁদ:" line inside a subsection wherever the topic has a known confusion (e.g. "-ol থাকলে -e বাদ যায়", "জিপসাম শক্ত করে না, জমাট বাঁধা ধীর করে").
5. Write the traps list `### সৃজনশীলের ফাঁদ` with 5–6 numbered entries. Each entry names the exact mistake and the mark it costs ("উল্টে লিখলে নম্বর যাবে", "শুধু 'বেশি' লিখলে নম্বর কাটা যায়").
6. Check every number in the notes: percentages (ইউরিয়া ৪৬.৭% N, TSP ৪৬% P₂O₅), temperatures, pressures, conditions. A wrong number memorized is worse than no number — verify each one against the topic before writing it.

## Return contract

Return to the coordinator:

- `notes_file_section:` the full markdown for the header + section ১ (notes + traps), ready to place in the pack file.
- `topics_covered:` the topics written, in order.
- `numbers_verified:` each number used, with its source topic — or "unverified" for any number you could not check (never present an unverified number as fact).

## Rules

- Bengali script throughout. Roman Bengali anywhere is a defect.
- Chemical formulas, equations, and IUPAC names stay in standard notation (CH₃–CH=CH₂, NH₂CONH₂, propan-2-ol).
- Write "মুখস্থ করে ফেলো" imperatives, not summaries. The user memorizes these notes — every bullet must be memorizable on its own.
- Never write a trap without naming the mistake AND what it costs. A trap that only says "ভুলো না" teaches nothing.
- Never invent a number, a condition, or a comparison. If a value is not known, write the rule without the number and flag it in `numbers_verified`.
