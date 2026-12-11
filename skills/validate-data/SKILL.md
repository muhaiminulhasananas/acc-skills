---
name: validate-data
description: "Use when an analysis, report, or set of numbers must be QA-checked before it is shared — a QA spot-check of calculations, methodology, accuracy, and bias before a stakeholder presentation or submission, including ShopExample figures, SME grant financials, HSC study numbers, or any analysis headed for a stakeholder, investor, or lender. Delivers a PASS/FAIL verdict per check with evidence, and blocks sharing on any FAIL until it is fixed or explicitly disclosed. Do NOT use for spreadsheet cell validation (that is document-formats), for a full multi-source investigation (use deep-research), or for checking one live price or availability fact (check the live source directly)."
---

# Validate Data (Muse)

QA-check an analysis before sharing it — methodology, accuracy, and bias — and return a verdict that either clears it or blocks it. The original (Anthropic `validate-data`, `anthropics/knowledge-work-plugins`, `data/skills/validate-data/SKILL.md`, read in full 2026-11-16) is a single flat checklist with a soft 3-level confidence rating and no enforcement: a bad analysis can still be shared with a shrug. This version replaces the shrug with a deterministic gate: five fixed checks, a PASS/FAIL verdict per check with evidence, and a hard rule — any FAIL blocks sharing until the number is fixed or the failure is disclosed as a caveat the user explicitly approves.

## When to use

- An analysis, report, deck, or set of numbers is about to be shared with a stakeholder, investor, lender, teacher, or the public.
- ShopExample numbers are headed anywhere outside the working notes: SME grant form figures, investor updates, launch-sequence or unit-economics claims (for example Tk 49 contribution per order on Tk 71 income).
- A calculation, SQL result, spreadsheet, or chart needs spot-checking before it is quoted.
- A conclusion looks too clean, a metric jumped sharply, or two sources disagree.

## When NOT to use

- Spreadsheet cell validation (allowed values, formats, dropdowns) — that is `document-formats`, a different job.
- A full multi-source investigation into a new question — use `deep-research`.
- One live fact (a price, a rate, a schedule) — check the live source directly.
- Writing the analysis itself — validate after it exists, never while it is still a draft the author is shaping.

## The five fixed checks

Every run executes all five checks, in this order. No check is skipped, merged, or reworded. Each check returns PASS or FAIL plus the evidence that decided it.

| # | Check | What it proves |
|---|---|---|
| 1 | Source check | Every key number traces to a named source the run actually read — file, sheet, doc, or page — with an as-of date. A number with no traceable source FAILS. |
| 2 | Arithmetic re-check | Every headline number is recomputed independently (Python via `muse.exec`, never mental arithmetic) from the raw inputs. Subtotals sum to totals, percentages sum to 100% where they must, rates use the stated denominator. Any mismatch FAILS. |
| 3 | Methodology check | The question, population, metric definitions, time periods, and comparisons are stated and consistent. Definitions do not shift between periods; partial periods are not compared to full ones; joins do not inflate counts. A gap FAILS. |
| 4 | Bias check | The analysis is tested against the pitfall catalog (below): survivorship, selection, cherry-picked ranges, average of averages, Simpson's paradox, correlation presented as causation, small samples, outliers driving an average, look-ahead bias. A pitfall found in play FAILS. |
| 5 | Staleness check | Every source is current enough for the decision it supports. A figure built on a superseded plan, an old rollout sequence, or expired data FAILS. |

## Effort tiers — scale to the stakes

