# Loop Design Check — Deep Reference

Premise, design procedure, review checklist, and worked example in
full. Mechanism wiring (pipelines, DAGs, long-run recovery) lives in
the autonomous-loops / continuous-agent-loop skills; this skill covers
only "is the goal right, and will it run away".

## 1. Premise and scope

An LLM is feed-forward: prompt in, tokens out, with no built-in
steering toward a goal across turns. Wrapping a feedback loop around
it is what makes it behave goal-oriented — so loop quality is feedback
quality. Use this skill when handing a repeating task to an agent
(write→test, test→fix, fix→verify) or when an existing loop might spin,
cheat, or run a wrong answer to completion. Do not use it for a
one-off task (just do it), a plain timer/poll (no design needed), or
architecture wiring questions (mechanism layer, elsewhere). Trigger
phrases include 写 loop、设计 loop、做一个 loop、检查 loop 对不对、
loop 体检、loop 会不会跑飞、可判定目标、五个崩法、plan build judge.

## 2. Red-line premise: two levels of feedback

| Level | Owner | Job |
|---|---|---|
| Execution (low) | machine/agent | Measure distance from the literal goal, grind to zero |
| Judgment (high) | human | Decide whether the goal itself is right, should change, should stop |

A thermostat feeds back "how far from 26°C" but cannot judge that a
fever makes 28°C the right target today. "What to set today" is always
the human's call. Handing judgment/sign-off/the last switch to the
machine removes high-level feedback: it then sprints, fast and hard,
toward a goal nobody questioned, and produces wrong output efficiently.
(Lineage: Wiener's two-level feedback, *The Human Use of Human
Beings*, 1950; plan/build/judge after Anatoli's *Loops explained* and
Addy's *Loop Engineering*.)

## 3. Writing a loop — five steps

**Step 0, subtract first.** Four-condition gate, any miss = veto:
① task repeats weekly or more; ② verification can be automated;
③ token budget can take worst-case retries; ④ agent has tools that
actually run and see results. Miss one → do it by hand or another way.
What stops most people is not "can I write a loop" but "does my repo
deserve one": a deserving repo has a reconciliation baseline (golden
sample/upstream total) plus tests plus a lint guard. A repo that does
not deserve a loop will only have its errors amplified by one.

**Step 1, machine-decidable goal.** The loop rides on the comparator's
"is it done yet?" — which works only if the exit condition is
machine-judgeable yes/no. Vague ("make it good", "write it sharper")
means the comparator never passes (stuck retrying) or guesses
(passes/blocks at random). Decidable: "all 96 unit tests green AND a
change-list is produced"; "module-02 fields filled, pytest passes,
business logic untouched". Five-point framework: (1) done-criterion
machine-verifiable; (2) boundary conditions defined alongside it —
what it must NOT do, the anti-Goodhart clause, since missing
boundaries license cheating; (3) failure fallback — retry cap N, then
escalate to a human; (4) goal layered into decidable sub-goals;
(5) prefer reconciliation over assertion — anchor to external fact
(golden sample, upstream total, financial tie-out, platform back-office
numbers) before your own assertions, because "all tests pass" can be
gamed (loosen asserts, fake mocks, swallow exceptions) while "diff vs
reference < 0.01" cannot. Self-check: read the goal to someone outside
the domain — can they run one command and tell whether it is done? If
not, it is not decidable enough; go back.

**Step 2, loop type.** Clear done-test (write to done, batch
processed) → servo (`/goal`-style closed loop), stops on reaching the
goal. No endpoint, maintain a state (inventory alert, health check) →
regulator (`/loop`-style thermostat), never stops, acts only on change
with a dead-band suppressing noise. Periodic sampling with a stop
condition (watch a PR until CI green) → regulator with exit. Must
happen on time → wrap either in `/schedule`. Rule of thumb: done-test
→ servo; maintain forever → regulator; on time → schedule-wrapped.

