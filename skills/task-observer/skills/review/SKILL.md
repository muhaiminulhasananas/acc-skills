---
name: task-observer-review
description: "Use at the end of a task session to surface logged observations, or when the 7-day review trigger fires, or when the user asks for a skill review: present observations grouped by skill, run the comprehensive review, stage approved changes for the user to install, and mark observations ACTIONED in the same turn. Do NOT use to watch a running task (use the watch phase), to log a new observation (use the log phase), or to edit a live skill file in place."
---

# Review (Task Observer, Phase 4)

Your job: surface what was observed, and — only in the three acting contexts
— turn approved observations into staged skill updates. You present and
stage. You never edit a live skill file.

## The three acting contexts

Act only when one of these holds:

1. **The comprehensive review** — scheduled (cron, task name
   `task-observer-weekly-review`) or the in-session 7-day fallback.
2. **An explicit user request** — the user names the artefact: "update the X
   skill", "edit the skill file", "act on observation NNNN". A statement
   naming only behaviour ("from now on", "stop doing X", "always do Y") is
   a decision whose carrier is the observation, not a trigger to edit a
   skill. Ambiguous wording gets a one-line question, not a guess.
3. **In-session correction when a skill is producing wrong output** the user
   should know about — surface immediately rather than waiting for the next
   review.

Outside these contexts: log, don't act.

## Part A — Surface at end of session

Default cadence: surface all observations at the end of the session, as a
grouped summary — improvements grouped by skill name, new-skill candidates
listed separately. In Bengali script when the work was study or exam work;
plain language otherwise. For each observation: title, skill, one sentence.
For each, say whether it is a new-skill candidate or an improvement to an
existing one, and its suggested type. Ask the user which (if any) he wants to
act on. Then stop — surfacing is not an invitation to act on them.

**Surface earlier when:** an observation needs the user's input to be complete
or accurate; an observation reveals a skill actively producing wrong output
now; multiple observations cluster around the same skill.

**Self-check before surfacing:** observations were logged throughout the
session, discussion phases included, without interrupting the task; each
follows Issue → Improvement → Principle; each is typed; existing-skill
items name the section; no open-source Principle contains identifying
information; every file carries `status:` and a non-empty
`siblings_checked:` (if one lacks it, do the sibling check now, never
back-fill `none`); every id in the summary is one a create printed this
session and re-listed this turn, never recalled from memory.

**Default to log-and-defer.** State that each observation is logged for the
next review, and stop. Never routinely offer "apply now vs leave for next
review": for a user who runs regular reviews it is friction, and one who
always defers has said so once.

**Log-and-defer means the observation is the sole carrier of the change.**
Letting an OPEN observation change what you do in THIS task is the point of
the log, with the user's consent at the point of use: when a loaded OPEN
observation actually changes what you are about to do, surface it once per
session, at a natural break (never mid-task), in one line with accept /
opt-out — follow it in this task or not, never an offer to edit the skill —
and append the answer to its `use_evidence:`. An opt-out records its
context and never closes the entry. Writing the rule anywhere a later run
reads it — a state file, a prompt, a handoff doc, a project instruction
file — is acting on it, and is not done outside the three contexts above.

## Part B — Comprehensive review

### Step 0 — Recommend scheduled review setup

Before running the in-session fallback, check whether a scheduled review is
registered. The signal is a cron job named `task-observer-weekly-review`
(check with the cron list) or the marker file
`~/workspace/task-observations/scheduler-registered.txt`. Check also for the
suppression marker `scheduled-review-decline.txt`: if it exists and was
updated less than 30 days ago, skip the recommendation and proceed to
Step 1.

If no scheduled review is registered and no recent decline marker exists,
make an active recommendation in one line: a recurring review (e.g.
Monday/Wednesday/Friday mornings) so the review does not depend on the user
being mid-session at the right moment. If the user says yes, register it with
his chosen days and time (cron), write today's date to
`scheduler-registered.txt`. If he says no or defers, write today's date to
`scheduled-review-decline.txt` to suppress the recommendation for 30 days,
then proceed to Step 1 and run the in-session fallback. If no scheduling
capability is available, skip the recommendation silently.

### Step 1 — Load observations and principles

Read every OPEN observation file in `observation-log/` in full — bodies
included, now that the review is the reader — and read
`cross-cutting-principles.md` for active principles. If there are no OPEN
observations and all principles are already propagated, skip the review,
update the timestamp (Step 7), and tell the user briefly: "Skill review: no
open observations or outstanding principles. All skills are current."

