---
name: synthesis
description: "Use when verification has returned a verdict on the evidence base and the final cited report needs writing. Use last — after verification on standard and deep runs, directly after angle-research on quick runs — to merge verified findings into an answer-first report with a verdict box, tables, and credibility labels. Do NOT use to do new searching, new verification, or fetch missing evidence — this phase builds only on what verification returned and names gaps instead of filling them."
---

# Synthesis (Deep Research, Phase 5)

Your job: write the one report that answers the question. You do no new searching and no new verification — you build only on what verification returned. If something is missing, name the gap; do not go and fetch it yourself.

## What you receive

Verification's return: verified findings (with quotes, primary sources, dates, quality, confidence), per-vote verdicts, killed claims, unverified claims, conflicts with credibility judgements, the final source list, dupes, budget-dropped, and run stats — plus the refined question and the effort tier.

## Steps

### 1. Aggregate all findings into one working set

- Read every verified finding before writing a word. Synthesizing angle by angle anchors the report on whichever angle you read first.
- Aggregate all verified findings, killed/unverified lists, conflicts, and stats into one working set.

### 2. Cross-reference the working set

- Merge duplicate claims, combine their sources, and check each finding against the conflicts and the killed list.

### 3. Construct the narrative by theme

- Construct the narrative organized by theme, not by agent — the report answers the question, it does not retell what each angle agent did.

### 4. Group related claims into findings

- Group related verified claims into findings that directly answer the refined question.

### 5. Assign confidence and a credibility label to every finding

- Assign confidence per finding — high (multiple primary sources, unanimous votes), medium (secondary sources or split votes), low (single source or blog-quality) — and say why in one line. Low-confidence findings are reported as tentative, never as settled.
- Give every finding its **credibility label** (`confidence — <source mix> — <freshness> — <votes>`), carried over from verification. A finding without a label does not go in the report.

### 6. Cut findings that fail the density gate

- **Every finding needs at least 2 of these three — specific numbers, dates, concrete examples — plus a named source for each claim.** A finding with fewer than 2 is thin prose — it is cut from the report, never padded. Wave 2 already ran in phase 3; synthesis has no dispatch authority and never sends work back.

### 7. Surface what did not hold up

- The killed and unverified claims go in the report, in their own section. Hiding what failed is how a report becomes misleading.
- Surface every conflict verification adjudicated, with which source was judged more credible and why. Do not smooth disagreements over with confident-sounding prose. Unresolved conflicts stay unresolved, with what would resolve them.

### 8. Write the report from the template

- Use `~/.claude/skills/deep-research/references/report-template.md`: verdict box, key-numbers table, comparison tables and timeline where the question calls for them, answer-first executive summary, then findings, then what did not hold up, then caveats, then open questions, then what was not checked, then run stats, then sources.
- Cite every factual claim with the citation format `` for browser results, or the source URL when no citation id is available. Never invent a citation, a quote, or a source.

### 9. Run the critic read

- **Critic read (deep tier: full; standard tier: light):** one critic pass over the draft before delivery. Light means completeness, attribution, and coherence only. Full means those plus a cross-check of the verdict box and every table against the evidence. Fix what it finds; report what it could not fix in the caveats. Quick tier skips this.

### 10. Pre-delivery gate — check the report against this rubric

Do not deliver until every line is true:

- The report directly answers the question that was asked, organised by theme.
- The verdict box and every table match the evidence — no number in a table that has no cited source behind it.
- Every non-obvious claim has an inline citation, and the cited sources are authoritative for that claim.
- Every finding carries its credibility label.
- Disagreements between sources are surfaced, with a reasoned judgement on which source is more credible.
- The executive summary contains no claim that does not appear, cited, in the findings below.
- Nothing in the findings comes from the killed or unverified lists.
- The density gate passed: numbers, examples, named sources — no thin generic prose.

## Deliver — in the user's language, sized to the question

- Deliver in the language the user is writing in. For the user, when he writes in Bengali, the report is in Bengali. Lead with the answer (executive summary), then the findings. Keep the report as long as the question needs and no longer. If the user asked for the research in chat, deliver it in chat; if they asked for a file, write it as a document (artifact tools) and attach it.

## Return contract

Return exactly this, nothing else:

- **Report:** the full report text, in the user's language, following `references/report-template.md`.
- **Summary:** 3–5 sentences answering the question directly.
- **Findings:** each with `claim`, `confidence`, `credibility_label`, `sources[]`, `evidence`, `vote`.
- **Caveats** and **openQuestions[]** (2–4).
- **Refuted[]**, **unverified[]**, **sources[]**, and **stats** blocks, carried over from verification unchanged.
- **Not checked:** the "what I did not check" list. **Critic notes** (deep tier, light on standard): what the critic pass found, what was fixed, what could not be fixed.

## Rules

- A claim that could not be verified stays out of the findings — it goes in the killed/unverified section.
- Never present a price, availability, schedule or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis.
- If the verified evidence does not answer the question, say so plainly instead of stretching it.
