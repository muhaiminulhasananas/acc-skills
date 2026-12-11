---
name: tailored-resume-generator
description: "Use when the user asks to tailor, write or update a resume or CV for a specific job, pastes a job description, or wants an ATS-friendly version of their resume. A team of six focused agents — one per phase — turns the job description into a requirements map, matches the candidate's real experience against it, and delivers a tailored, ATS-friendly resume. Do NOT use for a generic resume with no target job (that is BASE mode inside this skill, never labelled tailored), for a cover letter alone, or for a LinkedIn profile rewrite."
---

# Tailored Resume Generator (Muse)

A resume tailored to one specific job, built by six focused agents — one per phase — so each part gets a dedicated agent and full attention. The original (ComposioHQ/awesome-claude-skills, 79,563 stars) is one flat 345-line skill for Claude Code. This version splits the same work into phases and runs them with Muse's tools: subagents per phase, memory search for the user's real background, and the documents skill for the finished resume.

## When to use

- The user asks to tailor, write or update a resume or CV for a specific job.
- They paste a job description (or a link to one) and want a resume that matches it.
- They want an ATS-friendly version of their resume, or several versions for different roles.
- They are changing careers and need transferable skills emphasised.

## When NOT to use

- A generic resume with no target job — build it with the documents skill instead.
- A cover letter alone, or a LinkedIn profile rewrite — those are separate tasks.
- A one-line fix to an existing resume — make the fix directly.

## The pipeline — one agent per phase

The phases run in order, not in parallel: each phase's output is the next phase's brief. Spawn one subagent per phase with `subagent.spawn`, giving it the phase's sub-skill file as its brief plus the inputs it needs. Do not poll for results; they arrive as handoffs. Phase 0 is a gate: if no job description can be obtained, the pipeline switches to BASE mode (see below) and never calls its output tailored.

0. **Intake** — `skills/intake/SKILL.md`. Input: whatever the user gave. Output: a clean intake pack (job description text + background facts + memory leads + open questions).
1. **Job analysis** — `skills/job-analysis/SKILL.md`. Input: the job description. Output: a requirements map (must-haves, key skills, keywords, priority tiers P1/P2/P3, company signals).
2. **Experience matching** — `skills/experience-matching/SKILL.md`. Input: the requirements map + the user's background. Output: an evidence map (what matches, what transfers, what is missing) + questions where facts are unclear.
3. **Drafting** — `skills/drafting/SKILL.md`. Input: the requirements map + the evidence map. Output: the tailored resume in Markdown.
4. **Proofing** — `skills/proofing/SKILL.md`. Input: the draft + the requirements map. Output: the verified resume + strengths, gaps, interview talking points and cover-letter hooks.
5. **Delivery** — `skills/delivery/SKILL.md`. Input: the verified resume. Output: the finished document artifact + plain-text ATS version + variants on request.

## BASE mode — no job description

If intake cannot obtain a job description from any source (pasted text, link, or file), the pipeline switches to BASE mode:
- Phases 1 (job analysis) and 2 (experience matching) do not run — there is nothing to analyse or match against.
- Drafting writes a base resume from the background facts only, with no job-specific keywords.
- Proofing verifies claims against the background facts only and skips the job-keyword ATS check, noting that it was skipped.
- Delivery labels the output "BASE resume — not tailored to any job" in the first line of the document, in the file name, and in the message to the user. The word "tailored" must not appear anywhere on a base resume.
- Delivery also includes a JD checklist: the exact details still needed to tailor it (role title, must-have skills, years of experience, location, and the full job description text).
- When the user later supplies a job description, run the full pipeline from phase 1 with that description — do not relabel the old base resume.

## Worked examples

1. Tailored run. Input: a pasted job description for a "Junior Android Developer" at a Dhaka startup, plus the user's real background (HSC student, ExampleApp Android app in Kotlin, GitHub repo). Intake reads the description; job analysis maps P1 requirements (Kotlin, Android SDK, GitHub); matching finds direct evidence (ExampleApp, v1.3.8 on GitHub); drafting writes a one-page resume leading with the app; proofing removes one unverified claim ("led a team of 3" — no evidence) to the confirm list; delivery returns the tailored document titled "Resume — Junior Android Developer".
2. No-JD run. Input: the user asks for "a resume" with no job description and no link. Intake asks once for the description; the user has none. The pipeline switches to BASE mode: drafting writes a base resume from the background facts only, and delivery returns it labelled "BASE resume — not tailored to any job" with a JD checklist (role, must-have skills, years of experience, location, full description text) so the user can return with a description later.

## Before you start

- Tell the user the plan: six phases, and that the finished resume comes back as a document they can download.
- The intake phase gathers the two inputs (job description + real background). Never guess a job, degree, date or achievement.

## Assemble and deliver

- The delivery phase builds the finished resume as a document artifact — one page for under 10 years of experience, two pages for 10+ — plus a plain-text ATS version when the user needs one.
- A base resume is delivered with the BASE label and the JD checklist, never presented as a tailored resume.
- Present the resume, then the recommendations from proofing: strengths, gaps, interview talking points, cover-letter hooks.
- If the user wants changes, run only the affected phases again — do not redo the whole pipeline. Another role means job-analysis → matching → drafting → proofing again with the new description; a format change means delivery only; an emphasis change means drafting for the affected sections only.
- Deliver in the language the user is writing in. Copy contact details exactly as the user gave them.

## Rules that never bend

- Every claim on the resume must trace to something the user actually did or told you. An unverified claim goes in a "confirm these" list, never on the resume.
- Never invent jobs, degrees, dates, metrics or skills. A missing number stays missing — do not estimate one.
- Never stretch a claim to fit a job description: do not upgrade a skill level, reword experience to imply a keyword the candidate does not hold, or add a keyword with no evidence behind it. A partial match is labelled "partial", never a match.
- A resume built without a job description is a BASE resume. The word "tailored" must never appear on it, in its file name, or in the message that delivers it.
- ATS-friendly: standard headings, keywords from the job description used naturally, no tables, graphics, headers or footers in the ATS version, both acronym and full term (e.g. "SQL (Structured Query Language)").
- The resume is the user's personal data. Never send it anywhere or share it with anyone except exactly where the user asks.
- No first-person pronouns on the resume. No age, marital status or photo unless the user asks for it.

## Sub-skills

- `skills/intake/SKILL.md` — gather the job description and the real background into a clean intake pack.
- `skills/job-analysis/SKILL.md` — turn the job description into a requirements map.
- `skills/experience-matching/SKILL.md` — map the user's real background onto the requirements.
- `skills/drafting/SKILL.md` — write the tailored resume.
- `skills/proofing/SKILL.md` — verify every claim and add recommendations.
- `skills/delivery/SKILL.md` — build the finished resume and handle variants.
