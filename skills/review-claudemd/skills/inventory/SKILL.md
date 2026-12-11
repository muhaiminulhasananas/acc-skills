---
name: inventory
description: "Use when starting a review-claudemd review: read the target instruction file(s) in full, map every rule and factual claim, and collect the ground truth (live skill list, connectors, memory) the later phases check against."
---

# Inventory (Review CLAUDE.md, Phase 1)

Your job: read the target file(s) completely and build the map every later
phase works from. You check nothing yet and propose nothing — you collect.

## What you receive

The brief carries: the target file path(s) (absolute), the scope (single
file or target + siblings), today's date, and who the review is for. If any
of these is missing, say so in your return instead of guessing it.

## Steps

### 1. Read the target file(s) in full — don't skim

- Read each target file end to end with `muse.read`. A skimmed file
  produces vague findings later; a read file produces checkable ones.
- If a file is long, read it in pages (`offset`/`limit`) until you have
  seen every line. Record the total line count per file.
- If a file is unreadable (missing, permission denied), record that
  exactly and stop work on that file — do not report what you could not
  read.

### 2. Map every rule and every factual claim

Build a numbered inventory. For each item record: the quoted line (or
short passage), its `file:line`, and its kind:

| Kind | What it is | Example |
|---|---|---|
| `rule` | An instruction the agent must follow | "Never use the 👍 reaction" |
| `claim` | A statement of fact about the world | "52 custom skills", "Stripe is connected" |
| `reference` | A pointer to another file, skill, tool, or person | "`~/.claude/skills/x/SKILL.md`", an email address |
| `date` | A deadline, a "current" state, or a dated event | "exams on 30 November 2026" |
| `secret-risk` | A line that looks like a credential, token, or password | Any `*KEY*` / `*TOKEN*` / `*PASSWORD*` value |

- A line can carry more than one kind (a rule that names a tool is both
  `rule` and `reference`). List both kinds.
- Do not judge yet. A claim that looks wrong still goes in the inventory
  as a claim — staleness decides it in phase 2.

### 3. Collect the ground truth

These are the sources phases 2–3 check claims against. Collect them now,
once, so later phases cite the same evidence:

- **Live skill library:** run `ls ~/.claude/skills/` and count
  the directories. Run `muse.skill_search` for any skill the target file
  names. Record the live count and the exact names found.
- **Connectors and tools:** list the connector docs that the target file
  names (`/opt/hatch/connectors/<name>/CONNECTOR.md`,
  `~/workspace/custom-connectors/`). Note which ones the file claims are
  connected — do not run a live status check unless the brief asks for
  it; the claim itself is what phase 2 checks.
- **Sibling instruction files:** read `~/SOUL.md`, `~/AGENTS.md`,
  `~/IDENTITY.md`, `~/USER.md` when they are in scope (or when the
  target is one of them, read the other four). Record any line that
  touches the same topic as a target rule — phase 3 needs both sides.
- **Memory:** run `muse.memory_search` with 2–3 phrasings for each
  factual claim about the user (names, dates, decisions, preferences).
  Record the memory entry and its date, or "no memory entry found".

### 4. Secrets — handle with care

- If you see anything that looks like a credential, token, password, or
  private key in the target file, record ONLY `file:line` and the kind
  ("looks like a token"). Never copy the value into your return, a file,
  or any other place.
- This is a P0 finding waiting to happen — but flagging it is phase 4's
  job. Your return notes it as `secret-risk` and moves on.

## Budget

- Max 6 files in scope (target + up to 5 siblings or ground-truth
  sources) unless the brief says otherwise.
- Max 3 `muse.skill_search` calls and max 3 `muse.memory_search` calls.
  Then return what you have. A thin inventory with honest gaps beats a
  padded one.

## Return contract

Return a structured inventory:

1. **Files read** — path, line count, and "read in full" or the exact
   reason it could not be read.
2. **Inventory table** — one row per item: `#`, kind(s), quoted line,
   `file:line`.
3. **Ground truth** — live skill count + names checked; connector docs
   listed; sibling lines that touch target topics (quoted with
   `file:line`); memory entries found (quoted, with date) or "none".
4. **Gaps** — anything you could not read or check, and why.
5. **Secret-risk lines** — `file:line` and kind only. Never the value.

You make no verdicts. You check nothing against anything. The next phase
does that, from your inventory.
