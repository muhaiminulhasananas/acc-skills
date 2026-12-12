---
name: parallel-execution-optimizer
description: Make work faster safely by mapping dependencies into parallel lanes with isolated write surfaces, batched reads and checks, bounded concurrency, shared preparation for homogeneous record work with per-record verification, and a final verification table. Use when a task should be sped up with concurrent agents, batched tool calls, worktrees, or many independent verification lanes without losing correctness.
---

# Parallelism that buys speed instead of merge conflicts

Concurrency is only free when the work is actually independent. The skill is
drawing that boundary honestly: what can run at once, what must wait, what
must never run twice — and proving at the end that speed did not eat
correctness.

## Build the dependency graph before acting

1. State the objective and the done signal in one line each.
2. Split into lanes (repo scan, backend patch, frontend patch, test run,
   deploy readback…).
3. Mark each lane parallel, sequential, or gated, based on inputs it needs
   and outputs others consume.
4. Name each lane's **write surface** — files, worktree/branch, service,
   dataset. Two lanes may run concurrently only if their write surfaces are
   disjoint. Shared reads are fine; shared writes are a race you scheduled.

```text
Lane            Parallel?  Write surface      Risk    Verification
Repo scan       yes        none               low     search/status output
API patch       yes        src/api            medium  unit tests
UI patch        yes        app/components     medium  screenshot + tests
Deploy readback after both remote service     high    live URL + logs
```

## Execution rules

- Batch independent reads, searches, and status checks into single rounds.
- Isolate large implementation lanes in separate worktrees/branches; merge
  only after evidence shows the lanes are compatible, and re-run the combined
  verification after merging — green lanes can still conflict semantically.
- Start long builds/tests/backfills in background sessions, then poll
  deliberately and collect results. A background process you forget is either
  wasted work or a surprise; never leave one running past the turn unless the
  user asked for a continuing service.
- Cap concurrency to what the bottleneck tolerates: CPU cores, API rate
  limits, database connections, a reviewer's attention. More lanes than the
  bottleneck serves just moves the queue.
- If a lane discovers something that changes the plan, pause its dependents
  and update the matrix — do not let them finish building on a dead premise.
- Never parallelize destructive operations, schema migrations, writes to the
  same records, or customer-impacting deploys without an explicit gate.
  Speed is not authorization; each lane still needs whatever approval its
  action class requires.

## Homogeneous record work: share preparation, not authorization

A finite set of similar records (migrate these 40 items, update these
listings) often must be written sequentially, yet still wastes time redoing
identical preparation per record. Optimize that part:

1. Define the bounded set, ordering, exclusions, done signal, and the
   accepted mapping/contract version. Check the set's completeness against
   the source criteria — validating only the records you selected does not
   prove none were missed. Test selection edge cases (spelling variants,
   excluded records) before writing.
2. Prepare shared inputs once; record their versions and validity conditions,
   and reuse them only while those hold.
3. Per record, still check current version, permission, and prerequisites,
   and determine the exact effect. Shared preparation is not shared
   authorization. Write conditionally (version-checked update, transaction,
   or lock across check-and-write); on conflict, stop that record. If no
   conflict protection exists, do not write.
4. Verify the actual outcome per record before removing it from the
   remaining set. An attempted write is not a success; an ambiguous outcome
   is reconciled before any retry, never retried blind.
5. Carry state forward explicitly: group definition, shared-input versions,
   per-record verified outcomes, unresolved/ambiguous items, exclusions, and
   the next required check. On resumption — new executor, new tool/connector,
   next day — revalidate what may have changed, keep completed records
   excluded, reconcile ambiguous ones first, and rebuild the executable set
   from still-authorized unresolved work. Never replay completed effects
   because a new executor took over, and never erase a deviation from the
   record because a later attempt succeeded.
6. If the contract or prerequisites change mid-group, pause and replan the
   affected remainder; verified work stays verified.

## Reporting

End with evidence, not a speed claim:

```text
Lanes run: 5 · completed: 4 · blocked: deploy readback (DNS)
Fast path: batched scan + focused tests; UI/API in parallel worktrees
Verification: lint ✓ · unit ✓ · merged build ✓ · live smoke pending
Skipped: full e2e (reason) — not hidden inside "all green"
```

