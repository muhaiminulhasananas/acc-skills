---
name: memory-audit-report
description: Phase 4 of memory-audit — render the health report with a 0–10 health score, coverage, ranked findings and top actions, and write the audit log so the next run sees the trend.
---

# Report (Memory Audit, Phase 4)

The audit is only useful if the user can read it in one minute and act on it in five. Ranked findings first, everything else collapsed.

## Inputs

- Scan's inventory, claims and conflicts; verify's verdicts; correct's safe/needs-approval lists and applied results.

## Steps

1. **Compute the health score (0–10).** Start at 10. Subtract: 2 per CONTRADICTED claim, 1 per STALE claim, 1 per open conflict, 0.5 per UNVERIFIABLE or NO SOURCE claim (round down, floor 0). A score of 10 means nothing failed; a score below 7 means the next audit should come sooner than the monthly cadence. State the score with its arithmetic, not just the number.
2. **Write the coverage block first.** Inventory by file (lines audited), claims by type, files NOT AUDITED with reasons, checks NOT RUN with reasons. A run with gaps says so up front — a gap is never hidden behind a good score.
3. **Rank the findings.** CONTRADICTED first, then STALE, then open conflicts, then UNVERIFIABLE, then WEAK/NO SOURCE, then MISSING COVERAGE, then BLOAT. Maximum 5 findings per chunk, with an explicit "show next" hand-off. Confirmed claims collapse to a count. Every finding is readable as a single line before its detail: `id — verdict — file:line — one-line evidence — proposed fix`.
4. **Top actions.** The 3–5 corrections that matter most, in apply order (contradictions before staleness, safety-load-bearing last). Each names the file and the exact change; nothing here is new — it points back at the correct phase's proposals.
5. **Write the audit log** to `~/memory/audit-<YYYY-MM-DD>.md`: health score with arithmetic, coverage, all findings with verdicts and evidence, corrections applied vs waiting, and open proposals. The log is the trend: the next run reads the previous log first and reports whether the score moved.
6. **Present to the user.** Headline verdict first (score + how many contradicted/stale), then top actions as a short list. If the audit is INCOMPLETE (coverage gaps), say so first and name what was not audited. If nothing failed, say so in one line — a clean audit is a result, not an empty one.

## Return contract

Return to the coordinator:

- `score:` health score 0–10 with the arithmetic.
- `coverage:` files audited, claims by type, NOT AUDITED and NOT RUN items with reasons.
- `findings:` ranked, chunked (max 5 per chunk), each one line + detail.
- `top_actions:` 3–5 corrections in apply order.
- `log:` path of the audit log written (`~/memory/audit-<YYYY-MM-DD>.md`).
- `trend:` score vs the previous audit log, if one exists ("8 → 9", "first audit", "no prior log").

## Rules

- Headline verdict first. CONTRADICTED before everything else.
- Never present a finding without its file:line and its evidence.
- Never call an audit clean when coverage has gaps. Say what was not audited.
- A clean audit is reported in one line. Do not pad a clean result with filler findings.
- The report stays with the user. Never put private memory details into a search query, a file outside the memory system, or a message to anyone else.
