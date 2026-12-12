---
name: benchmark-methodology
description: Score a shortlisted competitor set on nine weighted, evidence-anchored dimensions and plot rivals on the client's two-pole strategic tension, producing comparable profile cards. Use for competitor benchmarking, comparison matrices, or grading rival positioning after the set is scoped and before the final report is assembled.
---

# Benchmark Methodology

Turn a scoped competitor list into scores another analyst could reproduce from the same evidence. The deliverable is one profile card per rival plus a tension plot — not a league table with a single winner.

## Inputs you must have first

Do not start scoring until these exist; if one is missing, get it or state the assumption in the card header:

- A tiered set (Direct / Adjacent / Aspirational) — see `competitive-platform-analysis`.
- The client's positioning brief: differentiator, intended balance of emphases, and the **strategic tension** — two qualities the client wants to hold at once (for example, memorable *and* hireable). Dimension 9 is that tension.
- A source list per competitor (site, cases, reviews, social/professional presence, portfolio).

## The nine dimensions

Weights tell you where synthesis should lean; they are **not** ingredients for a blended total.

| # | Dimension | Weight | What earns a high score |
|---|-----------|-------:|-------------------------|
| 1 | Positioning clarity | 18% | A sharp, ownable claim a buyer can repeat |
| 2 | Verbal distinctiveness | 15% | Copy with a recognisable register, not category filler |
| 3 | Visual identity & site craft | 15% | A visual system that itself proves competence |
| 4 | Offer packaging | 12% | Named, legible engagements instead of "services" soup |
| 5 | Evidence & credibility | 12% | Named clients and quantified, checkable outcomes |
| 6 | Enterprise readiness | 10% | Process, scale, and logos that de-risk a large buy |
| 7 | Thought leadership | 8% | An owned point of view, depth over posting volume |
| 8 | Pricing transparency | 5% | Engagement model a buyer can budget against |
| 9 | Strategic tension | 5% flag | **Both poles scored separately, never averaged** |

## Anchoring 1–5

Use the same level meanings everywhere, then write dimension-specific anchors before scoring anyone:

- **1** absent or generic · **2** attempted but inconsistent/derivative · **3** competent table stakes · **4** clearly above peers, citable by a buyer · **5** category-defining and hard to copy.

For dimension 9, define 1/3/5 for each pole from the brief. Example for memorability × credibility: memorability 1 = forgotten instantly, 3 = recognised in context, 5 = talked about unprompted; credibility 1 = feels risky, 3 = safe but dull, 5 = the obvious safe choice. Plot every rival; **who already sits in the client's target quadrant is the headline finding.**

## Evidence workflow (cheapest signal first)

1. Rival's own site — positioning, voice, packaging, pricing posture, named clients. Capture homepage + one case study.
2. Case studies — separate *asserted* ("we transformed X") from *proven* (metric, named client, verifiable artefact). Only proven evidence supports 4–5 on dimension 5.
3. Review directories — corroborate clients, deal size, engagement model.
4. Professional/social presence — team size, founder narrative, content cadence.
5. Portfolio/craft platforms native to the niche — craft register.
6. Newsletters, talks, writing — thought-leadership depth.

Record, per dimension: score, one-line justification, source link or screenshot. **No source, no score** — mark it `unscored: evidence gap` instead of guessing.

## Bias controls

- **No composite.** A weighted average hides exactly the asymmetry the client must act on.
- **Taste is not evidence.** Score craft and commercial credibility independently; a plain site may be winning the biggest clients.
- **Flash ≠ depth.** Award-show work needs directory/client corroboration before it lifts credibility.
- **Quiet operators count.** Note strong-but-unmarketed rivals found via reviews; visibility is not the market.
- **Calibrate last.** Lay all cards side by side and check a 4 means the same thing everywhere; fix outliers before delivery.

## Profile card format

```markdown
## <Competitor> — <Tier>
- One-liner (their words): …
- Model / size / geography / engagement: …
- Notable clients: … (tag each proven | asserted)

| Dimension | 1–5 | Justification | Source |
|---|---|---|---|
| Positioning clarity | | | |
| … (all eight) | | | |

Tension: <Pole A> n/5 — why · <Pole B> n/5 — why · Quadrant: …
Read for client: learn from … · exploit … · threat …
```

## Verification gate

Before handing cards to `competitive-report-structure`, confirm: every score has a source; tension poles are separate; no total column exists; asserted claims are tagged; calibration pass done; target-quadrant occupants named explicitly.

## Pitfalls

Scoring an unscoped list; adapting anchors mid-set to flatter a favourite; letting one dazzling case study lift five dimensions; averaging the tension poles (destroys the insight); treating site copy as fact.

## Deep-dive reference

See [`references/scoring-rubrics-and-calibration.md`](references/scoring-rubrics-and-calibration.md) for weighted dimensions, 1–5 and tension-pole rubrics, evidence order, bias controls, calibration drill, profile-card template.