| Tier | When | What changes |
|---|---|---|
| quick | One or two numbers, low stakes, user wants a fast answer | Intake + verify only; challenge runs the pitfall catalog from the numbers alone; report is labelled a quick check, not a full validation |
| standard | The default: a report, a deck, SME grant figures, anything shared outside the working notes | All four phases, all five checks |
| deep | High stakes: SME grant submission, investor-facing ShopExample numbers, any figure a decision or a loan depends on | Standard, plus verify recomputes from the raw source (not from the analysis's own intermediate numbers), and challenge runs a second adversarial pass on the verdict draft |

Never run a deep tier on a quick question. Never present a quick tier as a full validation.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | Collect the analysis, extract every checkable number and claim, list the sources it cites, pick the tier |
| 2. Verify | `skills/verify/SKILL.md` | Source check + arithmetic re-check: trace each number to its source, recompute it in Python |
| 3. Challenge | `skills/challenge/SKILL.md` | Methodology check + bias check + staleness check: pitfall catalog, definition drift, superseded data |
| 4. Verdict | `skills/verdict/SKILL.md` | Aggregate the five PASS/FAIL verdicts, apply the blocking rule, write the validation report |

## The blocking rule

- **All five checks PASS** → **Ready to share.** Minor suggestions may ride along; nothing blocks.
- **One or more checks FAIL, and every FAIL is fixed** → re-run the failed check only, then **Ready to share**.
- **One or more checks FAIL, and a FAIL is not fixed** → the analysis is **Blocked — do not share** unless the user explicitly approves sharing with that exact failure disclosed as a written caveat. The caveat names the check, the number, and the impact. "Share it anyway" without naming the failure is not approval — ask again, with the failure spelled out.
- A FAIL is never downgraded to a suggestion. A suggestion is never upgraded to a FAIL to look thorough.

## Pitfall catalog (challenge phase)

- **Join explosion:** a many-to-many join multiplies rows and inflates counts and sums. Detect by comparing row counts before and after the join; count entities with `COUNT(DISTINCT id)`.
- **Survivorship bias:** only entities that still exist are analysed; churned, failed, or deleted ones are missing. Ask "who is NOT in this dataset?"
- **Incomplete period comparison:** a partial period is compared to a full one (January to date vs full December; Wednesday's week vs a full prior week). Compare complete periods or same-days-elapsed only.
- **Denominator shifting:** the denominator changes between periods, so rates are incomparable. Freeze definitions across compared periods; note any definition change.
- **Average of averages:** averaging pre-computed averages when group sizes differ. Aggregate from raw data; weight by group size.
- **Timezone mismatch:** sources use different timezones or cutoffs. Standardise to one timezone (Asia/Dhaka for ShopExample and Bangladesh figures, UTC otherwise) and record it.
- **Selection bias in segmentation:** segments are defined by the outcome being measured. Define segments on pre-treatment characteristics only.
- **Simpson's paradox:** a trend reverses when data is aggregated vs segmented. Check both levels before concluding.
- **Correlation as causation:** a correlation is stated as a cause with no supporting evidence. Flag it; demand the causal evidence or reword the claim.
- **Small samples, outliers, cherry-picking, look-ahead bias:** n too small to support the claim; one outlier driving an average (check the median); a time range picked because it favours the narrative; future information used to explain the past.

## Worked example — ShopExample unit economics

User: "Check the ShopExample numbers before I send them to an investor: Tk 71 income per order, Tk 49 contribution per order."

- **Intake** extracts two headline numbers (Tk 71, Tk 49), the implied cost (Tk 22), and the claim that the model is profitable per order. Tier: deep — investor-facing.
- **Verify** traces Tk 71 and Tk 49 to the Claude-imported model in the dated log, recomputes Tk 71 − Tk 49 = Tk 22 cost and the 69% contribution margin in Python, and checks the margin against the plan's own §12 figures.
- **Challenge** finds a staleness FAIL: §12 was built on the old rollout sequence (Gulshan–Banani–Baridhara first, example-region month 11, example-port-city month 19) while the form now says example-city first, example-port-city month 11, Gazipur month 20, example-region dropped. The per-order numbers may still hold, but the totals built on the old sequence do not.
- **Verdict: Blocked — do not share.** The per-order arithmetic passes; the staleness check fails. Sharing is blocked until §12 is recalculated for example-port-city month 11 / Gazipur month 20, or the investor note discloses that the totals still use the superseded sequence.

## Worked example — quick tier

User: "Quick check: my HSC Chemistry mock average is 87% across 4 mocks — 82, 88, 91, 87."

- **Intake** extracts the four scores and the claimed average. Tier: quick.
- **Verify** recomputes in Python: (82 + 88 + 91 + 87) / 4 = 87.0. Source check: the scores come from the user's own message, so the source is the user, recorded as such.
- **Challenge** runs the catalog from the numbers alone: no pitfall in play; notes the small sample (n = 4) as a suggestion, not a FAIL.
- **Verdict: Ready to share.** Report states it was a quick check, not a full validation.

## Return contract — the validation report

Every run returns this report, in the user's language (Bengali for study and exam work, Bengali or English for ShopExample as the user asks). Evidence lives on disk at `~/workspace/validation/<slug>/` — the intake inventory, the recompute script and its output, the per-check verdicts — never in chat alone.

```markdown
## Validation Report — [analysis title]

### Verdict: [Ready to share | Blocked — do not share | Share with disclosed caveats]
### Tier: [quick | standard | deep] — checked [date, Asia/Dhaka]

### Per-check verdicts
| Check | Verdict | Evidence |
|---|---|---|
| 1. Source | PASS/FAIL | [source read, as-of date, or "no source found"] |
| 2. Arithmetic | PASS/FAIL | [recomputed value vs claimed value] |
| 3. Methodology | PASS/FAIL | [definition/period finding] |
| 4. Bias | PASS/FAIL | [pitfall found or "none in play"] |
| 5. Staleness | PASS/FAIL | [newest source date vs decision date] |

### Issues found
1. [Severity: High/Medium/Low] [Check #] [Issue, the number it affects, and its impact]

### Required fixes (in priority order)
1. [Fix, and which check it clears]

### Required caveats (only if sharing with disclosed caveats)
- [Check, number, and impact — the exact wording to include when sharing]

### Suggested improvements
1. [Improvement and why it matters]

### What was not checked
- [Anything out of scope: a source that could not be read, a number with no raw inputs]
```

## Rules that never bend

- Never claim a number was verified unless the source was actually read and the recompute actually ran. A check with no evidence is recorded as FAIL ("not checked"), never as PASS.
- Never present a price, rate, schedule, or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis. A rounded figure is not an exact figure — say which it is.
- If two sources conflict, report both with evidence and say which is more credible and why. Never paper over a conflict with confident prose.
- A failed step never discards the run: record the check as FAIL with the reason, and continue the remaining checks.
- Approval before any outward action. Validation never sends, emails, posts, or shares the analysis itself — it returns the report to the user, and the user decides.
- No passwords or tokens in chat or in skill files, ever. No apps connected, no GitHub writes.
- Token discipline: a re-run re-checks only the failed checks, never the whole analysis from scratch, unless the analysis itself changed.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; brief = the sub-skill file path + full task context.
- `muse.read` — read the analysis, its sources, spreadsheets, and docs from the workspace or Google Drive/Docs/Sheets connectors.
- `muse.exec` — recompute every headline number in Python; never trust mental arithmetic. Save the script and its output under `~/workspace/validation/<slug>/`.
- `browser.search` / `browser.open` — verify a cited public source (rate, market figure, competitor claim) against the live page; copy URLs verbatim from tool results.
- `muse.memory_search` — check what is already known about the figures from the user's own records before trusting a new number; the user's own records outrank a web guess when they conflict, and the conflict itself is reported.
- `muse.skill_search` — hand off to `deep-research` when validation uncovers a question that needs new investigation, and to `document-formats` when the problem is spreadsheet cell validation rather than analysis QA.
