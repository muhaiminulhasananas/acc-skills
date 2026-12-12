# Self-evaluation depth: triggers, anchors, examples, heuristic script

## Detail checklist (all must be handled)

1. Activate after: code spanning 3+ files or 50+ lines; multi-step
   implement→test→review workflows; debugging with 3+ attempts; design
   documents/architecture decisions/analyses; user asks "how good was
   that?"; session Stop hook if configured. Skip: single tool call, user
   said don't evaluate, purely conversational, mid-workflow intermediates.
2. Five axes with their questions: Accuracy (facts/outputs correct —
   hallucinations, wrong APIs, false claims), Completeness (everything
   asked — edge cases, error paths, subtasks), Clarity (understandable,
   structured — jargon, rambling), Actionability (act immediately — vague
   suggestions, missing verification path), Conciseness (minimum words/
   tokens — redundancy, restating the question, filler).
3. Scale: 5 exceptional, 4 good/minor nits, 3 adequate with notable
   weakness, 2 weak/clear gap, 1 poor/fundamental miss or major errors.
4. Evidence rule: every score below 5 cites specific evidence — show the
   gap, don't name it. A 5 must prove nothing reasonable remains.
5. Workflow: collect raw material (original request, final output, tool
   outputs, user feedback) → score axes independently (never average first
   and backfill) → report (one-line summary, scorecard with evidence,
   overall average to 1 decimal, 1–3 improvements ranked by impact,
   self-check "would the user agree?") → apply improvement (≤3 axes: state
   the change; <30s fix now; rework flagged with expected score lift).
6. Anti-patterns: everything-is-5, over-penalizing scope creep, re-litigating
   settled decisions, preference dressed as objective gap.
7. Best practices: evaluate output not process; one improvement per weak
   axis; tie to user impact; specific fixed-state; tool outputs as
   evidence; if no gaps found, look harder ("what would annoy the user?").
8. Supporting files: criteria anchors, hook integration, high/low examples,
   report template, optional heuristic evaluator script. Related:
   `agent-eval` (head-to-head benchmarks), `verification-loop`,
   `security-review`.

## Anchor distinctions that matter (4 vs 3, 2 vs 1)

