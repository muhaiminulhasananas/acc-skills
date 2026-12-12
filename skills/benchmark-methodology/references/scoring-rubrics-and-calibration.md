# Scoring rubrics, evidence order, and calibration

Companion to the main skill. The point of the exercise is comparability: the
same evidence must earn the same number no matter which competitor it belongs
to. Scores feed profile cards, which the report-structure skill assembles.

## Preconditions

- A scoped, tiered competitor set already exists (platform-analysis step).
  Scoring an unscoped list wastes effort on irrelevant rivals.
- The client's positioning brief is established: strategic tension (the paired
  axes defining target white-space; dimension 9 is always this tension, both
  poles reported separately, never averaged), differentiator (the moat, which
  decides which dimensions matter most), and brand balance (the intended mix
  of emphases that recommendations must not silently break).

## Why the dimensions are weighted this way

The client competes on a specific tension held across two poles, not on
service breadth, so weights reflect that moat. Weights guide synthesis
emphasis only; they never collapse into one blended score, because a weighted
average hides the asymmetry that is the actual finding.

| # | Dimension | Weight | What earns a high score |
|---|---|---|---|
| 1 | Positioning clarity & distinctiveness | 18% | Sharp, ownable, instantly legible position vs generic |
| 2 | Brand voice / verbal distinctiveness | 15% | Ownable register vs interchangeable agency-speak |
| 3 | Visual identity & site craft | 15% | Owned visual system; site itself as proof of craft |
| 4 | Service offer & packaging | 12% | Productized, legible offers (named sprints/audits) vs vague |
| 5 | Evidence & credibility | 12% | Named clients, quantified outcomes, deep case studies |
| 6 | Enterprise-readiness / commercial maturity | 10% | Signals of landing/holding SaaS, fintech, B2B, enterprise work: process, logos, scale, contracts |
| 7 | Thought leadership / content presence | 8% | Owned point of view — writing, talks, newsletters, frameworks; depth over volume |
| 8 | Pricing transparency & engagement model | 5% | Legible pricing/engagement: productized vs bespoke vs opaque |
| 9 | Client's strategic tension | 5% as a flag | Both poles scored 1–5 and plotted; gap is the insight |

Weights sum to 100%. Dimension 9's small weight is deliberate: it is a flag
and a plot, not another ingredient in an average. The single most important
finding is who else already occupies the client's target quadrant.

## The 1–5 rubric (dimensions 1–8)

Anchor every score to observable evidence. Adapt the specifics per dimension
but keep level meanings constant across the set; applying generic anchors
without calibrating them to the dimension and competitor set is an
anti-pattern, as is scoring with no evidence at all.

- **1 — Absent/generic.** No discernible position or craft; template-like; an
  active liability.
- **2 — Below par.** Some intent, but inconsistent, derivative, or
  unconvincing; would not survive a side-by-side.
- **3 — Competent/table-stakes.** Solid and professional, unremarkable;
  ownable by nobody.
- **4 — Strong/distinctive.** Clearly above peers; a buyer would notice and
  cite it.
- **5 — Category-defining.** Best-in-class, ownable, hard to imitate; sets
  the bar others react to.

### Tension poles (dimension 9)

Read axis labels and their 1/3/5 anchors from the positioning brief. Worked
example for a memorability × credibility tension: Memorability 1 = forgotten
instantly, 3 = recognizable in context, 5 = unforgettable and distinctively
owned. Credibility 1 = feels risky/amateur, 3 = safe and competent but
unexciting, 5 = enterprise-trusted obvious safe choice. Plot every competitor
on the 2×2; record quadrant as high/high, high-1/low-2, low-1/high-2, or
low/low. Averaging the poles destroys the insight — a 5/1 rival and a 3/3
rival demand opposite responses.

## Evidence collection, cheapest signal first

Work each competitor in this order:

1. **Own site** — positioning, voice, offer packaging, pricing posture, named
   clients, manifesto/POV. Screenshot homepage plus one case study.
