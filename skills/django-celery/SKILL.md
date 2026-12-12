---
name: django-celery
description: Add reliable background and scheduled work to Django with Celery — app setup, idempotent task design, retries with backoff, publish-after-commit, beat scheduling, canvas workflows, monitoring, and testing. Use when offloading slow work (email, reports, imports) or adding periodic jobs to a Django project.
---

# Django + Celery

Celery's defaults are optimistic: tasks can be delivered twice, workers die mid-job, and the broker is not your database. Design tasks as if each will run twice and the worker will vanish once — then the normal case is boring.

## Setup essentials

- `config/celery.py` creates the app, reads config from Django settings with a `CELERY_` prefix, and autodiscovers tasks; import it in `config/__init__.py` so workers and web share registration.
- Broker Redis or RabbitMQ; JSON serialisation only (pickle is a code-execution hole if the broker is ever exposed).
- Separate worker and beat processes in production; combined `-B` mode is dev-only. One beat instance ever, or scheduled jobs duplicate.
- Route queues by workload class (interactive-ish vs bulk) so a report flood can't starve password-reset emails.

## Task design rules

1. **Pass IDs, not model instances.** Arguments are serialised; instances go stale and bloat messages. Fetch fresh inside the task, handle "row deleted meanwhile" gracefully.
2. **Idempotent by construction.** Guarded updates (`filter(status="pending").update(status="sent")` and check rowcount), unique constraints, or claim-then-finalise patterns. Assume redelivery.
3. **Publish after commit.** Enqueueing inside a transaction that later rolls back creates tasks for data that doesn't exist. Use `transaction.on_commit(...)` or Celery's on-commit helpers; for must-not-lose delivery, a transactional outbox with a publisher process is the honest answer (see `references/reliability.md`).
4. **Retries with judgement.** Retry transient failures (network, downstream 5xx) with exponential backoff + jitter and a max count; never retry deterministic failures (validation, missing row) — they will fail identically and clog the queue. Distinguish them explicitly.
5. **Time limits.** Soft limit to clean up, hard limit to kill; a task without limits can occupy a worker forever.
6. **Small, named, observable.** Explicit task names, structured logging with the entity ID, metrics on duration/failure by task name.

## Scheduling & composition

Beat schedules in code for fixed jobs; database-backed schedules (django-celery-beat) when operators must edit timing without deploys. Canvas primitives — chain (sequence), group (parallel), chord (parallel + callback) — compose well but debug poorly; prefer explicit orchestration tasks when the flow has branching or compensation logic.

## Testing

- Unit-test task bodies as plain functions; no broker needed.
- Eager mode (`CELERY_TASK_ALWAYS_EAGER`) for integration tests, knowing it hides serialisation and timing bugs — keep at least one test path through a real broker/worker for critical tasks.
- On-commit publishing needs captured callbacks in `TestCase` (transactions never commit there); see the reference file.
- Test the retry policy: transient error retries, permanent error doesn't, duplicate delivery is harmless.

## Operations

Monitor queue depth and oldest-message age (depth alone hides stuck work), worker heartbeats, and failure rate per task; Flower or broker tooling for inspection. Alert on age and failure spikes, not raw counts. Dead-letter/failed-task review is a routine, not an archaeology project.

## Verification gate

Duplicate delivery test passes · rollback doesn't enqueue · worker kill mid-task recovers or fails visibly · beat runs exactly once · queue-age alert fires in a drill · eager-mode and real-broker tests both green.

## Pitfalls

Model instances as arguments · calling `.delay()` inside uncommitted transactions · retrying everything forever · one queue for everything · beat duplicated across hosts · tasks doing request/response work synchronously "just this once".

## References
- `references/setup-and-patterns.md` — install, settings, workers, task patterns, beat, canvas, monitoring, testing matrix.
- `references/reliability.md` — acks, worker loss, on-commit, outbox, test capture.
- `references/worked-examples.md` — decision tables, worked flows, failure drills, gate.
