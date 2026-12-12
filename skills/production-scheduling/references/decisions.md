# Decision frameworks, edge cases, metrics

## Job priority sequencing
1. Past-due, or will miss due date without immediate processing → first,
   ordered by penalty exposure (contractual penalties > reputational >
   internal inconvenience).
2. Feeding the constraint with buffer in yellow/red → next; starving the
   drum to run a "more urgent" non-feeding job loses plant throughput.
3. Remaining jobs by dispatching rule for the mix (EDD / SPT /
   setup-aware EDD with >30-min swap rule).
4. Tie-break: higher customer tier, then higher margin.

## Changeover sequence optimisation
1. Build the ordered setup matrix (minutes + cost per A→B pair).
2. Mark prohibited transitions (allergen, hazmat, quality) as hard constraints.
3. Nearest-neighbour from current product for a feasible baseline.
4. 2-opt adjacent swaps: keep if total setup falls and no due date breaks.
5. Validate due dates; insert any missing job earlier even at higher setup
   cost. Due-date compliance outranks setup elegance.

## Disruption re-sequencing
1. Impact window: hours/shifts unavailable; is it the constraint?
2. Freeze in-process and ≤2 h-to-start work unless physically impossible.
3. Re-sequence the rest by priority logic with updated availability.
4. Communicate ≤30 min to centres, supervisors, material handlers.
5. Stability lock ≥4 h / to next shift; constant re-sequencing is its own
   disruption.

## Edge cases
1. **Shifting bottleneck mid-shift**: mix change moves constraint from
   machining to assembly by mid-morning; the 06:00-optimal schedule is
   wrong by 10:00. Needs buffer monitoring and a mid-shift re-plan trigger,
   not blind adherence.
2. **Only certified operator absent** (regulated coating): line cannot
   legally run. Options are certified cover, overtime from another shift
   within rest rules, or re-sequencing to non-regulated work — never
   uncertified operation.
3. **Two tier-1 rush orders collide**: satisfying one delays the other;
   this is a commercial decision (penalties, relationship, margin) with
   scheduler-supplied numbers, escalated — not decided by who shouted last.
4. **MRP phantom demand** from BOM error: work order with no real demand;
   verify consumption before consuming constraint capacity; fix the BOM
   and purge generated orders.
5. **Quality hold on constraint-feeding WIP**: re-plan excluding held
   stock, expedite disposition/replacement production, notify affected
   commits early.
6. **Constraint breakdown**: maximum-damage disruption; immediate
   maintenance response, throughput-loss accounting per hour, contingency
   routing/overtime decisions within the hour.
7. **Wrong material delivered mid-run**: quarantine, identify kitted jobs,
   re-sequence to unaffected work, supplier corrective action; do not
   "run and sort later" on specification-critical material.
8. **Customer changes spec after start**: sunk cost + rework feasibility +
   displacement cost presented for commercial decision; schedule absorbs
   only approved changes.

## Communication templates (shapes)
- **Daily schedule**: table — sequence, job, product, qty, start, line,
  operator, material staged Y/N.
- **Change notice**: `SCHEDULE CHANGE effective {time}` — reason, jobs
  moved, new sequence/times, frozen jobs unchanged.
- **Escalation**: impact (constraint hours, orders at risk, $), cause,
  proposed response, decision needed by when.
- **Overtime request**: hours/people/shift, cost, at-risk revenue/orders,
  union-rule compliance statement.
- **Customer impact**: order, new ETA, cause in neutral terms, recovery
  plan, next update time. Send before they chase.
- **Maintenance window**: line, window, justification (changeover peak
  avoided), deferral impact.

## Performance indicators
| Metric | Target | Red flag |
|---|---|---|
| Schedule adherence (start ±1 h) | >90% | <80% |
| On-time delivery to commit | >95% | <90% |
| OEE at constraint | >75% | <65% |
| Changeover vs standard | <110% | >130% |
| WIP days (WIP value / daily COGS) | <5 | >8 |
| Constraint utilisation (producing/available) | >85% | <75% |
| First-pass yield at constraint | >97% | <93% |
| Unplanned downtime / scheduled | <5% | >10% |
| Labour utilisation | 80–90% | <70% or >95% |

Pair with your constraint hierarchy, frozen-window policy, and expedite-
approval thresholds; record adherence-failure root causes beside the
workflow so rules improve from evidence.