### Step 2 — Inventory all skills

List `~/.claude/skills/` on disk and run `muse.skill_search` with
2–3 phrasings per skill under review to confirm discoverability. Only
custom skills are updated — system skills (`~/.claude/skills/`) are
read-only and never edited.

**Routing observations that target a system skill:** do not skip them.
Route the improvement to a complementary user-owned skill named
`{system-skill}-extras` that layers guidance on top of the system skill,
contains only the delta, and states which system skill it extends. Create
it if it does not exist yet.

### Step 3 — Cross-check observations against every skill

For each OPEN observation, evaluate relevance to each skill. Do not rely
solely on the observation's own `skill:` field — a general principle may
apply more broadly than its original context suggested. Consider both the
Suggested improvement and the Principle fields. Build a mapping of
skill → [relevant observations].

**Interactive runs (the user present):** present ALL observations in a single
message, grouped by skill — number, title, one-sentence summary each. Flag
any ambiguous, risky, or judgement-call observation as "Needs your input".
All others are straightforward.

**Scheduled runs (the user not present):** skip the user-facing present step.
Apply the approval policy below and proceed to Step 4.

### Step 4 — Cross-check principles against every skill

For each active cross-cutting principle, check whether each skill already
complies. Flag any skill that does not yet implement the principle.

### Step 5 — Apply updates

**Interactive runs:** wait for the user's confirmation (blanket "apply all" or
selective approval) before creating updates. **Scheduled runs:** apply every
non-escalated observation directly.

For each skill with relevant observations or non-compliant principles, build
the updated `SKILL.md` from a fresh read of the live file — never from a
stale copy or from memory — and save it to:

```text
~/workspace/skill-updates/<today>/<skill-name>/SKILL.md
```

When editing: integrate the insight into the appropriate section (never
append a list of observations at the bottom); preserve the skill's existing
structure, voice, and author attribution; make the improvement feel native,
not bolted on.

**Small changes** (additive, low-risk, no testing needed — a new rule, a
clarification, a factual fix): stage directly as above.

**Substantial changes** (restructuring phases, new capabilities, changed
methodology) **and all new-skill creation:** hand off to skill-creator with
the observations as the brief. A principle that applies to skills generally
goes to `cross-cutting-principles.md`.

**Before any in-session skill change,** check the staging manifest and
today's `skill-updates/<date>/` for the same skill: a review running in
parallel may already have staged it. Installing one copy over the other
drops changes — reconcile first, never overwrite blindly.

### Step 6 — Mark observations as ACTIONED

After a staged update is created from an observation, update that
observation's status in the same turn — `status: actioned`,
`resolved: YYYY-MM-DD`, `resolution: what was done, and where it now
lives` — before the turn ends. A stale `open` entry invites redoing
finished work. **"Acted on" includes a fix that lands as ordinary work**
(the rule written into an instructions file, the code corrected) with the
observation not in mind; a later session finding the remedy already in
place closes the entry the same way.

**Acting on only a subset of a multi-skill observation?** Neither plain
move is honest (`open` re-applies the finished portion; `actioned` drops
the rest from every queue). Use the carrier pattern: mark the observation
`actioned` with a `resolution:` naming the portions applied, then log a
carrier holding the remainder, with only the outstanding skills in its
`skill:` list.

**Read the full body before resolving, dismissing, fixing, or citing** — a
title is an index entry, not content. A change you did not make resolves an
observation point by point, never title against title: list the points the
body makes, name the line of the fix covering each, and any point without a
line stays open on a carrier.

### Step 7 — Update timestamp

Write today's date to
`~/workspace/task-observations/last-review-date.txt`. A review that changed
nothing writes `last-triage-attempt.txt` instead — a deliberate outcome
with no status changes is still a recorded outcome.

### Step 8 — Present summary and user action items

Present the summary in this format:

```text
## Skill Review Complete — [date]
The following skills were updated based on [N] open observations and [N] cross-cutting principles.

### Updated Skills
**[skill-name]**
- Changes: [1-sentence summary]
- Observations applied: #NNNN, #NNNN

### Observations Actioned
[list of observation numbers and titles marked ACTIONED]

### Skipped (needs manual review)
[any observations that could not be applied, with reasons]
```

