---
name: staleness
description: "Use in a review-claudemd review after inventory, before contradictions: check every factual claim in the inventory against live ground truth and flag stale counts, dead tools, passed dates, renamed skills, and claims memory no longer supports."
---

# Staleness (Review CLAUDE.md, Phase 2)

Your job: take the inventory's claims and test each one against reality.
You judge nothing about clarity or contradictions — that is phase 3. You
answer one question per claim: is it still true?

## What you receive

The phase-1 inventory (files read, inventory table, ground truth) plus
today's date. Do not start until the inventory has returned — a claim you
invent yourself is not a finding.

## Steps

### 1. Check every `claim` against the ground truth collected in phase 1

Work through the inventory table in order. For each claim, write: the
quoted line with `file:line`, the ground-truth evidence (quoted, with its
own source), and a verdict — TRUE, STALE, or UNVERIFIED.

### 2. Run the stale-claim patterns

These patterns catch the most staleness. Test each claim against every
pattern that fits:

| Pattern | How to check | Stale when |
|---|---|---|
| Skill named "not yet built" / "missing" / "don't have" | `ls ~/.claude/skills/` + `muse.skill_search` for that name | The skill now exists |
| A skill count ("52 skills", "123 missing") | Count the live directories; compare with the file's number and date | The count differs and the file gives no date for its count |
| A tool or command name | Connector doc or tool list for this runtime | Muse does not have that tool (e.g. `claude -p`, lifecycle hooks, slash commands) |
| A connection claim ("X is connected") | The connector doc's status section | The doc says otherwise, or no connector exists |
| A deadline or dated state | Today's date vs the date in the file | The date has passed and the file still states it as current/future |
| A "current" project state ("project finished", "v1.3.8") | Dated logs in `~/memory/` and the file's own date | A later dated log says otherwise |
| A person's role, name, or address | `muse.memory_search` + `~/memory/people/` | Memory records a different role, name, or address |
| A file path or link | `muse.read` / `ls` on that path | The path does not exist or points somewhere else |

### 3. Verify, don't remember

- **Never verify from memory.** If phase 1 did not collect the ground
  truth for a claim, run the check now (`ls`, `muse.skill_search`,
  `muse.memory_search`, `muse.read`) and cite the result. If the check
  cannot be run, mark the claim UNVERIFIED with the reason — never mark
  it TRUE on a hunch.
- **Recount, don't trust.** A count in the file is checked by counting
  again, not by agreeing it sounds right.
- **Dates need both ends.** A deadline is stale only against today's
  date; record both dates in the finding so the reader can see the gap.

### 4. Severity — provisional, phase 4 finalises

Suggest a severity per STALE verdict, using the main skill's scale:

- **P0** — acting on the stale claim causes a wrong action (wrong tool,
  wrong person, wrong account, leaked secret).
- **P1** — the stale claim misleads, but a careful agent can work around
  it (wrong count, outdated project state).
- **P2** — a stale detail with no operational effect (an old date in a
  historical note that is clearly historical).

Phase 4 may re-rank; your job is to justify the suggestion with evidence,
not to defend it.

## Budget

- Max 2 verification passes over the same claim, then it is UNVERIFIED.
- Max 3 additional `muse.skill_search` / `muse.memory_search` calls
  beyond what phase 1 already ran. Then return what you have.

## Return contract

Return a structured staleness verdict:

1. **Verdicts table** — one row per claim: `#`, quoted line with
   `file:line`, ground-truth evidence (quoted, with source), verdict
   (TRUE / STALE / UNVERIFIED), suggested severity for STALE.
2. **Stale findings** — the STALE rows expanded: what reality says, and
   what the fix would look like in one sentence (exact wording is
   phase 4's job).
3. **Unverified** — every claim that could not be checked, and why.
4. **Counts** — claims checked / stale / true / unverified.

You do not touch clarity or contradictions, and you do not write the
final report. Phase 3 takes your STALE rows as input alongside the
inventory.
