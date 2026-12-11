---
name: review-claudemd
description: "Use when reviewing a CLAUDE.md, AGENTS.md, SOUL.md, MEMORY.md, IDENTITY.md, USER.md or any agent instruction file for clarity, contradictions, staleness and missing rules — or when the user asks whether their instructions still match reality, their tools, or their skill library."
---

# Review CLAUDE.md (Muse)

Review an agent instruction file the way a code reviewer reviews code: read
every line, check every claim against reality, and propose fixes — never
rewrite the file yourself without the user's go-ahead.

## What this skill is

The target is any file that tells an agent how to behave: `CLAUDE.md`,
`AGENTS.md`, `SOUL.md`, `MEMORY.md`, `IDENTITY.md`, `USER.md`, a project's
instruction file, or a skill's `SKILL.md`. The review answers four questions,
in this order:

1. **Is it clear?** Can a fresh agent follow each rule without guessing?
2. **Is it consistent?** Does any rule contradict another rule, in the same
   file or across files?
3. **Is it still true?** Does every factual claim still match reality —
   the live skill library, the connected tools, the user's own records?
4. **Is anything missing?** Is there a repeated correction, a real risk, or
   a decision with no rule covering it?

## What this skill is NOT

- It is **not** a rewrite. The default output is a review report with
  proposed edits. The target file is changed only after the user approves
  the exact edits — and `MEMORY.md` and `SOUL.md` are never rewritten by
  this skill at all without the user's explicit go-ahead, even after
  approval of other files.
- It is **not** a diagnosis of the agent. Findings are about the file, with
  evidence. If the file is fine and the behaviour was the problem, say so.
- It is **not** a licence to invent. A claim the review could not check is
  reported as unchecked, never as true or false.

## When to use something else instead

- **memory-audit** — when the question is whether the memory system
  itself is well organised, deduplicated, and current, not whether one
  instruction file's claims are true. This skill may *cite* memory as
  ground truth; it does not curate memory.
- **skill-improver** — when a skill undertriggers, feels vague, or
  duplicates another skill and the goal is to make that skill better.
  This skill reviews an instruction file's *claims against reality*;
  skill-improver improves a skill's *own quality*. If a review finds a
  skill's description is stale, the fix belongs to skill-improver — this
  skill reports it and stops.
- **skill-creator** — when the review concludes a whole new skill is
  needed. Report the gap; do not build the skill inside a review.

## Core principle

**Every finding cites `file:line`. No citation, no finding.** Borrowed from
obra/superpowers' diagnosing-superpowers: a finding without a quoted line
is a guess, not a diagnosis. Every number in the report comes from a file
actually read or a command actually run — never from memory.

## Phases — one subagent per phase

