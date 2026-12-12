# Rubrics, Batch Sampling, Metrics, and Cost

## Core rubric criteria (objective pass/fail each)

| Criterion | Pass condition | Typical failure signal |
|---|---|---|
| Factual accuracy | Every claim traceable to source material or recomputed | Invented statistics, wrong version numbers, nonexistent APIs |
| Hallucination-free | No fabricated entities, quotes, URLs, references | Dead links, attributed quotes with no source |
| Completeness | Every spec requirement addressed, edge cases handled | Missing sections, skipped requirements |
| Compliance | All project/regulatory constraints satisfied | Banned terms, tone violations, missing disclosures |
| Internal consistency | No self-contradiction anywhere | Section A says X, section B says not-X |
| Technical correctness | Code compiles/runs; algorithms sound; complexity claims true | Syntax errors, logic bugs, false Big-O claims |

A criterion without an objective pass condition is decoration. Rewrite
"high quality" into checkable statements before spawning reviewers.

## Domain rubric extensions

- **Content/marketing:** brand-voice adherence; SEO requirements (keyword use,
  meta tags, structure); no competitor trademark misuse; call-to-action present
  and correctly linked; claims substantiated.
- **Code:** type safety (no `any` leaks, null handling); error-handling
  coverage on new paths; no secrets in code; input validation and injection
  prevention; tests for new behaviour; no ignored error returns.
- **Compliance-sensitive (legal/financial/regulated):** no outcome guarantees
  or unsubstantiated claims; required disclaimers present verbatim;
  approved terminology only; jurisdiction-appropriate language; no advice
  beyond the permitted scope.
- **Data/analysis:** denominators stated; time windows explicit; joins checked
  for fan-out; rounding consistent; charts match tables.

## Structured reviewer output

Require a typed verdict, not prose. Minimum shape:

```json
{
  "verdict": "PASS | FAIL",
  "checks": [{"criterion": "...", "result": "PASS|FAIL", "detail": "evidence"}],
  "critical_issues": ["blockers that must be fixed"],
  "suggestions": ["non-blocking improvements"]
}
```

The reviewer prompt must state: you have not seen any other review; evaluate
each criterion separately; cite the exact problem for every FAIL; your job is
to find problems, not to approve. Suggestions never block shipping; critical
issues always do.

## Batch sampling for high volume

Full dual review of 100+ items is usually cost-prohibitive. Stratified
sampling catches systemic defects:

1. Sample 10–15% of the batch, minimum 5 items, stratified by risk/type so a
   rare-but-dangerous category is represented; always include every
   individually high-risk item regardless of sampling.
2. Run the full method on the sample.
3. Classify failures by type (hallucination, compliance, completeness, …).
4. A failure class that looks systemic triggers a targeted fix across the
   whole batch, not just the sampled item.
5. Re-sample (fresh items where possible) and re-verify; repeat until a clean
   sample passes. A clean sample ships the batch; it does not prove every
   item is clean, and the report should say so.

## Metrics worth tracking

- **First-pass rate:** share passing on round 1; healthy generators trend
  above ~70%. A falling rate means generation quality or the rubric changed.
- **Mean iterations to convergence:** target under ~1.5 rounds.
- **Issue taxonomy:** distribution across failure classes; drives prompt and
  rubric fixes upstream.
- **Reviewer agreement:** share of issues flagged by both vs. only one. Low
  agreement usually means the rubric is ambiguous, not that reviewers are bad.
- **Escape rate:** post-ship defects the method should have caught; target 0,
  and every escape becomes a new rubric criterion or a sharper pass condition.

Feed results into eval tracking (pass@k over time) and into learned
instincts: a criterion that fails repeatedly should change how the generator
is prompted, not just how output is reviewed.

## Cost model

Roughly 2–3× the token cost of generation alone per verification cycle:
generation + 2 × review tokens × average rounds. Batch sampling cuts this to
about 15–20% of full verification while catching the large majority of
systemic issues. Compare against the cost of not verifying: reputation
damage, correction effort, trust erosion. Set a budget cap per cycle; hitting
it escalates rather than silently downgrading to single review.

## Integration order with neighbouring checks

- Deterministic verification (build, lint, tests) runs **first**; this method
  is for semantic checks machines cannot settle. Never spend dual review on
  output that does not compile.
- Run before context compaction/summarisation so review context is not lost
  mid-verification.
- Findings feed eval harnesses and continuous-learning loops.

## Failure-mode mitigations (expanded)

| Failure mode | Symptom | Mitigation |
|---|---|---|
| Infinite loop | New issues every round | Hard cap (default 3 rounds), then human escalation with full trail |
| Rubber stamping | Everything passes first try | Adversarial framing; evidence required per criterion; audit a passed item by hand periodically |
| Subjective drift | Style preferences flagged as failures | Objective pass conditions only; move taste to suggestions |
| Fix regression | Fixing A breaks B | Fresh reviewers each round; fix instruction limited to flagged issues, no drive-by refactors |
| Shared blind spot | Both reviewers miss the same defect | Independence reduces, never eliminates; add a third reviewer or human spot-check for critical output; diversify reviewer model/prompt where possible |
| Cost explosion | Large output × many rounds | Batch sampling; budget caps; scope the rubric to blocking criteria |
| Anchoring | Round-2 reviewers defend round-1 verdicts | Fresh agents with no memory of prior rounds |
