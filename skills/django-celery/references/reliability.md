# Celery Delivery Reliability (Django)

Read when changing acknowledgement behaviour, worker-loss handling, or
task publication around database transactions.

## Acknowledgements and redelivery

By default Celery acknowledges a message before executing it: a worker
crash loses the task. Late acknowledgement (`acks_late=True`) redelivers
on interruption — which means the task may run more than once, so enable
it only for idempotent tasks. Worker-loss redelivery additionally needs
`task_reject_on_worker_lost`; that can loop forever on poison tasks, so
pair it with monitoring and a max-redelivery/dead-letter strategy.
Failure/timeout acknowledgement is governed separately
(`task_acks_on_failure_or_timeout`) and only applies with late acks.

## Publishing after commit

`transaction.on_commit(lambda: task.delay(...))` prevents enqueueing work
for rolled-back data. Newer Celery/Django integrations offer
`delay_on_commit()` equivalents. Neither makes DB commit + broker publish
atomic: if publish fails after commit, the task is lost. When loss is
unacceptable, write an outbox row in the same transaction and let a
separate publisher drain it to the broker, marking rows sent.

## Testing on-commit behaviour

Django `TestCase` wraps tests in a rolled-back transaction, so on-commit
callbacks never fire naturally — a test can pass while nothing is queued.
Capture and execute callbacks explicitly (`captureOnCommitCallbacks` in
TestCase, the equivalent pytest-django fixture), asserting the task is
*not* called before commit and *is* called after. Reserve real-commit
tests (`TransactionTestCase` / `transaction=True`) for the true worker
boundary; they truncate tables and are much slower.
