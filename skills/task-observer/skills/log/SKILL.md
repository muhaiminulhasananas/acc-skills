---
name: task-observer-log
description: "Use when an observation candidate arrives during a task session — a user correction, a stall the watch phase flagged, a rule Aho broke, a repeated workflow, or a pattern worth capturing: write it to the observation log as one file per observation, with the id derived immediately before the write. Do NOT use to watch a running task (use the watch phase), to surface observations (use the review phase), or to edit a skill file."
---

# Log (Task Observer, Phase 3)

Your job: turn one observation candidate into one durable file in the
observation log, then verify it landed. You write files. You change no skill.

## What you receive

The candidate: what happened, the session context, the target skill (or the
new-skill working name), and the type (`open-source` or `internal`).

## Step 1 — Generalisability test

Before writing, answer these three questions. Two or more "no" answers means
the candidate is task context, not an observation — drop it and say why in
one line.

1. Would this matter in a different session doing similar work?
2. Does it name a rule, a workflow step, or a decision — not a one-off fact
   about this instance?
3. Can it be written without private information the skill must not carry
   (names, domains, secrets, project specifics for an open-source entry)?

## Step 2 — Restatement check (before writing)

List the OPEN observations that name the same target skill right now — never
from the session-start scan, which a parallel session's write makes stale
within minutes:

```bash
grep -l -E '^(skill|target_file):.*<bare-skill-name>' ~/workspace/task-observations/observation-log/[0-9]*.md 2>/dev/null
```

Read the titles of the matches. If the finding is the same one restated —
the same rule, the same failure shape, a different example — extend the
existing entry instead of creating a new file: append the new instance to
its body, add the session to `session_context`, and rewrite `title:` so it
still names the finding in one line. Never append the new instance to the
title; the title stays under 200 characters.

## Step 3 — Sibling check (before writing)

Resolve the target against the family registry at
`~/workspace/task-observations/skill-families.md`. For each sibling, either
add it to `skill:` or say in the body why it does not apply. Fast test:
**could this sentence survive having the tool's or subject's name removed?**
If yes, it belongs to every sibling. Record the outcome in the mandatory
`siblings_checked:` field, including the verdict "checked — instance
specific, no propagation". A one-entry `skill:` list looks the same whether
the siblings were evaluated or never considered; only the recorded field
makes the absence of the judgement visible. When no family exists, record
`none — no family registered`.

## Step 4 — Validate the target at write time

- `skill:` names a skill that exists now and performs the operation the
  Issue describes, written as its bare name.
- If the right home is not a skill — an instructions file, a memory note, a
  ledger a routine reads — put that path in `target_file:`.
- A skill not yet built goes in `proposes_skill:`.
- `skill:` and `proposes_skill:` are always lists; either list may be empty.

## Step 5 — Derive the id immediately before the write

Run this snippet immediately before EVERY write, including the first and
only one of a session. An earlier read of the log is not a substitute, and
the id the session-start scan printed is never an input to a write. The
snippet first sweeps stale resolved files into `archive/` — archival rides
inside the id command, so it cannot be skipped without failing the write.

```bash
d=~/workspace/task-observations/observation-log
today=$(date +%F)
# Sweep: move already-resolved files (status actioned/declined/superseded AND resolved: before today) to archive/
( cd "$d" && for f in [0-9]*.md; do
  [ -e "$f" ] || continue
  st=$(awk '/^---$/{c++} c==1 && /^status:/{print $2; exit}' "$f" | tr -d '"')
  r=$(awk '/^---$/{c++} c==1 && /^resolved:/{print $2; exit}' "$f" | tr -d '"')
  case "$st" in actioned|declined|superseded) [ -n "$r" ] && [ "$r" \< "$today" ] && mv -n "$f" archive/ ;; esac
done )
floor=$(sed '1!d; s/[^0-9]//g' "$d/archive/.id-floor" 2>/dev/null); floor=$((10#${floor:-0}))
hi=$(for p in "$d"/[0-9]*.md "$d"/archive/[0-9]*.md; do [ -e "$p" ] && basename "$p"; done | grep -oE '^[0-9]+' | sort -n | tail -1); hi=$((10#${hi:-0}))
next_id=$(( (hi > floor ? hi : floor) + 1 ))
f="$d/$(printf '%04d' "$next_id")-<slug>.md"
[ -e "$f" ] && { echo "COLLISION — id $next_id already used; re-derive"; exit 1; }
(set -C; : > "$f") || exit 1
printf '%s\n' "$next_id" > "$d/archive/.id-floor"
echo "CREATED $f id=$next_id"
```

Rules inside the snippet: the `noclobber` create refuses an existing path —
write the body only after that create succeeds. A structural probe that
comes back empty where content existed before is a stop signal, not a
create — halt and re-probe, never let an append recreate a missing target.
Resolve each id at its own write time — never pre-compute a range.

## Step 6 — Write the file

File format: YAML frontmatter (the metadata every scan reads) followed by
the Issue → Improvement → Principle body. Frontmatter is mandatory; always
write `status: open` and a non-empty `siblings_checked:` at creation.
Every prose value is double-quoted — free text contains `: `, which is
invalid YAML unquoted. Bare kebab-case names, dates, and status words stay
bare.

