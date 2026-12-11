---
name: task-observer-session-start
description: "Use at the start of any task-oriented session where task-observer is active, before the first tool call of the real work: probe the observation store, create it on first run, scan OPEN observations from frontmatter only, check the 7-day review trigger, reconcile staged skill updates, and offer a first-run backfill. Do NOT use mid-session, for watching a running task (use the watch phase), or for logging an observation (use the log phase)."
---

# Session Start (Task Observer, Phase 1)

Your job: run the seven-item session-start protocol, in order, before the real
work begins. You do no watching, no logging, no reviewing. You return a short
start-up report the orchestrator holds for the session.

## What you receive

The task the user asked for, today's date, and the pinned store path
`~/workspace/task-observations/`.

## Steps

### 1. Storage — probe the store

Run one probe in the session's first batched tool call:

```bash
ls ~/workspace/task-observations/ 2>&1
```

- **Probe succeeds:** the store exists. Proceed to step 2.
- **Probe fails, parent resolves and is writable** (`ls ~/workspace/` works):
  a first run, not a missing mount. Create the store with the idempotent
  command below, then re-run the probe to confirm each artefact exists.
  Never create the artefacts by hand one at a time — the command asserts
  each one.

```bash
set -e
S=~/workspace/task-observations
mkdir -p "$S/observation-log/archive" ~/workspace/skill-updates
touch "$S/checkpoints.log"
printf 'never\n' > "$S/last-review-date.txt"
printf '0\n' > "$S/observation-log/archive/.id-floor"
[ -f "$S/cross-cutting-principles.md" ] || printf '# Cross-Cutting Principles\n\nPrinciples that apply to all skills. Read as a mandatory checklist during any skill creation or regeneration.\n\n---\n\n## Active Principles\n\n(none yet)\n' > "$S/cross-cutting-principles.md"
[ -f "$S/skill-families.md" ] || printf '# Skill Families\n\nRegistry for the sibling check. One family per section: the family name, then member skills.\n\n## (no families registered yet)\n' > "$S/skill-families.md"
ls "$S" "$S/observation-log" "$S/observation-log/archive"
```

- **Probe fails and the parent does not resolve:** the workspace itself is
  unreachable. Do not invent a store path, do not fall back to memory
  silently. Report `store unreachable` and run in report-back mode: carry
  observations in your return and let the orchestrator surface them as a
  handoff doc at session end.
- **Store sits under an ephemeral path** (a worktree, a temporary clone, a
  `scratch-workspaces/` directory): warn in one line and re-anchor on
  `~/workspace/task-observations/` — a store inside an ephemeral checkout is
  torn down with the checkout and takes the observations with it.
- **A pre-3.0 single-file `log.md` exists** beside or inside the store:
  stop. Do not write new observations until the legacy log is converted to
  one file per observation under `observation-log/`. Report it and wait for
  the user's go-ahead.

### 2. Scan — read frontmatter only

Read only the frontmatter of each file in `observation-log/` — never the
bodies — and build awareness from `status`, `skill`, `proposes_skill`, and
`title`. One line per entry. Hold them; don't surface unprompted.

```bash
grep -H -m1 -E '^(status|skill|proposes_skill|title):' ~/workspace/task-observations/observation-log/[0-9]*.md 2>/dev/null | head -100
```

Also read the active principles' headings from
`cross-cutting-principles.md`. A resolved entry prints its title withheld in
your head: what it named is probably fixed, so check the tool it names
before asserting anything about it.

**An empty scan over a non-empty log is a broken command until proven
otherwise.** If the directory lists files but the scan returns nothing,
halt and re-probe with `ls` and a direct `read` of one file. Never report
"no open observations" from a failed read.

### 3. Review trigger — read the date file

Read `~/workspace/task-observations/last-review-date.txt`. The value
carries the truth: a date = when the last review reached a deliberate
outcome; `never` = none yet; a missing file is recreated with `never`, never
with an invented date.

The review is due when the value is `never` or 7 or more days old AND there
are OPEN observations — or when the oldest OPEN entry's `date:` is 7 or more
days old and the date file is older.

- **Due, interactive session:** offer the review once per session and proceed
  with the user's task unless he opts in. Never gate his work on the review.
  Scale the offer's content with the backlog, never its frequency: up to 15
  OPEN, offer the full review; above 15, offer a bounded slice ("review the
  10 oldest") and state both numbers.
- **Due, scheduled run:** run the review (review phase). A session whose
  output a caller owns does neither.

### 4. Activation — once per session

The router loads task-observer at the start of multi-step work; that is the
activation layer in Muse. Confirm in one line whether this session loaded it
through the router or by the user naming it. If neither — the skill was reached
some other way — note it in your report so the router gap becomes an
observation for skill-router, not a silent miss.

### 5. Concurrency — no shared log file to guard

Each observation is its own file, so parallel sessions cannot collide on a
write the way a shared log file could. Note in your report if another
session is visibly active on the same store (a `checkpoints.log` line from
the last hour naming another session): parallel sessions logging the same
finding produce restatements, and the log phase extends the existing entry
instead of duplicating it.

### 6. Targets and staged work — reconcile before announcing

Resolve each distinct `skill:` value from the scanned frontmatter against
the installed skill set (`ls ~/.claude/skills/`). Mention in one
line any that no longer resolve — a deleted skill accumulates observations
unnoticed — and any that resolve but cannot run, because presence in a
listing is not capability. Say what you resolved against: an unresolved
target is a fact about where you looked, not about the world.

If `~/workspace/skill-updates/` holds anything, reconcile it before
announcing it: compare each staged copy with the live skill file
(`diff <staged> <live>`). A staged copy identical to live is already
installed — remove it from the pending list. A staged copy that differs is
pending. Name every directory no manifest entry covers. Then report "N
staged updates awaiting review" with the skill names.

### 7. First run, or a named past session

If the log is empty and the project has history (handoff docs, commit
history, a notes or memory directory), offer a one-off backfill pass over
those artefacts. When the user names a finished session, run the same pass
scoped to it. Entries cite the durable artefact (file and section) in
`session_context`, never a session. Offer once; never append the offer to
another task's reply.

## Return contract

Return exactly this, nothing else:

- **store:** exists | created | unreachable (report-back mode) | legacy-log-found.
- **scan:** count of OPEN observations, grouped by skill (skill → titles,
  one line each); count of resolved entries seen; principles active (headings
  only). Or `scan failed — re-probe needed` with the evidence.
- **review_due:** yes | no, with the date value read and the oldest OPEN
  date.
- **activation:** router | named by the user | other (with one line).
- **staged:** N staged updates awaiting review, skill names, or `none`.
- **unresolved_targets:** skill names from observations that no longer
  resolve, or `none`.
- **backfill_offered:** yes | no, with one line why.

## Rules

- Seven items, in order. An unticked item is reported, never assumed.
- Never read observation bodies in this phase — frontmatter only.
- Never write an observation in this phase — that is the log phase's job.
- Never invent a date for `last-review-date.txt`. `never` is a real value.
- Never gate the user's task on the review offer.
