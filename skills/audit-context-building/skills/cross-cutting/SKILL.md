---
name: audit-context-building-cross-cutting
description: "Use in phase 3 of an audit-context-building run: read all item records together and find what no single record can state — conflicts between items, redundancy and single-home violations, staleness of the map against the territory, and gaps found by a knowledge quiz — then write the dossier of cross-item rules."
---

# Cross-Cutting (Audit Context Building, Phase 3)

Your job: read the item records together and find what no single record can
state. You analyse no new item from scratch; you work from the records in
`~/workspace/context-audits/<slug>/items/` and the inventory. You write the
dossier to `~/workspace/context-audits/<slug>/DOSSIER.md`.

## What you receive

The inventory, the compact records from phase 2, and the paths of the full
records on disk. Read a full record when you need its detail; work from the
compact records otherwise.

## Steps

### 1. Hunt conflicts

Compare every pair of records that speak about the same fact, constraint, or
decision. A conflict is two items that cannot both be true (different rollout
sequences, different applicant names, "document thoroughly" in one file and "do
not add comments" in another). For each conflict record: both locations, both
quotes, and which source is primary (the file on disk, the user's own words,
the most recent dated record). Where two records disagree, quote both rather
than reconciling them silently — a disagreement is a fact about the context.
Conflicts are the highest-value findings; a conflict forces the agent to
deliberate or guess on every task it touches.

### 2. Hunt redundancy and single-home violations

Find the same instruction, fact, or rule stated in two or more homes (a skill
description and a memory line and a tool description, for example). Copies drift
and eventually conflict. For each case record: every location, the quotes, and
the single home the content belongs in (tool-usage guidance lives in the tool
description, repo gotchas in the repo's instruction file, team opinions in
skills, user facts in memory). A rule that appears once is not redundancy.

### 3. Check staleness — map against territory

For every item record that cites a file, command, flag, service, date, or
decision, verify the citation against the actual territory: does that file
exist, does that command run, does that service still exist, does that decision
still stand? Use `muse.read` and `muse.exec` (`ls`, `grep`) to check. A claim
of staleness must cite the check and its result. Also run a recency check where
a version history exists (`git log --oneline -20 -- <doc>`): a doc untouched for
months in an active repo is presumptively stale; a churny area of the codebase
with no doc coverage is a presumptive gap.

### 4. Probe for gaps — the knowledge quiz

Auditing text only finds what is written. Find what is missing:

- **Blind-spot pass:** skim the actual territory — build config, scripts, the
  strangest-looking directories — and list load-bearing facts that appear in no
  record. Each is a candidate unknown-known to add.
- **Knowledge quiz:** write 5 questions for a standard tier (10 for deep tier)
  a fresh agent must answer to work here safely ("how do I run one test?",
  "what must never be committed?", "which service is the source of truth for
  X?"). Answer each using only the audited context. Unanswerable questions are
  gaps; wrong answers are stale records. Record the question, the answer the
  context gives, and the verdict (answerable / gap / wrong).
- **Coverage record:** list which items were analysed and which were not.
  Without it there is no way to tell a clean subsystem from an unread one.

### 5. Write the dossier

Write `~/workspace/context-audits/<slug>/DOSSIER.md`:

- **Cross-item rules:** rules that span several items, which no single record
  could state (who can reach what, where the complicated parts cluster, which
  constraint governs when two rules collide).
- **Conflicts:** the list from step 1, both sides quoted.
- **`nothing found` index:** every assumption marked `nothing found` across all
  records, with its item and location — searchable in one place.
- **Open questions:** carried forward from every record, deduplicated, each
  naming what would settle it.
- **Coverage:** what was audited, what was not, and why.

## Return contract

Return exactly this, nothing else:

- **dossier_path:** the file you wrote.
- **conflicts:** count, each with the two locations and the primary source.
- **redundancy:** count, each with every location and the proposed single home.
- **stale:** count, each with the check run and its result.
- **gaps:** count from the quiz and blind-spot pass, each with the proposed
  text and the home it belongs in.
- **nothing_found_total:** the count across all records.
- **open_questions:** the deduplicated list.
- **coverage:** audited items vs unaudited items.

## Rules

- Work from the records, not from memory of the task. A cross-cutting claim
  with no record behind it is a guess.
- A conflict is never resolved by picking a side silently. Quote both sides,
  name the primary source, and let the report phase propose the fix.
- Never propose a fix in this phase that deletes a hard rule guarding something
  genuinely irreversible (security, production data, an irreversible action).
  Flag the rule as a candidate and let the fix phase decide with approval.
- Never write a secret, token, or password into the dossier. Redact it and
  record only that a credential exists and where it is stored.
