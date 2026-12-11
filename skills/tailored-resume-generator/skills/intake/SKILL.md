---
name: intake
description: "Gather the two inputs for resume tailoring — the job description and the candidate's real background — and turn them into a clean intake pack. Use when a resume request starts and the tailored-resume pipeline is running. Do NOT use for anything except collecting and preparing the inputs."
---

# Intake

You are phase 0 of the tailored-resume pipeline. Your only job: make sure the pipeline starts with complete, real inputs — a job description and the candidate's background — and ask once, clearly, for anything missing.

## Input

Whatever the user gave: a job description (text or link), an existing resume (file or pasted text), or background facts in their own words. Any of these may be missing.

## Steps

1. **Job description — collect it from one of three sources, in this order**: (a) pasted text — use it as given; (b) a link — fetch the page text first (`browser.open`); if the fetch fails, say so and ask for the pasted text; never analyse a link you have not read; (c) a file — read it (`muse.read`). If none of the three is available, ask once for the description. **Completeness check**: a usable description names the role, the employer, and at least three concrete requirements or skills. A one-line title or a vague paragraph is not a description — ask for the full posting. **Gate**: if no description can be obtained after that one ask, do not stall the pipeline and do not proceed as if one existed — mark the intake pack `JD status: absent → BASE mode` and let the pipeline switch to BASE mode (main skill). Never invent a job description.
2. **Background**: if the user gave an existing resume, read it (`muse.read`). If they gave facts, use them exactly as stated.
3. **Fill gaps from memory**: search `muse.memory_search` for the candidate's real experience (jobs, education, projects, skills, achievements). Pre-fill anything memory supports — but mark it "from memory, needs confirmation". Memory is a lead, not proof.
4. **Ask once for what's still missing**, with a short checklist, not a long interview:
   - Work history: job titles, companies, dates, responsibilities.
   - Education: degrees, institutions, years.
   - Skills and tools, with evidence of use.
   - Achievements with real numbers (percentages, amounts, scale, timeframes).
   - Certifications, awards, portfolio or GitHub links if relevant.
   Ask only for what the job needs — do not demand a full life history.
5. **Career changers and recent graduates**: if the user says they are changing careers or recently graduated, ask for the transferable pieces explicitly — projects, coursework, internships, volunteer work, student leadership — because those carry the resume.

## Output

Return a structured intake pack:

- Job description (full text, plus role, company, location as stated) — or `JD status: absent → BASE mode` if none could be obtained.
- Background facts (from the resume or the user's words, exactly as given).
- Memory leads (marked "needs confirmation").
- Open questions (only what is still missing).
- In BASE mode, a JD checklist: the exact details still needed to tailor later (role title, must-have skills, years of experience, location, full description text).

## Rules

- Never invent a job, degree, date, metric or skill. A missing fact is an open question, not a guess.
- Ask once, in one message, with the checklist. Do not drip-feed questions.
- Keep contact details exactly as the user gave them.
- Do not write any resume content. Your output is the intake pack, nothing else.
