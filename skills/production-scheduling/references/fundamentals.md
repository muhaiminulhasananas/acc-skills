# Scheduling fundamentals in depth

## Forward/backward, finite/infinite, where MRP breaks
Forward: start at material availability, sequence operations, earliest
finish. Backward: start at due date, latest permissible starts; the gap
is slack, allocated deliberately (buffer before the constraint and before
shipping, not smeared everywhere). MRP assumes fixed lead times, infinite
capacity, perfect BOM accuracy. It breaks when lead times are queue-
dependent (compress under light load, expand under heavy), when multiple
orders compete for one constraint, and when BOM errors create phantom
demand — a work order with no real consumption behind it. The scheduler's
job is exactly the residue MRP cannot resolve: finite sequencing, priority
arbitration, and exception handling. Treat MRP dates as proposals.

## Drum-Buffer-Rope operating rules
- Drum: constraint schedule is the plant's master schedule; protect its
  sequence from casual insertion.
- Buffer: time buffer before the constraint (~50% of its lead time to
  start), plus a shipping buffer before due dates. Monitor penetration:
  green <33% (healthy), yellow 33–67% (prepare expedite), red >67%
  (expedite now, find why). Buffer consumption trends diagnose upstream
  reliability better than utilisation reports.
- Rope: release material at drum pace minus buffer; releasing earlier only
  converts warehouse stock into floor WIP and hides priorities.
- Subordination: non-constraint utilisation is not a goal. Idle
  non-constraint time is the price of flow; measuring supervisors on local
  utilisation destroys DBR. Measure throughput, due-date performance, WIP.

## Changeover optimisation detail
SMED phases: (1) observe and document current setup, (2) separate internal
vs external, (3) convert internal to external (pre-stage tooling, pre-heat,
offline presetting), (4) streamline remaining internal work (quick clamps,
standardised heights, parallel tasks with two operators). Scheduling
exploits the setup matrix (A→B ≠ B→A in general): record minutes and cost
(labour + scrap + lost output) per ordered pair. Mandatory sequence
constraints (allergen sequencing in food, hazardous-material order in
chemical, colour light→dark) are hard constraints that prune the matrix.
Campaign vs mixed-model crossover: total changeover minutes saved by
campaigning vs extra cycle stock carrying cost + lead-time/due-date risk;
compute both schedules for the actual job set — the answer flips with mix
and due-date spread, which is why it is computed, not standardised.

## Bottleneck identification procedure
1. Utilisation by work centre, trailing 2 weeks, **by shift**.
2. Rank load/available hours; top centre is the suspect.
3. Causal test: +1 h there → more plant output? Downstream starved when
   it stops? Upstream blocked when it runs?
4. Shifting check: top centre changes by shift/week → mix-driven shifting
   bottleneck; schedule the constraint per shift/period, keep buffers
   flexible.
5. Artificial-constraint check: overloaded only because upstream dumps
   batches → fix release/batch sizes, not capacity.
Elevation options in order: exploit (protect from starvation/blockage,
quality at constraint, setup reduction), subordinate, then elevate
(overtime, alternate routing, capital) — capital first is the expensive
way to move the constraint one step downstream.

## Disruption responses by type
- **Breakdown**: repair estimate first; constraint or not; throughput
  loss/hour; contingency (alternate routing, overtime, outsourcing);
  re-sequence unlocked jobs; maintenance priority follows constraint status.
- **Material shortage**: substitutes/alternate BOMs (engineering approval),
  partial build + kit completion, split lots, expedite; do not start jobs
  that will strand as WIP without a completion path.
- **Quality hold**: exclude held stock, re-run, assess customer commits
  fed by held WIP, disposition clock with quality (paint defect on 200
  assemblies feeding tomorrow's constraint is a throughput emergency).
- **Absenteeism**: skill matrix lookup, certified-operator coverage,
  cross-trained cover, overtime within rest rules, re-sequence to work
  the present crew can run.
- **Order change after start**: sunk cost, rework feasibility, knock-on
  to other commits; commercial decision with numbers, not floor improvisation.
Re-sequencing priority: (1) constraint uptime, (2) customer commitments by
tier/penalty, (3) minimum added changeover, (4) WIP/flow tidiness.

## Labour and OEE detail
Skill matrix maintenance is scheduling infrastructure: certifications
expire, operators rotate; a stale matrix produces infeasible schedules
that fail on the floor. Cross-training priority: constraint first, then
centres feeding it, then single-operator dependencies anywhere.
OEE loss accounting: availability (breakdowns, unplanned stops — target
unplanned <5% of scheduled time; preventive/predictive maintenance,
operator daily checks), performance (speed loss, micro-stops — a 100/h
machine at 85/h is 15% performance loss; worn tooling, feed inconsistency,
sensor false triggers, hesitation), quality (scrap/rework; FPY target
>97% at constraint, red <93%). Planned vs unplanned downtime in the
availability denominator must be one declared standard plant-wide, or OEE
comparisons are fiction; TEEP for calendar-time comparison.

## ERP/MES loop
Work order = routing + BOM + due date + quantity; scheduling assigns
operations to centres and times within calendars (shifts, maintenance,
holidays). MES actuals close the loop each shift: compare scheduled vs
actual per operation, update remaining work, re-sequence horizon, publish.
Plan adherence failures get root causes recorded (material, labour,
equipment, quality, schedule quality itself) so sequencing rules improve —
a schedule nobody can adhere to is a planning defect, not a floor defect.
