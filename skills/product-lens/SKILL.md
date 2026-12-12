---
name: product-lens
description: Pressure-test whether and what to build before engineering starts — a product diagnostic ending in a go/no-go brief, a founder review of product-market-fit signals, a user-journey/time-to-value audit, and ICE feature prioritization. Use when validating an idea, choosing between features, sanity-checking a launch, or turning a vague idea into a brief. For implementation-ready specs, hand off to product-capability.
---

# Product Lens

Diagnosis before prescription. This skill answers "should this exist, for
whom, and what's the smallest proof?" — it deliberately does not write
implementation specs. A "yes, build" verdict hands off to
product-capability; it is not a licence to keep workshopping.

## Mode 1 — Product diagnostic

Interrogate the idea until it either sharpens or collapses:

1. Who exactly is this for? A named kind of person in a named situation,
   not "developers" or "small businesses".
2. What's the pain — how often, how costly, and what do they do today
   instead? The current workaround is the real competitor.
3. Why now? What changed (technology, regulation, behaviour, cost) that
   makes this possible or necessary today rather than two years ago?
4. What's the 10-star version if constraints vanished? (Reveals the actual
   ambition hiding inside the modest pitch.)
5. What's the smallest thing that would prove or kill the thesis?
6. What's the anti-goal — explicitly not building, even if asked?
7. What metric, observed by when, says it's working? Numbers, not vibes.

Output: a short brief (`PRODUCT-BRIEF.md` or equivalent) with answers,
riskiest assumptions, and a go / no-go / go-smaller recommendation with
the reasoning exposed. A no-go with clear reasoning is a success.

## Mode 2 — Founder review

Read the repo as evidence, not the pitch: README, recent commits, pricing/
billing code, onboarding flow. Infer what the product is actually becoming,
then score product-market-fit signals 0–10 with justification: usage
trajectory, retention hints (returning users/contributors), revenue
signals, and moat (what's genuinely hard to copy). Name the one change
that could 10x it, and the work that looks busy but doesn't matter.
Flag gaps between claimed and shipped reality plainly.

## Mode 3 — User journey audit

Become a new user: install/sign up cold, time every step to first value,
log each friction point (confusion, error, missing doc, forced detour).
Compare against the obvious alternative's onboarding. Report time-to-value,
the top three friction fixes ranked by impact/effort, and any step where a
reasonable user would quit. Verify findings in the real product where
possible rather than auditing screenshots.

## Mode 4 — Feature prioritization

When candidates exceed capacity: list them, score Impact × Confidence ÷
Effort (1–5 each), rank, then apply real constraints — runway, team size,
dependencies, contractual commitments — which can legitimately override
the raw score. Output a prioritized roadmap where every item has a
one-line rationale and every rejected item has a reason it lost. Scores
are a discussion tool, not an oracle: if confidence is invented, say so
and shrink the bet instead.

## Pitfalls

- Answering the diagnostic questions on the user's behalf with generic
  filler; unanswered questions stay visible as risks.
- Scoring PMF from the roadmap instead of shipped evidence.
- ICE scores laundering a decision already made.
- Ending without a next step: every mode ends in a decision, a fix list,
  or a handoff.

## Verification gate

- [ ] Audience and pain are specific enough to be wrong.
- [ ] Recommendation (go/no-go/priorities/fixes) follows from stated
      evidence, with riskiest assumption named.
- [ ] Success metric and anti-goal recorded; next step has an owner.
