---
name: scientific-thinking-scholar-evaluation
description: Evaluate scholarly work — papers, proposals, literature reviews, methods sections — against a repeatable rubric covering question, literature, methodology, evidence, analysis, interpretation, limitations, writing, and citations. Use for structured academic feedback or peer-review-style assessment.
---

# Scholar Evaluation

## Ground rules
Evaluate the work against its own stated aims and field standards, not against the paper you would have written. Separate **fatal flaws** (invalidate conclusions), **major issues** (weaken them), and **minor issues** (clarity/presentation). Every criticism cites a location (section, table, figure) and, where relevant, what would fix it. Praise what is genuinely strong with the same specificity.

## Rubric (score each: strong / adequate / weak, with evidence)
1. **Problem and question** — Is the question clear, important, and answerable as posed? Are aims/hypotheses stated before results?
2. **Literature and context** — Current, representative coverage; prior work characterized fairly; the gap claimed is real.
3. **Methodology** — Design fits the question; sample/population justified; measures valid and reliable; procedures reproducible from the text; ethics/approvals addressed where required.
4. **Data and evidence** — Data quality, missing-data handling, and whether evidence presented matches evidence promised.
5. **Analysis** — Methods appropriate to data and design; assumptions checked; uncertainty reported (intervals, not p-values alone); multiple comparisons handled; no undisclosed flexibility (HARKing, selective reporting signals).
6. **Results and interpretation** — Claims proportional to results; effect sizes interpreted practically; alternative explanations considered; no causal language from correlational designs.
7. **Limitations** — Honest, specific threats to validity (internal, external, construct) and their likely direction of bias.
8. **Writing and structure** — Logical flow, figures/tables that stand alone with captions, abstract matching the body.
9. **Citations** — Claims supported by cited sources; key prior work present; no citation padding or self-citation excess; references resolve.

## Review process
Read once for the argument, once against the rubric with notes, then verify load-bearing claims: recompute a headline number from tables, check two or three key citations actually support their sentences, confirm methods/results consistency (outcomes promised vs reported). Only then score.

## Output shape
Overall assessment in a paragraph (contribution, verdict, confidence); dimension scores with one-line justifications; critical issues first with locations and fixes; recommended revisions ordered by importance; evidence checks performed and any still needed.

## Pitfalls
- Reviewing the topic instead of the artifact; demanding a different study than the one proposed.
- Score inflation to be kind, or severity theater to sound rigorous — evidence anchors both.
- Flagging style preferences as methodological flaws.
- Missing the abstract/body mismatch and promised-vs-reported outcome switch — check both explicitly.

## Verification gate
- Each score traces to cited locations in the artifact.
- At least the headline result and key citations were independently checked, or their unchecked status is declared.
- Fatal/major/minor separation is explicit; authors can act on the list in order.


## Scope first: artifact type and evaluation mode

Name the artifact before scoring: empirical paper, theoretical paper,
technical report, systematic or narrative literature review, research
proposal, thesis/dissertation chapter, or conference abstract/short paper.
Then pick the mode: **comprehensive** (all dimensions), **targeted** (one or
two, e.g. method or citations), or **comparative** (several works ranked
against the same rubric). Scope decides what may fairly be penalised —
omitting a dimension outside the artifact's scope is not a flaw.

## Scoring scale

Score each applicable dimension 1–5, `N/A` where it does not apply:
5 excellent (clear, rigorous, publication-ready), 4 good (minor
improvements), 3 adequate (meaningful gaps, usable), 2 weak (substantial
revision), 1 poor (major validity/clarity problems). The number never
substitutes for concrete feedback, and citation count, venue, or author
reputation is not evidence of quality.

## Dimension checklists (ask, don't assume)

1. **Problem/question** — clear and specific? contribution meaningful? scope
   and assumptions explicit? question matches the claimed contribution?
2. **Literature/context** — relevant prior work covered? synthesised rather
   than listed? gaps accurately identified? recent and foundational sources
   balanced?
3. **Methodology** — method answers the question? design choices justified?
   variables/datasets/participants/materials described clearly? reproducible
   by another researcher? ethical/practical constraints acknowledged?
4. **Data/evidence** — sources credible and appropriate? sample/corpus
   adequate? inclusion, exclusion, preprocessing documented? missing data
   and bias risks discussed?
5. **Analysis** — statistical/qualitative/computational methods appropriate?
   baselines and controls fair? uncertainty, sensitivity, robustness checks
   where needed? alternative explanations considered?
6. **Results/interpretation** — presented clearly? claims within the
   evidence? figures/tables/metrics understandable? negative/null results
   handled honestly?
7. **Limitations/validity** — specific, not generic? internal, external,
   construct, and conclusion validity each addressed? speculation separated
   from demonstrated results?
8. **Writing/structure** — argument followable? sections organised around
   the research question? definitions/notation clear? tone precise?
9. **Citations** — cited papers support the claims attached? primary sources
   where possible? reviews labelled as reviews, preprints as preprints?
   metadata and links correct?

## Process and output template

Read abstract/introduction/figures/conclusion for the claimed contribution,
then methods/results for evidence quality, check the strongest claims
against their cited sources, score, separate critical blockers from revision
suggestions, and end with concrete next edits. Never accept a claim merely
because the abstract asserts it.

```markdown
# Scholar Evaluation: <artifact>
## Overall Assessment
- Overall score: <1-5 or N/A> · Confidence: <high|medium|low>
- Summary: <3-5 sentences>
## Dimension Scores
| Dimension | Score | Evidence | Revision priority |
| Problem and question / Literature and context / Methodology /
| Data and evidence / Analysis / Results and interpretation /
| Limitations / Writing and structure / Citations |
## Critical Issues
## Recommended Revisions
## Evidence Checks Needed
```

Worked calibration: a methods-strong paper whose abstract claims causality
from a correlational design scores Methodology 4, Results/interpretation 2,
with the causal sentence listed as a critical issue and a one-line rewrite
as the fix — the average must not launder the blocker.
