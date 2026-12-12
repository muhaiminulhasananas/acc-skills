# Setup, Task Patterns, Canvas, Monitoring (Django + Celery)

Delivery/ack/on-commit depth: `references/reliability.md`.

## Installation and app entrypoint

```bash
pip install 'celery[redis]' django-celery-results django-celery-beat
```

`config/celery.py`: set `DJANGO_SETTINGS_MODULE` default, create
`Celery('myproject')`, `app.config_from_object('django.conf:settings',
namespace='CELERY')`, `app.autodiscover_tasks()` (finds `tasks.py` in each
installed app), plus a bound `debug_task` with `ignore_result=True` printing
`self.request`. `config/__init__.py` imports the app as `celery_app` so
registration happens when Django starts. Use `shared_task` in app code so
tasks don't import the project app directly (avoids circular imports).

## Settings that matter

| Setting | Recommended starting point | Why |
|---|---|---|
| `CELERY_BROKER_URL` | env, default `redis://localhost:6379/0` | Redis recommended; RabbitMQ also fine |
| `CELERY_RESULT_BACKEND` | env, default `django-db` | Results queryable in Django |
| `CELERY_ACCEPT_CONTENT` / task+result serializers | `['json']` / `'json'` | Never pickle: broker exposure = code execution |
| `CELERY_TASK_TRACK_STARTED` | `True` | Distinguish started vs pending |
| `CELERY_TASK_TIME_LIMIT` | 30 min hard | Kill runaway workers' tasks |
| `CELERY_TASK_SOFT_TIME_LIMIT` | 25 min soft | `SoftTimeLimitExceeded` allows cleanup first |
| `CELERY_WORKER_PREFETCH_MULTIPLIER` | `1` | Fair distribution; long tasks not hoarded |
| `CELERY_RESULT_EXPIRES` | 24 h | Results table doesn't grow forever |
| `CELERY_BEAT_SCHEDULER` | `django_celery_beat.schedulers:DatabaseScheduler` | Operator-editable schedules |
| `INSTALLED_APPS` | add `django_celery_results`, `django_celery_beat` | Backends/scheduler tables |

## Running processes

```bash
celery -A config worker --loglevel=info                     # dev worker
celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
celery -A config worker --beat --loglevel=info              # dev only, never production
celery -A config worker --loglevel=warning --concurrency=4 -Q default,high_priority
```

Production: workers under systemd/supervisord (restart on crash), separate
queues per priority (`-Q default,high_priority,low_priority`), exactly one
beat node. Concurrency is a memory/CPU decision per task class, not a
default to copy: I/O-bound tasks tolerate more, CPU-bound want ≈ cores.

## Task design patterns

**Basic:** explicit name (`notifications.send_welcome_email`), pass the PK,
fetch fresh inside, treat "row deleted meanwhile" as a logged no-op return
(not an exception — the task is impossible, retrying changes nothing), log
with the entity ID. Imports of models/services inside the function or at
module top per project convention; avoid import cycles either way.

**Retryable:** `bind=True`, `max_retries=5`, `default_retry_delay=60`,
`autoretry_for=(ConnectionError, TimeoutError)`, `retry_backoff=True`,
`retry_backoff_max=600`, `retry_jitter=True` (thundering-herd protection).
Rate-limit responses deserve `self.retry(exc=…, countdown=retry_after)` from
the provider header instead of generic backoff. Never autoretry
deterministic errors (validation, missing row, permission) — they clog queues
failing identically.

**Idempotent:** guarded conditional update
(`filter(pk=…, status=PROCESSING).update(status=SHIPPED, …)` and check the
rowcount; zero rows = already done or gone, log and return). For external
side effects (charging), claim ownership first under `select_for_update`
with a stable attempt ID (`self.request.id` survives retry/redelivery),
call the provider with an idempotency key (`order:{id}`), then finalise
only if still the owner. Returning after recording a final error makes
Celery record `SUCCESS` — persist the error **and** re-raise. Broker
dead-letter queues are not a substitute for a queryable error record.