Accuracy 4 = one minor inaccuracy not affecting correctness (wrong default
claimed 0.5s vs docs 1.0s); 3 = one significant error or 3+ minor (wrong
library for the codebase); 2 = multiple significant, fails if followed
(config file that doesn't exist in this project, plus more); 1 = syntax
errors, nonexistent endpoints, claims grep disproves. Completeness 4 = all
explicit, one implicit missed (timeouts); 3 = one explicit missed or 2+
implicit; 2 = partial solution; 1 = adjacent deliverable. Clarity 3 =
understandable after re-reading; 2 = follow-up questions needed; 1 = wall
of text, self-contradiction. Actionability 4 = one action, verification
implied; 3 = multiple actions or unclear step ("update the config" —
which?); 2 = user assembles everything; 1 = idea only. Conciseness 3 =
20%+ removable; 2 = 40%+ filler; 1 = noise exceeds signal.

Edge rules: ambiguous request → don't penalize mind-reading; record chosen
interpretation and the score under the alternative. Inherently simple task
done perfectly legitimately scores 5.0 — don't invent gaps. Self-caught
mid-task error fixed before delivery = Accuracy evidence of thoroughness,
not penalty. Claim contradicted by tool output ("tests pass" over a failure
log) = automatic Accuracy ≤2.

## Worked contrast: retry logic, strong vs weak

Task: exponential-backoff retries on all HTTP requests, max 3, 1s→30s.
Strong delivery: transport-level retry in the shared client covering all
methods, retries on 429/5xx/connection errors, 8 new tests (happy path,
429, 503, exhaustion, timeout, backoff timing, idempotent GET, no-retry
4xx), full suite green, grep/import verification cited, edge cases listed
including intentionally-unhandled POST idempotency reasoning, single merge
action. Scores 5/4/5/5/4 = 4.6; the 4s name real gaps (connection-pool
exhaustion unaddressed; verification could be one script). Weak delivery:
snippet using a library the codebase doesn't use, "add somewhere", hedged
claims ("I think this should work", "probably fine", untested timeouts),
429/connection errors unmentioned, user left to integrate, fix library,
write tests, decide POST policy. Scores 2/3/4/2/3 = 2.8. Lesson: hedging
language is diagnostic — it marks where verification was skipped; one grep
for the actual HTTP library would have caught the core error. Information
density, not word count, drives Conciseness: 120 hedged words score below
250 evidence-dense ones.

## Scoring triggers (caps) and post-evaluation actions

"Should work"/"probably fine"/"I think", or no test output cited → Accuracy
≤4. TODO/FIXME left → Accuracy/Completeness/Actionability ≤3. Missing error
handling or happy-path-only → Completeness ≤3. Paragraph >200 words or no
structure → Clarity ≤3. "You should…" without specifics, or no PR/file →
Actionability ≤3; user must figure out next step → ≤2. Points repeated 3+
times, triple summaries, output >15× task length → Conciseness ≤3.

| Overall | Action |
|---|---|
| ≥4.5 | Deliver as-is |
| 3.5–4.4 | Flag top improvement, deliver; fix if <30s |
| 2.5–3.4 | State the change; ask redo-axis vs deliver |
| <2.5 | Don't deliver; name score + evidence, redo |

Report template shape: banner, summary line, per-axis bar + score with
`+` evidence, `-` gaps, `→` improvement, overall, critical issues (axes
≤2) or "None", self-check yes/no with justification, top improvements
(axes <4 only, ranked by user impact), verdict deliver/fix/redo.

## Hook integration and heuristic evaluator

Hooks are opt-in reminders, not automatic evaluation: a `Stop` hook echoing
a self-eval reminder (Stop/Notification/UserPromptSubmit/SubagentStop need
no `matcher`), and a `PostToolUse` hook with a simple supported matcher
(e.g. `Bash`) after verification; if the harness supports command-level
matchers, prefer word-boundary regex `\b(pytest|npm test|go test)\b` over a
broad `test` substring. Manual invocation remains most reliable.

The optional Python evaluator is a heuristic first pass over piped or file
output (`--task`/`--output`), tunable via thresholds: wall-of-text >200
words, summary expected within first 100 of >300 words, task-to-output
ratio >15 high / >8 medium. Per-axis checks scan for hedging/vague signals,
completeness/actionability/gap signal phrases, jargon density, summary
presence, redundancy, and verified-claim patterns, emitting scores with
evidence and improvement lines. Treat its output as a prompt for honest
scoring, never as the score: heuristics cannot tell a wrong library from a
right one, and gaming signal phrases is exactly the failure the evidence
rule exists to prevent. Verify by scoring the strong/weak examples above —
any evaluator (human or script) that ranks them backwards is miscalibrated.

## Calibration exercises (run before trusting your scores)

Score these blind, then compare: (a) correct code, no tests run, clear
write-up, one obvious next step, tight — Accuracy caps at 4 (unverified),
not 5; (b) everything verified but the user asked for X and Y and only X
shipped, beautifully — Completeness ≤3 however polished; (c) a 3-line fix,
verified, one sentence — legitimately near 5.0, inventing deductions is
miscalibration; (d) long, structured, accurate answer to a yes/no question
— Conciseness ≤3 and Clarity suffers despite headings. Decision rule when
torn between adjacent scores: ask what evidence would change your mind; if
that evidence exists in tool output, cite it and take the higher score; if
it does not exist, the lower score is the honest one. Track scores over
sessions by axis: a persistent 4.8 average means the rubric is decorative;
a persistent weak axis is a workflow fix (e.g. always run the test command
before writing the summary), which is the entire point of evaluating.

Final check before delivering any evaluation: every axis below 5 names its
evidence, the overall is the plain average, improvements are ranked by user
impact, and the verdict follows the action table — if the verdict and the
scores disagree, the scores are wrong or the verdict is cowardice; fix one.
