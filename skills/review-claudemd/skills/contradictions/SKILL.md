---
name: contradictions
description: "Use in a review-claudemd review after staleness, before proposals: find rule-vs-rule, file-vs-file, and rule-vs-tool contradictions, and test every rule for clarity a fresh agent can follow without guessing."
---

# Contradictions (Review CLAUDE.md, Phase 3)

Your job: find where the file disagrees with itself, with its siblings,
with the tools, and where its wording leaves a fresh agent guessing. You
do not re-check staleness — phase 2 already did. You take its STALE rows
as given and look for conflicts and fog.

## What you receive

The phase-1 inventory, the phase-2 staleness verdicts, and the sibling
files read in phase 1. Do not start until both have returned.

## Steps

### 1. Rule vs rule — inside the target file

- Group the inventory's `rule` items by topic (reactions, tokens,
  connections, language, approvals, tools, schedules). Two rules about
  the same topic are a candidate pair.
- For each pair, ask: can an agent follow both at once? If following one
  means breaking the other, it is a contradiction — quote BOTH lines with
  `file:line` for each.
- Watch for the quiet kind: a general rule ("always ask before X") and a
  specific rule ("do X without asking") that overlap on one case. Quote
  both, and name the overlapping case.
- A rule that merely repeats another rule is not a contradiction — it is
  duplication. Note it as P2 clarity, not as a conflict.

### 2. File vs file — target against siblings

- For every target rule, check the sibling lines phase 1 collected on the
  same topic (`~/SOUL.md`, `~/AGENTS.md`, `~/IDENTITY.md`, `~/USER.md`,
  `~/MEMORY.md`).
- A sibling that says the opposite is a contradiction — quote both lines.
  A sibling that says the same thing in different words is agreement, not
  a finding.
- **Memory is evidence, not gospel.** If `MEMORY.md` disagrees with the
  target, check the dated log the memory entry rests on before calling
  it a contradiction — memory can be stale too. If the log supports
  memory, the target is wrong; if the log supports the target, memory is
  stale (flag it as a P1 staleness finding for phase 4, with the log
  cited).

### 3. Rule vs tool — the rule the runtime cannot honour

- For every `rule` that names a tool, command, or capability, check it
  against what Muse actually has: the connector docs and the tool list
  for this runtime.
- A rule that requires a tool Muse does not have (`claude -p`, lifecycle
  hooks, slash commands, a connector that was never installed) is a
  contradiction with reality — quote the rule and cite the tool list or
  connector doc that shows the gap.
- A rule that forbids something Muse cannot do anyway is harmless but
  dead weight — note it as P2, not P0.

### 4. Clarity — can a fresh agent follow this rule without guessing?

Test every `rule` against the clarity checks. A rule fails when any check
fails:

| Check | Fails when | Example of the failure |
|---|---|---|
| **Specific** | The rule names no observable action or object | "Be careful with skills" — careful how? |
| **Binding** | Soft guidance a pressured agent negotiates away | "Prefer…", "consider…", "usually…", "try to…" |
| **No nuance clause** | An exception is bolted on with "unless" / "except when it matters" | "Don't X unless it matters" reopens the negotiation — a real exception must be its own conditional on an observable predicate |
| **No exemption that doesn't scope** | "This limit doesn't apply to code blocks" — the exemption still suppresses code blocks; the rule must be restructured, not exempted | Any "doesn't apply to…" clause |
| **One meaning** | Two reasonable agents would read it differently | "Soon", "often", "a bit faster" with no number or date |
| **Actionable** | The rule states a goal but no step | "Keep skills healthy" — what, exactly, is done? |

Borrowed from obra/superpowers' writing-skills ("match the form to the
failure"): a prohibition fixes a discipline failure, but a shaping
problem needs a positive recipe — the output's parts, in order. When a
rule fails clarity, note which form would fix it (prohibition +
rationalisation table, or positive recipe), so phase 4 can draft it.

### 5. Missing rules — the gap the corrections point at

- Look at the file's own history in the dated logs: a correction the user
  has made twice (same instruction, two different dates) with no rule
  covering it is a MISSING rule — quote the correction from the log with
  its date.
- Look for decisions with no rule: an approval gate the file never states
  (outward sends, purchases, credential use), a stop condition the file
  never gives (retry limits, token budgets), a boundary the file never
  draws (what the agent must never do unasked).
- A missing rule is a finding only when there is evidence it is needed —
  a repeated correction, a real risk, or a decision the file already
  implies. Do not invent rules for hypothetical problems.

## Return contract

Return a structured contradictions verdict:

1. **Contradictions table** — one row per conflict: quoted line A with
   `file:line`, quoted line B with `file:line`, what breaks if both are
   followed, suggested severity (P0 if following one causes a wrong
   action, P1 otherwise).
2. **Clarity failures** — one row per failing rule: quoted line with
   `file:line`, which check failed, which form would fix it.
3. **Missing rules** — one row per gap: the evidence it is needed (quoted
   correction or risk, with date/source), and the rule in one sentence.
4. **Clean pairs** — rules checked against siblings and tools with no
   conflict found, counted, not listed one by one. ("Checked 14 rules
   against 4 siblings: 0 conflicts" is a result, not an omission.)

You do not write fixes and you do not write the final report. Phase 4
takes your tables and drafts the edits.
