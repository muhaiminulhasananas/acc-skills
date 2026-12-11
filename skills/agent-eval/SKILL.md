---
name: agent-eval
description: Compare coding agents, models, or agent configurations head-to-head on reproducible tasks from your own codebase, measuring pass rate, cost, wall-clock time, and run-to-run consistency. Use when choosing between agents or models, validating a prompt/tooling change, or replacing "it feels better" with measured evidence.
---

# Agent Eval: Measure, Don't Vibe

"Which coding agent is best?" has no universal answer — only an answer for
*your* tasks, *your* codebase, and *your* budget. This skill turns that
question into an experiment: fixed tasks, isolated runs, deterministic
judges, repeated trials, and a report that shows cost next to quality.

## Design the Task Set First

The eval is only as honest as its tasks.

- **Use real work.** Mine recent PRs, bug fixes, and features. A task the
  team actually did last month beats a synthetic puzzle.
- **Start small:** 3–5 tasks covering your common shapes (bug fix, feature,
  refactor, test-writing). Grow the set when results stop surprising you.
- **Pin the starting point.** Each task names a commit; the agent starts
  from exactly that tree every run.
- **Write the prompt like a ticket**, with the same information a human
  would get — no hidden hints, no solution leakage.
- **Define "done" before running anything.** If you can't state how success
  is judged, the task isn't ready.

```yaml
name: paginate-orders-endpoint
repo: .
commit: 9f31c2a            # starting tree, pinned
prompt: |
  GET /api/orders currently returns every order. Add cursor pagination
  (limit + cursor query params, next_cursor in the response) without
  breaking existing clients that pass no params.
judge:
  - run: pytest tests/test_orders_api.py -q     # must pass
  - run: npm run build                          # must pass
  - grep: "next_cursor" in src/orders/          # feature actually present
timeout_minutes: 20
```

## Judges: Deterministic First

Rank judge types by trustworthiness:

1. **Existing tests / build / typecheck** — objective, already maintained.
   At least one per task, non-negotiable.
2. **New hidden tests** written for the task — best for bug fixes (the test
   that failed before the fix).
3. **Pattern checks** (grep/AST) — prove a thing exists; weak alone, useful
   as a sanity floor.
4. **LLM-as-judge** — only for qualities tests can't see (readability, API
   ergonomics), with a written rubric, and never as the sole judge. It adds
   noise and its own bias; treat its scores as advisory.

A task whose judge passes on the *unmodified* starting commit is broken —
verify every judge fails (or is absent) before the agent runs.

## Run in Isolation

- Each run gets a fresh checkout/worktree at the pinned commit. Agents never
  share a working tree, and never see each other's attempts.
- Same prompt, same timeout, same tool permissions for every contender.
  Note any difference you couldn't equalize (e.g. one agent's built-in
  search) in the report — it's part of what you're buying, but say so.
- **Repeat each task at least 3 times per agent.** Agents are stochastic;
  one run is an anecdote. Consistency (3/3 vs 2/3 vs 1/3) is itself a result.
- Record per run: pass/fail per judge, wall-clock time, token/cost if the
  tool reports it, files touched, and the final diff for spot-checking.

Whether you drive this with a dedicated eval CLI, a shell loop over git
worktrees, or your CI, the mechanics matter less than the discipline:
pinned inputs, isolated runs, recorded outputs.

## Read the Results Like an Engineer

```
Task: paginate-orders-endpoint (3 runs each)
Agent        Pass   Median time   Median cost   Notes
agent-a      3/3    4m10s         $0.41         clean diffs, tests added
agent-b      2/3    2m55s         $0.18         1 run broke legacy clients
agent-c      3/3    9m40s         $1.12         passed, 3x the cost
```

- **Pass rate first, then cost per success** (total spend ÷ passes), then
  time. A 95% agent at 10× the price may lose to an 85% agent you can run
  twice.
- **Inspect diffs of passes.** Passing tests with a sprawling, unreviewable
  diff is a hidden cost; note diff size and whether tests were added or
  quietly weakened. An agent that edits the judge tests fails the eval,
  full stop.
- **Classify failures:** didn't understand, understood but buggy, ran out
  of time/turns, broke something else. The failure *shape* often decides
  the choice more than the rate.
- **Small samples, humble claims.** 3 tasks × 3 runs distinguishes gross
  differences, not 5% ones. Say what the data can't support.

## Keep the Eval Alive

- Version task definitions in the repo like test fixtures; review changes.
- Re-run the set when a model, prompt, or tool config changes — that's the
  regression check that catches silent degradation.
- Retire tasks every agent passes every time (they no longer discriminate);
  add tasks from new real work, especially tasks an agent recently botched.
- Beware teaching to the test: if prompts get tuned against this set, add
  fresh held-out tasks before trusting the numbers again.

## Verification Gate

Before presenting results, confirm: judges fail on the starting commit;
every contender ran the same tasks/prompts/timeouts; ≥3 runs each or the
shortfall is stated; cost and time reported beside pass rate; at least one
passing and one failing diff actually read by a human.

## Pitfalls

- Toy tasks ("write fizzbuzz") that rank agents on nothing you ship.
- One run per agent, winner declared.
- LLM judge as sole arbiter, grading its own family's output generously.
- Letting agents see the hidden tests, then praising their pass rate.
- Comparing a tuned setup against a rival's defaults without saying so.
- Reporting pass rate without cost — quality you can't afford isn't quality.