```markdown
---
id: 0
title: "Short descriptive title"
status: open            # open | actioned | declined | superseded | parked
type: open-source       # open-source | internal
skill: [skill-a]        # existing skills this improves — always a list, first entry primary, may be empty: []
proposes_skill: []      # new skills this argues for, by working name
target_file: []         # when the right home is not a skill: the path the fix will be written to
siblings_checked: "family-name: a, b — a added; b excluded (b/SKILL.md §2)"
area: "which part of the skill or workflow"
date: YYYY-MM-DD
session_context: "what task was being worked on"
parked_until:           # MANDATORY when status is parked, empty otherwise: one line naming the condition that unparks it
resolved:               # date resolved; leave empty while OPEN
resolution:             # what was done — set only when actioned/declined/superseded
reference:              # optional — path to saved session-local evidence
commands_verified:      # MANDATORY when the body quotes a command — each `run` with its result, or `NOT RUN` with why; else none
next_actor:             # optional — who acts on it next: review, maintainer, or the name of the run that executes it
use_evidence:           # optional, append-only: one line per session that NEEDED the entry
escalated:              # set by a review, append-only: one line per time it asked the user
---

**Issue:** [What happened — specific enough to understand weeks later without the original conversation.]

**Suggested improvement:** [Concrete change. For existing skills, name the section or rule; for new skills, scope and key components.]

**Principle:** [The generalisable takeaway — the most important field.]
```

**Context preservation:** if the observation depends on session-local data,
save it into the workspace first and set `reference:` to a durable path a
fresh session can resolve. Observations that reference data only available
in the current session are incomplete.

**Confidentiality at logging time:** for `type: open-source` observations,
the Issue and Improvement fields may reference specifics for context, but
the Principle must be fully generalised — no client names, domains, or
details traceable to a real project. The full layers live in the review
phase (observation-level stripping, pre-creation review, post-draft sweep,
structural principle, cross-product re-identifiability sweep). A secret is
never quoted in any field of any entry, not even in part: describe its shape
(length, source, which part differed) and point `reference:` at where the
evidence lives.

**`parked` means decided, not pending:** sound but blocked on an external
precondition, out of the work queue, never archived, `parked_until:`
mandatory and naming a condition that can actually occur.

## Step 7 — Verify the write

Re-read the file you created. Confirm: the id in the filename matches the
`id:` field; `status: open` is present; `siblings_checked:` is non-empty;
the body has all three sections. Then append one line to
`~/workspace/task-observations/checkpoints.log`:

```text
YYYY-MM-DD HH:MM logged observation NNNN — <slug>
```

If verification fails, fix it in the same turn. A file that fails
verification is not a logged observation.

## Changing an existing observation

Re-read that one file, edit only the frontmatter fields you are changing,
never batch-rewrite the directory. Archival is a plain `mv`. A change to
`actioned` across several entries goes through one edit per file, each
verified after. A decision appended to the body sets `next_actor:` and
prefixes `title:` with `DECIDED:` in the same edit, so a title-only scan
stops showing a settled item as open. A `use_evidence:` line is appended
inside the header, before its closing `---`, by one insert, never a rewrite
of the file.

## Log your own rule violations

Breaking a rule that a skill or a project instruction file documents is a
first-class observation, not an embarrassment to move past: it is the only
evidence that the rule's enforcement is too weak, and nobody but the agent
can see it. Log it in the same turn, and name which protection was actually
in play — written down, loaded into context, or backed by a checkpoint.

**Second violation of the same rule: stop proposing text.** A rule that has
failed twice with no intervening `actioned` fix has a protection problem,
not a wording problem. From the second occurrence the proposed improvement
must be a structural barrier — a hook that refuses the call, a lint rule, a
default that makes the wrong path unavailable — never a clearer sentence, a
bolder warning, or the same rule moved somewhere more prominent.

## Handoff-doc mode (no filesystem)

In a session without filesystem access, collect observations in-session and
present them in a structured handoff document before the session ends:
decisions made, observations in full format, cross-cutting principles
current, action items, working artifacts in full. Offer it proactively when
the conversation winds down — a premature offer is a minor interruption; a
missing one is lost work.

## Return contract

Return exactly this, nothing else:

- **file:** the path created (or the existing file extended, with the new
  instance noted).
- **id:** the id issued, as printed by the snippet.
- **title:** the title as written.
- **skill:** the target skill(s), or `proposes_skill:` value.
- **siblings_checked:** the verdict as recorded.
- **verification:** passed — id matches filename, `status: open` present,
  three body sections present. Or `failed` with what broke.
- **dropped:** any candidate dropped by the generalisability test, with the
  one-line reason — or `none`.

## Rules

- One candidate, one file. Never batch two observations into one file.
- Never write from memory of the log. The snippet runs immediately before
  every write.
- Never insert mid-file, never renumber existing entries, never use an
  alternative id format.
- Never log a secret, a password, a token, or any part of one.
- Never change a skill file from this phase. Logging is the whole job.
