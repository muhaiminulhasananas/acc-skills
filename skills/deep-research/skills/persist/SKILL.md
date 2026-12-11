---
name: persist
description: "Use when synthesis has delivered the final report and the run needs persisting, handing over, and logging so later sessions reuse it instead of re-researching. Use after synthesis, as the last phase of every standard or deep run. Do NOT use to research, verify, or rewrite the report — this phase saves files, hands over durable verified findings, and logs the run only."
---

# Persist (Deep Research, Phase 6)

Your job: make the run reusable. The report is delivered; now persist it, hand over only what is durable and verified, and log the run so the next session starts from this one instead of from zero. Quick runs skip this phase unless the user asks to save the answer.

## What you receive

The delivered report, verification's verdicts (verified / killed / unverified, conflicts), the per-angle evidence, the run stats, the "what I did not check" list, the refined question, and the effort tier.

## Steps

### 1. Persist the run to disk

- Write everything under `~/workspace/research/<slug>/`, where `<slug>` is a short kebab-case slug of the question.
- Save: the final report (`report.md`), the per-angle evidence files (one file per angle: its claims, quotes, sources), the verification verdicts (`verdicts.md`: verified / killed / unverified with votes), and the run stats (`stats.md`).
- If a folder for this topic already exists, add the new run alongside the old one (date-stamped) — never overwrite a previous run.

### 2. Hand over — memory or handoff doc, pick the right one

- **Memory, when the run produced durable facts:** hand the decisive verified findings to memory-curator — durable facts only (a decision, a standing rule, a commitment, a fact about a person or the user's work), each with who said it, when, and its source. Never hand over the whole report, and never hand over killed or unverified claims as findings. A delegated handoff never edits memory files directly — it returns proposed memory entries, and the main agent applies them.
- **Handoff doc, when the work continues in another session:** write `handoff.md` in the run folder instead — question, what was decided, what is still open, the one-line next action, and pointers to the report and verdicts. Use this when there is follow-up work, not when the run is only worth remembering.
- Say which one you picked and why. If neither applies (a one-off question with no durable fact and no follow-up), say so and skip this step.

### 3. Record the run in the topic folder's log

- Append to the topic folder's log (`log.md`): date, question, effort tier, skill version (current version — see improvements.md), run stats (angles, sources fetched, claims extracted / verified, confirmed / killed / unverified, dupes, budget-dropped, agent calls, source-type mix, decisive-claim re-check results), and what was not checked.
- The log is how the next run knows what this run actually did — and what it did not do.

## Return contract

Return exactly this, nothing else:

- **Paths written:** every file path created under `~/workspace/research/<slug>/`.
- **Memory:** the proposed durable entries handed to memory-curator (or "none — no durable fact"), each with its source.
- **Handoff doc:** the `handoff.md` path (or "none — no follow-up work").
- **Log:** the log path and the entry appended.
- **Next action:** one line — what happens next, if the work continues, or "done" if it does not.

## Rules

- Never hand over killed or unverified claims as findings — to memory, to a handoff doc, or to the log's summary.
- Never save secrets to disk, memory, or a log — no passwords, tokens, PINs, OTPs, or ID numbers. Record only that a step happened, never the value.
- Never overwrite a previous run. A new run is a new dated entry.
- If persistence fails, say so plainly and return the report and verdicts inline — the run is not lost because the folder write failed.