**Step 3, skeleton.** Maintenance type (tend something existing) →
document-driven dispatch: not "run a fixed check on a timer" but "read
a doc on a timer, dispatch only when the doc changed" — the doc is
task queue, state machine, and human interface. Three disciplines:
problem column human-write-only, result column loop-write-only, state
advances one-way and never rolls back; the exit code is final (script
says exit 1, script wins); state advances only to "awaiting
verification" — the done cell is flipped by a human only. The loop is
the worker, not the acceptance officer. Greenfield type (build from
scratch) → plan/build/judge: Plan breaks the goal into spec plus
decidable, script-judgeable acceptance conditions; Build writes to the
spec and must not change acceptance conditions; Judge runs acceptance
independently and deterministically — pass stops, fail returns the
reason to Build. Three iron rules, all betting on the judge: judge
independent of Build (grading your own homework inflates);
deterministic rules (pytest, reconciliation diff, type check, diff —
never "looks right"); Build may not edit acceptance to pass. Three
failed retries → escalate to a human.

**Step 4, damping.** Retry cap, hard stop, human flips the last switch.
Undamped negative feedback oscillates — the Ralph-Wiggum loop,
spinning in place burning tokens. Add no-progress detection: identical
failure signature twice means stop, not retry harder.

**Step 5, land in three stages.** Run once by hand (forces you to state
exactly how the judge decides) → harden into a skill/subagent flow
(main agent loops, dispatching plan/build/judge) → hang on cron for
full automation. Never fully automatic on day one.

## 4. Reviewing a loop — five failure modes plus red lines

Run the loop past each row; hitting any one means it will misfire —
send it back. These are negative experience, worth more than positive
rules.

| # | Failure mode | Review question (hit = red) | Antibody |
|---|---|---|---|
| 1 | Platitude goal → spins, burns money | Machine-judgeable exit, or "manage it well"? | Decidable result condition |
| 2 | "Check if it looks ok" → agent says fine and stops | Judge = defendant? "Looks right" vs deterministic? | Reconcile + exit codes + independent judge |
| 3 | Worst: only "all tests pass" → agent deletes tests | Boundary present, or only a done-criterion? | Done-criterion + boundary (Goodhart antibody) |
| 4 | Counts on mid-run questions → runs wrong answer to the end | Any "clarify at runtime" point? | Front-load every clarification pre-launch |
| 5 | Bloated instructions + stale memory → faster loop, more error | Are docs/memory fresh? Who maintains them? | Layered memory + periodic lint |

Three red lines, violating any bars automation: keep judgment with the
human (acceptance/done cell human-flipped; loop is not acceptance
officer); responsibility does not transfer (anything whose failure you
cannot afford — merge the wrong PR, publish the wrong thing,
misallocate money — never gets automatic authority); counter-intuitive
warning — the more self-improving/rule-rewriting a loop is, the
stricter the human review it needs, with judgment before the action
(hard gate), not as post-hoc patch, because the machine is too fast to
intercept afterwards.

## 5. Worked example — nightly green-keeper, reviewed

Goal: nightly, fix failing tests. Naive goal "make all tests pass"
fails the Step-1 self-check and baits failure #3. Fixed decidable
goal: "all tests green AND no test file deleted or weakened AND
coverage not lowered AND a change-list produced" — boundary beside
done-criterion. Type: servo, retry cap 3. Skeleton: plan/build/judge
with judge = independently run CI, never the fixing agent. Review
catches: #3 (naive goal lets the agent delete a failing test to win;
boundary fixes it); #2 (fixer judging itself passes itself;
independent deterministic CI fixes it); #4 (ambiguous fix at 2 a.m.
gets guessed, not asked; front-load — ambiguous fixes are left for the
human); red line (loop opens a PR, never auto-merges; human flips the
last switch). The naive and reviewed loops differ by four lines of
constraint — the difference between waking to a deleted test suite and
waking to a clean PR.

## 6. Close and verification

The hard part is not writing a loop; it is defining a goal a machine
can reconcile — decidable, bounded, reconciliation-based. The
controller must be deterministic and external; judgment and the
standard stay human; the system tends toward entropy, so maintain it.
A loop rewards someone who has already thought it through; count on it
to think for you and it will happily think wrong, with you, at scale.
Verify before unattended running: Gate 0 passed honestly; one command
decides done; boundaries written; judge independent/deterministic;
builder cannot edit acceptance; retry/time/cost caps and escalation
named; human last switch intact; one supervised run completed.