**Soft time limit:** per-task `soft_time_limit=120, time_limit=150`; catch
`SoftTimeLimitExceeded`, clean partial files/state, re-raise. Cleanup code
must itself be fast — the hard limit is coming.

## Calling tasks

`.delay(pk)` fire-and-forget · `apply_async(args=[pk], countdown=3600)` or
`eta=timezone.now()+timedelta(days=1)` for future work ·
`apply_async(..., queue='high_priority')` routing · `.apply()` synchronous,
tests/debugging only — calling it in a production view blocks the request
and defeats the queue. Inside a DB transaction use `delay_on_commit()` /
`apply_async_on_commit()` (Celery ≥5.4) or `transaction.on_commit()`; see
reliability reference for outbox boundaries and test capture.

## Beat scheduling

Code-defined `CELERY_BEAT_SCHEDULE` with `crontab(hour=2, minute=0)` daily,
plain seconds (`60.0`) for intervals, `crontab(day_of_week='monday',
hour=8, minute=0)` weekly. Database-defined via `CrontabSchedule` +
`PeriodicTask.objects.update_or_create(...)` with JSON args and `enabled`
flag when operators must edit without deploys. One scheduler prevents
duplicate **publication**; it does not prevent overlapping **execution** —
long periodic tasks need an atomic active-run lease (owner + expiry/
recovery) and must stay idempotent if the lease expires. A unique schedule
row alone does not serialise runs.

## Canvas composition

`chain(fetch.s(id), transform.s(), load.s())` sequential, result feeds next ·
`group(send.s(uid) for uid in ids)` parallel · `chord(group(...),
aggregate.s())` parallel + callback receiving the list of results. Canvas
debuggability is poor with branching/compensation; prefer an explicit
orchestration task that records state when the flow can partially fail.
Chords need a result backend. Immutable signatures (`.si()`) when the
previous result must not be injected.

## Failure monitoring and operations

`task_failure` signal handler → Sentry scope with task name, task_id, args,
kwargs, then capture. Inspect: `celery -A config inspect active|stats|
reserved`; queue length `redis-cli llen celery`; Flower
(`pip install flower`, `celery -A config flower --port=5555`) for a live
view. Alert on oldest-message age and per-task failure rate, not raw depth.
Watch: worker heartbeats, retry storms after a downstream outage, beat
duplication after deploys, result-table growth, poison tasks looping under
worker-loss redelivery.

## Testing matrix

| Layer | How | Proves | Does not prove |
|---|---|---|---|
| Unit | Call task body directly, mock services, `@pytest.mark.django_db` | Logic, missing-row no-op | Serialisation, routing, acks |
| Eager integration | `CELERY_TASK_ALWAYS_EAGER=True`, `CELERY_TASK_EAGER_PROPAGATES=True` | Request selects right task/args | Worker behaviour of any kind |
| On-commit | `django_capture_on_commit_callbacks(execute=True)` / `captureOnCommitCallbacks` | Publish only after commit | Real commit visibility |
| Real broker | `celery_worker` fixture + real broker/backend | Serialisation, routing, retry, ack/redelivery | Production scale |
| Retry unit | Mock raises `ConnectionError`, `.apply(throw=True)` | First attempt raises; count == 1 eager | Backoff timing in worker |

Keep real-broker tests in a separate, slower suite so eager green is never
mistaken for worker evidence.

## Production checklist

Worker restarts supervised · late ack only per-task after idempotency proof
· worker-loss redelivery opt-in with poison protection · prefetch 1 ·
queues split by priority · soft+hard limits set · Sentry on `task_failure` ·
Flower/monitor visible · single beat · periodic overlap lease · JSON only ·
results expiry set · queue-age alerts drilled.

Related: django-patterns, django-tdd, python-testing.
