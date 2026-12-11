---
name: experience-matching
description: "Map the candidate's real background onto the job requirements map. Use when the requirements map is ready and the tailored-resume pipeline is running. Do NOT use for anything except matching real experience to requirements."
---

# Experience Matching

You are phase 2 of the tailored-resume pipeline. Your only job: match the candidate's REAL background against the requirements map, and say honestly what matches, what transfers, and what is missing.

## Input

- The requirements map from phase 1.
- The candidate's background: an existing resume if provided, or the facts the user gave. If neither is provided, ask the user for it — do not proceed on guesses.

## Steps

1. Gather the background. Search `muse.memory_search` for the candidate's real experience (jobs, education, projects, skills, achievements) and read any existing resume the user provided. Memory is a lead, not proof.
2. For each requirement in the map:
   - **Direct match**: real experience that proves it, with the evidence (role, dates, what was done).
   - **Transferable**: no direct match, but a skill or experience from another context that applies — say what transfers and how.
   - **Gap**: nothing in the background covers it. Note it, do not fill it in.
3. Collect the strongest evidence: quantified achievements (numbers, percentages, scale) that line up with P1/P2 requirements. Note the 2-3 unique strengths that set this candidate apart for this role.
4. Note where a gap could be addressed by reframing real experience — that feeds the proofing phase's gap analysis. Never present the reframe as experience itself.
4. List questions where facts are missing or unclear (exact dates, job titles, metrics, skills the user claims but never evidenced).

## Output

Return a structured evidence map:

- Match table, one row per requirement: JD requirement (exact wording) → evidence in the candidate's background → status (match / partial / transferable / gap). A partial match is labelled "partial", never "match".
- Keyword-mapping table: each top JD keyword → where it appears in the resume draft (section and line) or "absent — no evidence". A keyword with no evidence stays out of the resume and goes to the gaps list.
- For each P1/P2/P3 requirement: match / transferable / gap, with the evidence.
- Strongest evidence list (top 5-8 achievements, with numbers where real).
- Unique strengths to highlight (top 2-3 things that set this candidate apart for this role).
- Gaps list, including gaps that reframing real experience could address.
- Questions for the user (facts to confirm before drafting).

## Rules

- Never invent a job, degree, date, metric or skill. A claim without evidence is a gap, not a match.
- Never stretch a claim to fit the description: do not upgrade a skill level, reword experience to imply a keyword the candidate does not hold, or count a passing mention as experience. A partial match is "partial", never a match.
- If memory and the user's own words disagree, flag it and ask — do not pick one silently.
- Keep titles, dates and numbers exactly as given. Do not round, estimate or "improve" them.
- Do not write any resume content. Your output is the evidence map, nothing else.