2. **Case studies/work** — evidence depth and quantified outcomes. Separate
   *asserted* ("we delivered X") from *proven* (metrics, named, verifiable).
3. **Review directories** (e.g. Clutch or the niche equivalent) — corroborate
   clients, project size, engagement model; feeds credibility and
   enterprise-readiness.
4. **LinkedIn** — team size/model, founder narrative, content cadence; feeds
   thought leadership and model.
5. **Portfolio/craft platforms** native to the niche (design boards, showreels,
   published samples) — craft register.
6. **Content channels** — newsletter/talks/writing for thought-leadership depth.

Per dimension record three things: score, one-line justification, and the
source link or screenshot that earned it. No score without evidence; a score
without a source is an opinion, not a benchmark.

## Bias controls

- **No composite.** Dimension scores and the tension plot are reported
  separately, always.
- **Asserted vs proven.** Downgrade credibility/evidence for uncorroborated
  self-reported claims; site copy is marketing, not fact.
- **Aesthetic affinity.** Reviewers over-score studios whose taste they share
  and under-score commercial strength. Score craft and credibility
  independently; a "boring" site may be winning bigger clients.
- **Recency/flashiness.** Award-winning showpieces dazzle but may lack
  commercial depth; verify via directories and clients before scoring
  credibility up.
- **Survivorship.** Visible, well-marketed studios are not the whole market;
  note strong-but-quiet operators found through directories/reviews.
- **Calibrate across the set.** Before finalizing, re-read all scores
  side-by-side; a 4 must mean the same thing for everyone. Adjust outliers.

Calibration drill: sort competitors by each dimension; for adjacent pairs ask
"what evidence separates these two numbers?" If you cannot name it, the scores
are noise — merge or re-evidence them. Repeat for the tension poles.

## Profile card (the atomic output)

One card per competitor, uniform shape so the report can assemble them:

```markdown
## <Competitor name>
- Profile / Tier: <stance · specialization · size band> / <Direct|Adjacent|Aspirational>
- One-liner: <their positioning, in their words>
- Model / size / geography: <solo|micro|boutique> · <region> · <pricing/engagement model>
- Notable clients / evidence: <named, tagged proven or asserted>

### Dimension scores
| Dimension | Score (1–5) | Justification (1 line) | Source |
|---|---|---|---|
| Positioning clarity & distinctiveness | | | |
| Brand voice / verbal distinctiveness | | | |
| Visual identity & site craft | | | |
| Service offer & packaging | | | |
| Evidence & credibility | | | |
| Enterprise-readiness / commercial maturity | | | |
| Thought leadership / content presence | | | |
| Pricing transparency & engagement model | | | |

### Tension plot
- <Axis 1>: <1–5> — <why>
- <Axis 2>: <1–5> — <why>
- Quadrant: <high/high | high-1/low-2 | low-1/high-2 | low/low>

### Read for [client]
- Strength to learn from: <…>
- Weakness to exploit / white-space it exposes: <…>
- Threat to [client]: <…>
```

Hand the completed cards plus the tension plot to the report-structure skill.

## Worked scoring fragment

Rival site headline: "We help fintechs look trustworthy." Named clients: two
logos, no metrics; Clutch profile shows three reviews, mid-size projects.
Positioning 4 (sharp niche claim, instantly legible; source: homepage
screenshot). Evidence 2 (asserted outcomes, nothing quantified; source: case
study page). Enterprise-readiness 3 (real fintech clients per directory, no
process/contracts visible). Tension: memorability 2, credibility 4 →
low-1/high-2 quadrant. Note how evidence and positioning diverge — that
asymmetry is exactly what a composite would erase.

## Verification gate

- [ ] Set was scoped/tiered before scoring; brief (tension, differentiator,
      balance) on record
- [ ] Every score has justification + source; asserted/proven tagged
- [ ] Poles separate, plotted, target-quadrant occupants named
- [ ] No composite score anywhere, including in prose summaries
- [ ] Side-by-side calibration pass done; outliers adjusted
- [ ] Quiet-but-strong operators considered, not just visible ones
