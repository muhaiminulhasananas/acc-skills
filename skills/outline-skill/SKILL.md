---
name: outline-skill
description: "Use when the user asks for an outline, a structure, a plan for a piece of writing, or a table of contents — turning a topic or brief into a structured outline before writing or building, for essays, HSC Chemistry notes, presentations, business plans, app specs and articles. Do NOT use for the writing itself, for research reports (use deep-research), or for managing wiki documents."
---

# Outline Skill (Muse)

Turn one topic or brief into a structured outline — and stop there. The outline is the plan; the writing or building comes after, as a separate step the user asks for.

This skill exists because the GitHub original it was researched from (`sanjay3290/ai-skills`, `skills/outline`) is not an outlining skill at all: it is a Python CLI for the Outline wiki (getoutline.com) — search, read, create and update wiki documents behind an API key. It never turns a topic into a structured outline. This Muse-native version is built from the assigned job instead: a deterministic, phased method for producing an outline, grounded in Muse's real tools, with verification gates the original never had. The one idea kept from the original is its document model — a document has a title, a hierarchy, and an exportable markdown form — applied here to the outline itself.

## When to use

- The user asks for an outline, a structure, a plan for a piece of writing, or a table of contents.
- The user has a topic or a brief and wants to organise it before writing, presenting, or building.
- The user wants to check the shape of a piece (essay, notes, plan, spec) before committing to a draft.

## When NOT to use

- The user asked for the finished piece, not the plan — outline first only if they asked for it; otherwise write directly.
- A sourced research report — use deep-research.
- A single quick fact — answer directly.
- Managing documents in an Outline wiki — the user has no Outline wiki and no API key; this skill does not connect to one and never asks for a key.

## Depth tiers — scale to the brief

| Tier | When | Shape | Verification |
|---|---|---|---|
| quick | A short note, message, or simple topic; user wants it fast | Flat list, 5–8 bullets, 1 level | Light check only (step 4, abbreviated) |
| standard | The default: an essay, study notes, a presentation, a blog post, a short plan | 2 levels, 4–7 top sections, 2–4 points each | Full verification round |
| deep | A business plan, a long assignment, an app spec, a multi-part document | 3 levels, sections with sub-sections, per-section estimates and evidence needs | Full verification + revision round (max 2) |

Never run a deep tier on a quick topic. Never present a quick tier as a verified outline.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the returned outline on disk before the next phase starts. Phase 3 is the only fan-out: one fleshing agent per top-level section, all in the same turn, only on the deep tier.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Brief intake: purpose, audience, output type, length, language, memory check, depth tier |
| 2. Structuring | `skills/structuring/SKILL.md` | MECE hierarchy, ordering logic, depth budget, section titles |
| 3. Fleshing | `skills/fleshing/SKILL.md` | Per-section points, evidence needs, estimates, dependencies, open questions |
| 4. Verification | `skills/verification/SKILL.md` | Coverage, MECE, orphan and order checks, max 2 revision rounds, final outline + handoff |

## Output types — shape follows the job

- **Essay / assignment:** thesis first, then argument sections in logical order, counterpoint if the brief needs one, conclusion that answers the question.
- **HSC Chemistry study notes (Bengali):** syllabus-aligned sections, definitions → concepts → worked examples → common mistakes → practice questions. Always in Bengali script, exam language first.
- **Presentation:** one idea per slide-group, hook → body → takeaway; each section states its slide count.
- **Business plan / doc (ShopExample):** problem → solution → market → model → rollout → money → risks; every section states what decision it supports.
- **App / tech spec (ExampleApp, Vercel + Supabase):** goal → users → features → data → screens/flows → stack → risks → milestones; every feature maps to a user need.
- **Article / blog:** hook → context → points in order of interest → practical takeaway.

## Worked examples

**Example 1 — standard tier, HSC Chemistry.** the user: "অধ্যায় ৫ শিল্প রসায়ন — নোটের আউটলাইন দাও।" Scoping picks standard tier, Bengali, study-notes shape, syllabus-aligned. Structuring gives 5 sections (পরিচিতি, শিল্পে রাসায়নিক প্রক্রিয়া, গুরুত্বপূর্ণ শিল্প, পরিবেশগত দিক, অনুশীলনী). Fleshing adds per-section key points, one worked example each, and common mistakes. Verification checks every syllabus point is covered and no section overlaps another. The outline is delivered in Bengali; the notes themselves are a separate step.

**Example 2 — deep tier, ShopExample.** the user: "ShopExample-র বিজনেস প্ল্যানের আউটলাইন বানাও।" Scoping records purpose (SME grant submission, 30 Nov 2026), audience (loan officers), and the known rollout (example-city first, then example-port-city month 11, Gazipur month 20). Structuring builds the plan sections in submission order. Fleshing adds per-section figures needed and open questions (Gazipur targets, §12 recalculation). Verification flags that the §12 numbers depend on the rollout order and lists them as open, not invented.

**Example 3 — quick tier.** the user: "একটা ছোট ব্লগ পোস্টের আউটলাইন দাও — ওজন বাড়ানোর খাবার নিয়ে।" Scoping picks quick tier, flat list of 6 bullets, no verification round beyond a light check. Delivered in minutes, no fan-out.

## Rules that never bend

- **Outline only.** Never write the full piece inside this skill. The outline ends with a handoff note ("ready to draft from"), not a draft. If the user then asks for the draft, that is a new step.
- **Never invent facts.** A number, date, or claim the outline needs but nobody supplied goes in as an open question, never as a made-up fact. ShopExample figures, exam syllabus points, and app details come from the user or his files, not from guessing.
- **Bengali for exam work.** HSC Chemistry outlines are in Bengali script, always — the exams are in Bengali.
- **MECE or say so.** Sections must not overlap, and together they must cover the brief. If the brief cannot be made MECE, say which part overlaps or is uncovered instead of hiding it.
- **Fixed budgets.** Depth tiers cap sections and levels (see each phase). A deep tier never becomes an endless tree.
- **Approval before any outward action.** An outline never sends, posts, or publishes anything. If the user asks to share it, that needs their explicit approval first.
- **No passwords, tokens, or API keys** — in chat or in skill files, ever. This skill needs none.
- **Token discipline.** Never pad the outline to look thorough, never fake completeness, never retry endlessly. Max 2 revision rounds in verification, then deliver what exists with its gaps named.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one fleshing agent per top-level section in phase 3, deep tier only.
- `muse.memory_search` — check what is already known about the topic from the user's own context before structuring (ShopExample rollout, exam syllabus, app decisions); his own records outrank a web guess.
- `browser.search` / `browser.open` — only when the outline needs grounding in facts the brief does not supply (e.g. current competitor facts for a ShopExample section); a search snippet is not a fact — mark it as "to verify" in the outline.
- `muse.write` — save the final outline as a markdown file under `~/workspace/` when the user asked for a file; otherwise deliver it in chat.
- Artifact tools — build the outline as a document only when the user asked for a file.