Dispatch each phase with `subagent.spawn`, brief = the sub-skill file path +
the full task context (target file path, scope, today's date). Subagents do
not inherit context, so the brief must carry everything. Phases run in
order; a phase's "success" report is never evidence on its own — verify the
returned findings against the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inventory | `skills/inventory/SKILL.md` | Read the target file(s) in full; map every rule and claim; collect the ground truth (live skill list, connectors, memory) |
| 2. Staleness | `skills/staleness/SKILL.md` | Check every factual claim against ground truth; flag stale counts, dead tools, passed dates, renamed skills |
| 3. Contradictions | `skills/contradictions/SKILL.md` | Find rule-vs-rule, file-vs-file, and rule-vs-tool conflicts; test clarity of every rule |
| 4. Proposals | `skills/proposals/SKILL.md` | Rank findings P0/P1/P2, draft exact proposed edits, assemble the report, stop at the approval gate |

A small file (under ~100 lines, single file, no cross-file scope) may run
phases 1–3 inline in one pass instead of dispatching — but phase 4's
approval gate and the `file:line` evidence rule still apply, and the report
format is unchanged.

## Ground truth — what "reality" means here

The review checks claims against sources the agent can actually verify:

- **Live skill library:** `ls ~/.claude/skills/` and
  `muse.skill_search` — the true list of what exists. A file that says a
  skill is "not yet built" when it now exists is stale. A file that quotes
  a skill count ("52 skills") is checked against the live count.
- **Connectors and tools:** the connector docs under
  `/opt/hatch/connectors/` and `~/workspace/custom-connectors/`, plus the
  tools actually available in this runtime. A rule that names a tool Muse
  does not have (`claude -p`, lifecycle hooks, slash commands) is a
  contradiction with reality, not a style choice.
- **The user's own records:** `~/MEMORY.md`, `~/memory/*.md`,
  `~/memory/people/`, `~/memory/groups/` via `muse.memory_search` — the
  consolidated record of decisions, preferences and facts. A claim that
  disagrees with memory is flagged, and the memory entry is quoted.
- **Sibling instruction files:** `~/SOUL.md`, `~/AGENTS.md`,
  `~/IDENTITY.md`, `~/USER.md` — the files most likely to contradict the
  target, because they are edited at different times for different reasons.
- **Dates:** today's date, deadlines named in the file, and dated logs.
  A deadline that has passed, or a "current" state dated months ago, is
  stale until confirmed.

## Hard rules

- **Read-only until approval.** Never edit, move, or delete the target
  file — or any file — during the review. Proposals are text in the
  report. Edits happen only after the user approves the exact edits.
- **`MEMORY.md` and `SOUL.md` are special.** This skill proposes edits to
  them like any other file, but it never applies an edit to either one
  itself: those files are the user's curated record and persona, and any
  change needs the user's explicit go-ahead on the exact wording.
- **No outward action.** No emails, messages, posts, or sends. The report
  goes to the user (or the parent agent) and stops there.
- **No secrets.** Never quote, paste, or repeat a password, token, or
  credential found in any file. If a secret is sitting in an instruction
  file, the finding says only "a credential is present at `file:line` —
  remove it" and nothing more.
- **Never claim what wasn't run or seen.** A check that could not be run
  (file unreadable, connector uncheckable) is listed as unchecked with
  the reason, not silently passed.
- **Budget:** max 6 files in scope per review (target + up to 5 siblings
  or ground-truth sources) unless the user asks for more; max 2
  verification passes over the same claim, then it is reported as
  unverified. A thin report with honest gaps beats a padded one.

## Return contract — the review report

The final report has exactly these sections, in this order:

1. **Verdict** — one line: PASS (no P0/P1), NEEDS FIXES (P0/P1 found), or
   UNVERIFIED (a check could not run).
2. **Scope** — target file(s), date of review, ground-truth sources used.
3. **Findings** — one entry per finding, each with: severity (P0/P1/P2),
   category (Clarity / Contradiction / Staleness / Missing), the quoted
   line with `file:line`, what reality says (with its own citation), and
   the proposed fix. P0 first.
4. **Proposed edits** — exact old-text → new-text pairs, one per finding
   that has a fix. No edit is applied by the report itself.
5. **Unchecked** — every claim that could not be verified, and why.
6. **What is fine** — the strongest rules in the file, in one short list,
   so a good file gets credit and a future review knows what not to touch.

Severity: **P0** — following the rule as written causes a wrong action
(wrong tool, wrong person, leaked secret, broken workflow). **P1** — the
rule misleads or contradicts another rule, but a careful agent can still
work around it. **P2** — clarity, wording, or a missing rule that would
help but whose absence has not yet caused a mistake.

## Language

Deliver the report in the user's language. Quote file lines verbatim in
their original language — never translate a quote. For the user: chat in
Bengali script; exam and study material in Bengali.

## Worked example — one finding, end to end

Target line (from a real-style instruction file):

> `MEMORY.md:65` — "52 custom skills as of ~00:45"

Phase 2 checks the live library (`ls ~/.claude/skills/` → 119
directories, counted 2026-11-16) and `muse.skill_search`, and finds the
count is stale. Phase 3 finds no contradiction — the line is a claim, not
a rule. Phase 4 writes the finding:

- **Severity:** P1 — Staleness. A careful agent can recount, but any
  agent that trusts the number plans against the wrong library size.
- **Reality:** live count is 119 skills (counted 2026-11-16); the file's
  count dates from ~00:45 the same day, before the 123-skill build run.
- **Proposed edit:** old — "52 custom skills as of ~00:45"; new —
  "119 custom skills as of 2026-11-16 (123-skill build in progress)".
  Minimal, dated, recountable.

## Quick reference — the checks that catch the most

| Symptom in the file | Likely finding |
|---|---|
| A skill named as "not yet built" / "missing" | Staleness — check the live skill list |
| A number: skill count, token budget, deadline | Staleness — recount / re-date it |
| A tool or command name | Rule-vs-tool — does Muse actually have it? |
| "Prefer…", "consider…", "usually…" | Clarity — soft guidance a pressured agent negotiates away |
| "Don't X unless it matters" | Clarity — nuance clause reopens the negotiation; express the exception as its own conditional |
| Two rules about the same thing | Contradiction — quote both lines |
| A correction the user has made twice | Missing — the rule that should exist, doesn't |
| A credential, token, or password in the file | P0 — remove it; report the line only, never the value |

## Red flags — thoughts that mean stop and re-check

| Thought | Reality |
|---|---|
| "The file is obviously fine, skim it" | A skimmed file produces vague findings. Read it in full. |
| "I remember this skill exists" | Memory is not evidence. Run `muse.skill_search` or `ls` and cite the result. |
| "This rule is stale, I'll just fix it" | Propose, don't apply. The approval gate is the point. |
| "MEMORY.md says it, so it must be true" | Memory can be stale too — check the dated log it rests on. |
| "No contradiction found" after one pass | Contradictions hide across files. Phase 3 exists because one pass misses them. |
| "I'll rewrite the whole section" | Minimal edits. One finding, one exact old → new pair. |
