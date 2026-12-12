# Extra depth: capacity maths, sequencing examples, S&OP link

## Capacity arithmetic schedulers actually use
Available capacity per centre = calendar hours × demonstrated efficiency
(not nameplate rate) − planned downtime (maintenance, breaks, planned
changeovers). Load = Σ (setup + run time × quantity / yield) per job —
yield belongs in the load: at 95% first-pass yield, producing 1,000 good
units loads the centre for ~1,053 units of work. Utilisation = load /
available; sustained >85–90% at any centre means queues grow non-linearly
(queueing theory: waiting time explodes as utilisation approaches 100%),
so lead times quoted at 95% utilisation are fiction. Rough-cut capacity
planning (RCCP) checks MPS feasibility at constraint centres before MRP
explosion generates detailed infeasible orders.

## Worked sequencing example
Five jobs, one centre, processing hours / due in hours from now:
A 6h due 10, B 2h due 20, C 8h due 14, D 3h due 8, E 4h due 30.
EDD order D(3)→A(9)→C(17, late 3)→B(19)→E(23): one late job, max lateness 3.
SPT order B→D→A→E→C: completions 2,5,11,15,23; A late 1, C late 9 —
better average flow, worse maximum lateness. Setup-aware variant: if
C→B setup is 2h but B→C is 0.2h, adjacent swap evaluation catches it.
The lesson schedulers internalise: rule choice is a policy decision about
which pain to minimise (lateness vs WIP vs setups), made per product mix
and customer commitments — then applied consistently, not improvised
per job by whoever expedites loudest.

## Campaign crossover worked shape
Four families, 45-min inter-family changeover, 15 jobs. Fully campaigned:
3 changeovers ≈ 2.25h setup, but last family waits most of the week —
WIP and lead time high, due dates for late families at risk. Fully mixed
(due-date order): up to 14 changeovers ≈ 10.5h setup — over a shift of
capacity burned. Middle path: campaign within due-date buckets (this
week's dues campaigned by family, next week's separate), or family
wheels (fixed repeating sequence, e.g. A-B-C-D weekly with quantities
flexing) when demand is stable. Compute setup hours, max lateness, and
average WIP for candidate schedules; present the trade-off table to
operations/commercial rather than deciding silently.

## Finite scheduling software and its limits
APS/finite-capacity tools optimise the model they are given: wrong setup
matrix, stale routings, missing skill constraints, or unmodelled quality
holds produce precisely wrong schedules faster. Scheduler value shifts to
model maintenance, exception judgement, and commercial arbitration.
Optimiser objectives must encode policy (lateness penalties by customer
tier, setup cost, WIP cost) or the tool will minimise whatever default it
shipped with. Always sanity-check optimiser output against buffer status
and frozen-window rules before publishing.

## S&OP / IBP connection
Monthly sales-and-operations planning sets the capacity envelope
(overtime, hiring, outsourcing, inventory build) that daily scheduling
operates inside. Scheduler feedback upward: constraint load vs capacity
by month, overtime hours consumed vs plan, expedite frequency, adherence
failure causes. Persistent expedites and overtime signal an S&OP-level
mismatch (demand > demonstrated capacity), not a scheduling effort
problem. Seasonal build-ahead decisions compare inventory carrying cost
against overtime/outsourcing premiums with constraint hours as the unit.

## Inventory and WIP control
CONWIP (constant WIP): release a job only when one leaves — caps WIP,
stabilises lead time (Little's Law: lead time = WIP / throughput).
WIP caps per loop/area with visual signals beat push release from MRP
dates. Supermarket/pull buffers for repetitive components decouple
upstream variability from the constraint. Measure WIP in days of COGS
(target <5, red >8) and by location: WIP before the constraint is
protection, WIP elsewhere is usually queueing waste.

## Maintenance integration
Planned maintenance windows scheduled like jobs: on the constraint,
negotiated with production (avoid changeover peaks and due-date crunches),
with parts/kits staged so the window is wrench time, not waiting time.
Deferring constraint PM trades a planned stop for an unplanned one at a
worse time; track PM compliance and breakdown rate together. Reliability
data (MTBF by asset) feeds buffer sizing: unreliable constraint = larger
time buffer and earlier release, priced explicitly.
