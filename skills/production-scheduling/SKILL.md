---
name: production-scheduling
description: Production scheduling for discrete/batch manufacturing — finite-capacity sequencing, constraint (drum-buffer-rope) management, changeover/SMED optimization, line balancing, OEE analysis, and disruption re-sequencing across ERP/MES. Use when orders compete for constrained work centres, a breakdown/shortage/absence forces re-planning, or campaign-vs-mixed-model trade-offs need numbers.
---

# Production Scheduling

Finite-capacity sequencing for discrete/batch manufacturing (typically
3–8 lines, 50–300 direct labour per shift): find the constraint, protect
it, sequence everything else around it, and re-plan disruptions without
destabilising committed work. Depth: [references/fundamentals.md](references/fundamentals.md)
(changeover, bottleneck, OEE, ERP/MES), [references/decisions.md](references/decisions.md)
(priority logic, heuristics, disruption playbook, metrics, templates).

## When to use
Orders competing for constrained work centres; breakdown/shortage/absence
forcing re-sequencing; campaign-vs-mixed-model trade-offs; slotting a hot
order into a loaded schedule; shift-level bottleneck changes.

## Core method
1. **Identify the constraint** from utilisation + OEE data (by shift, not
   averaged) and verify causally: would +1 hour there raise plant output?
2. **Classify demand**: past-due first, constraint-feeding next, then the
   rest by dispatching rule.
3. **Sequence** with the rule matching the mix: EDD (high variety/short run,
   minimises maximum lateness), SPT (long run/few products, minimises flow
   time and WIP), setup-aware EDD where sequence-dependent setups dominate
   (swap adjacent jobs when a swap saves >30 min setup with no due-date miss).
4. **Optimise changeovers** from the setup matrix: nearest-neighbour
   baseline, 2-opt improvement, hard sequence constraints respected,
   due dates validated last and overriding setup savings.
5. **Lock a stabilisation window** (typically 24–48 h) so committed jobs
   stop churning; material, tooling, and labour are staged against it.
6. **Re-plan disruptions** by re-sequencing only unlocked jobs; publish to
   MES/shop floor within 30 minutes; then hold a stability lock (≥4 h or
   to next shift) unless a new disruption hits.

## Scheduling fundamentals (summary)
Forward scheduling from material availability finds earliest completion;
backward from due date finds latest start — slack is the difference, and
negative slack is a decision, not a surprise. MRP plans at infinite
capacity with fixed lead times and perfect BOMs; finite-capacity scheduling
respects machines, labour, tooling, and calendars. Drum-Buffer-Rope: the
constraint (drum) sets the pace, a **time** buffer (typically ~50% of
constraint lead time; green <33% consumed, yellow 33–67% expedite, red
>67% act now) protects it from starvation, the rope releases work at the
drum's pace. Non-constraints subordinate: running them at 100% while the
constraint runs 85% only builds WIP. JIT/heijunka levelling sequences
mixed models proportionally (3:2:1 mix → A-B-A-C-A-B) to smooth component
consumption. Full treatment in the reference.

## Changeovers
SMED: separate external setup (while previous job runs) from internal
(machine stopped), convert internal→external, streamline what remains.
Sequence light→dark / small→large / simple→complex in paint, coating,
printing, textiles (light-to-dark flush ~5 min; dark-to-light a full clean).
Campaign scheduling minimises changeovers but inflates WIP and lead time;
mixed-model does the reverse — the crossover is arithmetic: changeover cost
vs inventory carrying cost vs delivery risk, computed per family mix, not
argued by preference. Example: 15 jobs, 4 families, 45-min inter-family
changeovers — campaign if due dates tolerate the WIP, mixed if lead-time
or due-date spread dominates; show both schedules' numbers.

## Bottleneck management
WIP piling in front of a centre does not prove it is the constraint: the
upstream centre may batch-dump, a shared resource (crane, inspector, test
rig) may starve it, or quality holds may block it. Verify causally and by
shift — constraints shift with product mix, equipment condition, and
staffing; a centre that constrains days may be idle at night. Artificial
constraints (victims of poor upstream scheduling) are fixed by fixing the
release policy, not by adding capacity. Buffer management and
subordination rules: reference.