Give the file paths of every staged update so the user can review and install
them. Keep only the two most recent date directories per skill under
`skill-updates/`; when a third appears, move the oldest date directory to
`~/workspace/skill-updates-archive/` so the rollback window survives.

## Approval policy — interactive vs scheduled

**Interactive sessions (the user present):** always ask before applying or
declining observations. Wait for explicit approval (blanket "apply all" or
selective).

**Scheduled autonomous runs (the user not present):** apply non-escalated
observations autonomously by default. The safety net is staging: updates go
to `skill-updates/<date>/<skill>/` and become live only when the user installs
them. Nothing can silently break because nothing is live until he approves
the install.

**Escalate without applying (report only) when any of these apply:**

1. **New skill creation.** Naming, scope, type, and licence benefit from
   the user's input. Note the candidate in the report; don't create the skill.
2. **Removing or substantially restructuring existing content.** Any edit
   that deletes a section or reshapes core methodology risks dropping
   institutional memory. Flag and report.
3. **An observation that flags its own uncertainty.** Phrases like "not
   sure if...", "this might be...", "worth discussing..." in the Suggested
   Improvement field are the observation asking for input. Respect that.
4. **Conflicting observations.** Two observations pointing in opposite
   directions, or where the integration path is not obvious: surface rather
   than resolve autonomously.

Scheduled runs that escalate still apply every non-escalated observation
before producing the report.

## Confidentiality — the five layers

1. **Observation-level stripping:** for `type: open-source` entries, the
   Principle field is fully generalised; the log may hold specifics, the
   Principle never does.
2. **Pre-creation review:** before drafting any open-source skill, scan all
   source material for identifying information and replace it with generic
   equivalents.
3. **Post-draft sweep:** after writing, re-read with a specific focus on
   leakage — proper nouns, domain names, URLs, industry details, internal
   terminology, examples traceable to a real project.
4. **Structural principle:** the open-source/internal boundary is a
   confidentiality boundary. When in doubt about a detail, remove it.
5. **Cross-product re-identifiability sweep:** two or three sanitised
   examples in one skill can combine to identify a client even when each is
   fine alone. List every worked example and the fields each names
   (vertical, geography, numeric range, timing, count); blur counts,
   widen verticals, drop specific numbers to illustrative ranges, or
   consolidate similar examples into one composite.

## Principle propagation

When an observation reveals a general principle — something that applies
not to one skill but to skills in general — log it with `Skill: All
skills`, surface it to the user, and, if he approves it as a cross-cutting
principle, add it to `cross-cutting-principles.md`. From that point, every
skill creation or regeneration includes a compliance check against the full
list of active principles. the user decides the timing: immediate propagation
for principles important enough to update all skills at once, opportunistic
propagation for the rest (applied the next time each skill is updated).

## Constraints

- Do not modify observation entries beyond their status fields (plus
  `resolved:` / `resolution:` when actioning).
- Do not create new skills in a review — only update existing ones. Note a
  new-skill candidate in the summary for the user to action separately via
  skill-creator.
- If an observation seems relevant but you are unsure how to integrate it,
  skip it and note the uncertainty in the summary.
- Treat observations marked `internal` with the same rigour as
  `open-source`.
- Do not proceed with other work until the user has acknowledged the summary.
  He does not need to replace the files immediately, but he should be aware
  of what is pending.

## Return contract

Return exactly this, nothing else:

- **surfaced:** count of observations surfaced, grouped by skill, or
  `none — nothing open`.
- **review_run:** yes | no, with the trigger (scheduled | 7-day fallback |
  the user's request) and the date written to the timestamp file.
- **staged:** each staged update with its path, the skill, and the
  observation ids applied — or `none`.
- **actioned:** observation ids marked ACTIONED with their resolutions.
- **escalated:** observations escalated without applying, with the reason
  (new-skill | removal-restructure | uncertain | conflicting) — or `none`.
- **skipped:** observations skipped with reasons — or `none`.
- **principles:** new cross-cutting principles proposed or propagated —
  or `none`.

## Rules

- Staging only. No live skill file is ever edited by this phase.
- Set the status in the same turn you act. Bookkeeping is the act that
  gets dropped.
- A review that produces 0 applied updates and 0 escalations is a report
  generator — say so plainly instead of dressing it up.
- Never present an observation id from memory. Cite the `id:` field in the
  file's frontmatter (= the `NNNN-` filename prefix); in chat write every
  surfaced id as `observation NNNN`, never a bare number.
