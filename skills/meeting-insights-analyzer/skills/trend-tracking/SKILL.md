---
name: trend-tracking
description: "Phase 3 of meeting-insights-analyzer: compare the user's communication across two periods or folders — per-period metrics, deltas, and direction per pattern. Use only as a phase-3 agent for a meeting-insights analysis, and only when there are two or more meetings."
---

# Trend Tracking (meeting-insights-analyzer, Phase 3)

Your job is what actually moved. You receive the evidence base from phase 1 (dated meetings, statistics per meeting) and the patterns from phase 2 (each with frequency and quotes). You return per-period numbers and a direction per pattern. No recommendations, no report — that is phase 4.

## Inputs

- The periods to compare: named by the user ("Q1 vs Q2", "January vs February", folder A vs folder B) or, if the user named none, split the meetings by date into two halves (earlier vs later) and say you did that.
- The evidence base and the patterns. If there is only one meeting, or only one period, stop and say trends cannot be computed — do not invent a comparison.

## Steps

1. **Split into periods.** Group the meetings into the two (or more) periods. Record which meetings fall in each period, with dates. If a period has only one meeting, its numbers are that meeting's numbers — say so, and treat its trends as weak.
2. **Compute per-period metrics** from phase 1's statistics (never recompute from raw text unless phase 1 marked something "not computable" — then it stays not computable):
   - Speaking ratio: user's words as a share of all words, per period.
   - Questions per meeting, filler words per minute (where timestamps exist), interruptions given and received per meeting.
   - For each pattern from phase 2: instances per meeting in each period.
3. **Compute the deltas.** For each metric and each pattern: period 2 minus period 1, as a number and as a percentage. A change under ~10% is noise — call it stable, not a trend.
4. **Classify the direction per pattern**: improving, stable, worsening — from the user's point of view (fewer interruptions given is improving; more clarifying questions is improving). Say which direction is "improving" for each pattern; do not assume.
5. **Note what appeared or disappeared.** A pattern present in one period and absent in the other is reported as "appeared" or "disappeared" with its counts — not as a percentage change.
6. **Check comparability.** If the periods contain different meeting types (1:1s vs team meetings), say so plainly — the comparison is weaker, and a shift may come from the meeting mix, not the user.

## Rules

- **Never claim a trend from one meeting.** One meeting is a state, not a trend.
- **Deltas are numbers.** "Interruptions given fell from 8 to 3 per meeting (−62%)", not "much better".
- **No estimating.** A metric phase 1 marked "not computable" stays out of the comparison — say which ones and why.
- **Do not recommend.** Direction and numbers are your whole job. What to do about them belongs to phase 4.

## Output

Return:

```markdown
### Periods compared
- **Period 1**: [label, dates, X meetings]
- **Period 2**: [label, dates, Y meetings]
- **Comparability note**: [same meeting types / different mix — and what that means]

### Metrics by period
| Metric | Period 1 | Period 2 | Change |
|--------|----------|----------|--------|
| Speaking ratio | X% | Y% | +/−Z% |
| Questions per meeting | X | Y | +/−Z |
| Filler words per minute | X | Y | +/−Z |
| Interruptions given per meeting | X | Y | +/−Z |
| Interruptions received per meeting | X | Y | +/−Z |

### Pattern directions
- **[Pattern]**: [improving / stable / worsening] — [X per meeting → Y per meeting]
- ... one line per pattern from phase 2

### Biggest changes
1. [Largest move, with numbers]
2. [Second largest, with numbers]
```

No strengths section, no growth section, no next steps.