## Disruption playbook (summary)
Breakdown: get repair estimate, determine if it is the constraint (every
constraint minute lost is plant throughput lost), reroute what alternate
routing allows, protect customer commitments by tier/penalty, minimise
added changeover. Material shortage: substitutes, alternate BOMs, partial
builds to the missing component (kitting), expedite purchasing. Quality
hold: held WIP is invisible — re-run excluding it immediately. Absenteeism:
cross-training matrix decides feasibility; a certified-operator absence can
disable a regulated line outright. Freeze work in process or starting
within ~2 h; communicate within 30 min; stability lock after.

Worked shape — constraint CNC down 4 h: queued jobs split into reroute to
the alternate line (check tooling/operator certification, not just machine
availability), wait (buffer covers), and re-sequence behind; overtime
decision priced as constraint-hours recovered vs premium cost; customer
impact notices sent for any commit now at risk, before the customer asks.
Hot order into a loaded week: find slack honestly (jobs that can absorb a
1-shift delay without missing commits), price the displacement, get the
commercial decision recorded — expedites approved by sales alone, silently
taxing other customers, are how schedules lose credibility.

## Labour
Shift patterns (3×8, 2×12, 4×10) differ in overtime rules, handover loss,
and fatigue. Skill matrix (operator × centre × trainee/qualified/expert)
is a scheduling constraint, not HR paperwork: a job routed to a centre with
no qualified operator on shift is infeasible. Cross-training ROI is
quantifiable at the constraint: throughput $/hour × absenteeism rate ×
starvation probability avoided. Union rules (overtime by seniority, 8–10 h
rest between shifts, reassignment limits) are hard constraints in the
schedule, discovered in planning — not on the floor.

## OEE
OEE = Availability × Performance × Quality. Availability = (planned
production time − downtime)/planned production time; Performance =
(ideal cycle time × total pieces)/operating time; Quality = good/total.
World-class ≈85% (90×95×99.9); constraint target >75%, red flag <65% for
3 consecutive shifts. Planned downtime treatment varies by standard —
TEEP includes all calendar time when comparing across plants/shift
patterns. Losses: breakdowns/micro-stops (availability), speed loss and
minor stops (performance), scrap/rework (quality — first-pass yield <95%
at the constraint directly cuts effective capacity; +2% yield there equals
+2% capacity). Improve OEE at the constraint first; elsewhere it is local
optimisation.

## ERP/MES interaction
Demand → MPS → MRP explosion → planned orders; the scheduler converts to
finite, sequenced work orders carrying routing (operations, centres, setup
+ run times), BOM, and due date, slotting each operation in time. MES
captures actual start/end, quantities, scrap, downtime reasons; plan
adherence (jobs started within ±1 h, target >90%) is the plan-vs-reality
gap metric. Rolling re-plan each shift: fold in actuals, re-sequence the
remaining horizon, publish. SAP PP / Oracle flows differ in screens, not
in this logic.

## Communication
Daily schedule: table, job sequence/start/line/operator, no paragraphs —
the shop floor does not read prose. Change notice: urgent header, reason,
jobs affected, new sequence, effective time. Escalation: impact magnitude
first (constraint hours lost, orders at risk), then cause, proposed
response, decision needed. Overtime request: quantified (hours, people,
cost vs at-risk revenue, union compliance). Customer delay notice: as soon
as likely, new date, cause without internal blame, recovery plan.
Maintenance window request: specific window, business justification,
impact of deferral. Templates in reference.

## Escalation triggers
Constraint down >30 min unplanned → production + maintenance managers,
immediate. Plan adherence <80% for a shift → root-cause with supervisor
within 4 h. Order projected to miss commit → sales/customer service with
revised ETA within 2 h of detection. Overtime >20% over weekly budget →
plant manager with cost-benefit within 1 business day. Constraint OEE
<65% 3 shifts → focused improvement event within a week. Constraint yield
<93% → joint review with quality within 24 h. MRP load >15% over finite
capacity next week → capacity meeting 2 days before that week.
Chain: Scheduler → Production Supervisor → Production Manager → Plant
Manager → Operations VP, compressed when the constraint is down.

## Verification gate
- [ ] Constraint identified causally, by shift, not by WIP pile alone
- [ ] Sequence respects hard constraints, skill matrix, frozen window
- [ ] Due-date validation run after changeover optimisation
- [ ] Disruption re-plan published ≤30 min; stability lock set
- [ ] Customer impacts notified proactively with revised ETAs

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
