# Worked Examples, Decision Tables, Failure Drills

Setup/patterns: `references/setup-and-patterns.md`; delivery semantics:
`references/reliability.md`.

## Decision: should this be a task at all?

| Work | Answer |
|---|---|
| Email, PDF, import, webhook call, image processing | Task — slow, retryable, user shouldn't wait |
| Periodic cleanup/digest/sync | Beat-scheduled task |
| Must complete before response is truthful (payment capture result) | Synchronous service call; task only for follow-ups |
| Sub-100ms DB write | Inline; queue overhead and failure modes cost more |
| Fan-out to many recipients | Group/chord or one task per recipient (isolation) |

## Decision: queue and priority

Separate queues by latency class and blast radius: `high_priority`
(password resets, OTP), `default` (welcome email, syncs), `low_priority`
(reports, digests, backfills). A bulk backfill must never starve resets.
Route at call site with `queue=` or centrally with task routes; document
which worker pools consume which queues, and alert per queue on oldest age.

## Worked example: password-reset email end to end

View creates token row in a transaction, calls
`send_reset_email.delay_on_commit(user.pk, token_id)`. Task fetches fresh
rows; missing/expired token = logged no-op; provider 5xx/connection error
retries with backoff+jitter (max 5, cap 600s); provider 4xx (bad address)
records failure and does not retry. Idempotency: token marked sent via
guarded update; duplicate delivery finds it sent and returns. Tests: unit
(missing user, expired token, provider error classes), on-commit capture
(not called before commit, called after), real-broker smoke (serialisation
+ routing to high_priority). Drill: kill worker mid-send; with late ack the
task redelivers and the guard prevents a second email; without the guard
this drill is exactly how users get duplicates.

## Worked example: nightly report that must not overlap

Beat fires 02:00 daily. Task claims an active-run lease (unique row, owner
ID, expiry 3h) atomically; if claim fails, log and exit — yesterday's run is
still going or a duplicate beat exists. Generate to a temp path, publish
atomically, release lease in `finally`. Soft limit 25m triggers cleanup of
partials; hard limit 30m kills. Idempotent output key (report date) means a
rerun overwrites the same artifact rather than creating a second truth.

## Failure drills (run before production, not during incidents)

1. **Rollback drill:** raise inside the transaction after enqueue call;
   assert no task published (on-commit) — and know the outbox is needed if
   publish-after-commit failure must also be impossible to lose.
2. **Duplicate delivery:** execute the same task twice with same args;
   assert one side effect.
3. **Worker kill:** SIGKILL mid-task; observe ack behaviour you configured
   (lost vs redelivered) matches the design, poison tasks don't loop.
4. **Broker outage:** stop Redis; web requests must fail/degrade as
   designed, not hang; recovery drains backlog without retry storm
   (jitter earns its keep here).
5. **Beat duplication:** start a second beat in staging; confirm monitoring
   catches duplicate publication and leases prevent overlap damage.
6. **Downstream 429:** provider rate-limits; retry countdown honours
   `Retry-After`, queue age alert fires before users complain.

## Edge cases

- **ETA/countdown far future:** broker visibility/timeout settings can
  redeliver long-scheduled tasks early on some transports; prefer beat or a
  DB due-date scan for days-ahead work.
- **Huge arguments:** pass IDs and fetch; megabyte payloads bloat broker
  memory and result backend.
- **Task renamed:** in-flight messages use the old name; deploy workers
  accepting both or drain first. Explicit names make this visible.
- **Clock skew:** eta scheduling assumes synchronised clocks; prefer
  countdown for relative delays.
- **Result backend growth:** expiry set, cleanup job verified, `ignore_result`
  for fire-and-forget tasks that nobody polls.
- **Chord partial failure:** one header task failing fails the chord
  callback path; design aggregation to tolerate/report missing chunks.

## Verification gate

- [ ] JSON-only serialisation; IDs not instances; names explicit.
- [ ] Idempotency + duplicate-delivery test; retry classes distinguished.
- [ ] On-commit publishing tested with captured callbacks; outbox decision
      recorded where loss is unacceptable.
- [ ] Soft/hard limits, prefetch, queues, single beat, overlap lease set.
- [ ] Failure signal → alerting; queue-age alert drilled; Flower/monitor up.
- [ ] Unit + eager + real-broker suites green, kept separate.