Do not claim a measured speedup you did not measure, and separate waiting on
approvals/external systems from coordinator idle time — overlapping your own
calls does not prove backend concurrency.

## Pitfalls

- Parallel lanes editing the same files, then "resolving" by picking a side.
- Fan-out so wide that rate limits or lock contention make it slower.
- Treating backgrounded as done; reporting before lanes return.
- Retrying ambiguous writes in parallel with the reconciliation that should
  precede them.
- Hiding a blocked or skipped lane inside a success summary.

## Verification gate

Every lane's output checked by its named verification; merged state re-tested
as a whole; blocked/skipped lanes named with reasons; no stray background
processes; per-record work shows verified outcomes and a remaining set that
matches reality.


## Planner/executor walkthrough (synthetic, not a benchmark)

Records A, B, C share accepted mapping M1 and tool contract T1; writes stay
sequential even though preparation is shared. This illustrates the protocol;
it is not a measured speedup or an executed connector test, and no latency or
fault attribution should be inferred from it.

```text
Planner: group=[A,B,C]; shared=M1+T1+source refs; verified={}; remaining=[A,B,C]
A: confirm shared inputs valid → read A's version, permission, prerequisites
   → exact effect → conditional write → verify outcome
   → verified={A: evidence}, remaining=[B,C]
B, then C: reuse preparation; repeat every per-record check;
   leave `remaining` only after verified success
Replan: T1→T2 pauses dependents for contract review; B's prerequisite
   failure leaves B unresolved; A's evidence is preserved and only
   invalidated inputs are refreshed
```

Carry-forward state names: the group, shared-input versions and validity
conditions, per-record verified outcomes, unresolved/uncertain effects,
remaining records, completed-work exclusions, and the next required check.
On resumption revalidate anything that may have changed; a new executor
never replays completed effects, and a new user request or changed scope is
a new contract, not a continuation.

**Resume after a connector/tool change.** Suppose A completed and is excluded
from further change, B failed with confirmed absence of effects, C was never
attempted, and D's outcome is ambiguous. Carry those states and evidence
into the new route: A stays excluded; D is reconciled before any retry; the
executable set is rebuilt from still-authorized unresolved work (B and C
only after their checks pass) under the newly validated tool contract with
the same intended effects. Never rebuild the original batch as executable,
and never erase earlier deviations because a later attempt succeeds. If
admission requires separate write kinds or stages, preserve those boundaries
and prepare the next stage from verified returned keys/versions — don't
widen an assignment or bypass approval for speed. One executor may hold the
group where the admission contract permits; a separate task/review is for a
real dependency, changed contract, or risk, not after every success.

## Evaluation criteria and timing honesty

Check that ordinary successes advance A→B→C without repeating unchanged
discovery, that a changed contract or failed prerequisite still triggers
review, per-record checks stay intact, and unverified outcomes stay
unresolved. For an already-ready group, keep readiness, handoff, and
first-action times in the existing journal; separate required checks and
approval waits from coordinator waiting — client-side call overlap proves
neither backend concurrency nor throughput gain. If a dependent step in one
group is denied, hold it while an authorized independent group proceeds;
preserve chronological ordering inside the owner's completion unit and all
exclusions. Probe selection with a spelling variant and an excluded record
against the accepted criteria; retain omitted eligible work and overflow
before any unprepared write; a version conflict or missing conflict
protection must produce no write. These are proposed synthetic checks, not
live-system results — report what was actually executed separately.

## Lane examples and failure modes

Typical lanes: repo inspection, file reads, API checks, browser checks,
build/test lanes, deploy readbacks, multi-worktree implementation. Matrix
rows pair each lane with parallel-or-not, write surface, risk, and its
verification (search/status output, unit tests, browser screenshot, live
URL + logs). Failure modes to name in the report: concurrency that created
conflicting edits; benchmarking the tool instead of the task; calling "fast"
done before correctness; forgotten running sessions; skipped checks hidden
behind a success summary. Frontmatter tools for this skill: Read, Write,
Edit, Bash, Grep, Glob.
