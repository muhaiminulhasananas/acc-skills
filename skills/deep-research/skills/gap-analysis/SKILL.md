---
name: gap-analysis
description: "Use when all angle-research agents have returned, before verification: read every angle's evidence together in one batch, score coverage per angle, find contradictions and coverage gaps, check the key numbers, and decide whether a small Wave 2 is needed. Use when a run needs a cross-angle review before any verdict. Do NOT use to search the web, resolve contradictions, or verify claims — this phase records gaps and verdicts only, and verification does the resolving."
---

# Gap Analysis (Deep Research, Phase 3)

Your job: look across the whole run at once and find what is missing or in conflict. You do no new web searching yourself and you resolve nothing — verification does that. You return a verdict and, only if a real gap exists, a Wave 2 plan.

## What you receive

All angle returns together, plus every per-angle evidence file under `~/workspace/research/<slug>/`. The orchestrator hands you the complete set — do not start until every angle has returned.

## Steps

### 1. Read all angle evidence together, in one batch

- Read all angle evidence files and returns together, before judging any one of them. **Never process one angle at a time** — judging angles sequentially creates anchoring bias: the first angle sets the frame and the rest get read through it.

### 2. Build the consolidated evidence inventory

- Build the inventory as you go: angles, sources (normalised URLs, dupes noted), claims, and the budget-dropped list from the run. This inventory is what you pass to verification.

### 3. Score coverage per angle

- For each angle, verdict it: **covered** (key findings have 2+ independent sources), **thin** (findings exist but rest on single sources, or only part of the angle's boundary was reached), or **empty** (no usable claims).
- Score each angle 0–2: **1 point** for 5+ sources read, **1 point if every key finding rests on 2+ independent sources**. An angle scoring below 2 is thin by definition, whatever its verdict word says.
- A key finding with exactly one supporting source is UNVERIFIED, however good that source is — flag it, do not upgrade it. Sources that copy each other count as ONE.

### 4. Check the MECE promise and the key numbers

- Check the MECE promise from scoping: does the set of angles still cover the whole question, with no overlaps and no facet left unhandled? Name any facet no angle covered adequately.
- Check the key-numbers list from scoping: which numbers and comparisons came back sourced, and which are still missing? A missing key number is a gap in itself.

### 5. Identify contradictions — record both sides, resolve neither

- When agents disagree, record the disagreement exactly: what each side claims, with its source, date, and quality (see `~/.claude/skills/deep-research/references/credibility.md`). Judge which side looks more credible in one line — primary over secondary, newer over older, the source with the data over the one repeating it — but **do not resolve the contradiction**. Verification adjudicates; your job is to make sure it sees both sides.
- A contradiction on a decisive claim is a gap in itself: note what would resolve it (which source, dataset, or expert).

### 6. Identify coverage gaps

- Facets no angle covered adequately, thin angles, questions raised by the evidence but left unanswered, and user-directed sources that were never checked. List each gap with the angle it belongs to and one line on why it matters to the original question.
- Distinguish a real gap from a thin result: if an angle tried several search routes and found nothing, that is evidence of absence worth reporting — not automatically a reason for Wave 2.

### 7. Decide Wave 2 — only if a significant gap exists

**A gap is significant when any one of these holds:** (a) an angle scores below 2 on coverage; (b) a key number from scoping is still missing; (c) a decisive claim rests on a single source. Anything else is not significant — record the one-line why and move on.

- **If a significant gap exists:** dispatch 1–3 targeted follow-up agents (`WAVE2_MAX = 3`), each with the same brief discipline (WHO / WHY / WHAT / TODAY / HOW) and a narrow brief naming exactly the gap to fill. Total agents for the run — Wave 1 + Wave 2 — never exceed `MAX_ANGLE_AGENTS = 10`. A Wave 2 agent is an angle-research agent with a gap brief, not a new phase.
- **On the deep tier, Wave 2 is the default:** whenever any angle scores below full coverage (below 2) or a key number is missing, dispatch Wave 2. Saying "no Wave 2" on a deep run needs a one-line justification per thin angle.
- **On the standard tier,** dispatch Wave 2 whenever a real gap or a thin angle exists. A thin angle left unfilled on a standard run is a recorded decision with a one-line why — never a silent skip.
- **If no significant gap exists:** say so and move on. Never spawn Wave 2 to look busy. A thin-but-honest angle, a gap that does not change the answer, or a question the sources cannot answer are all "no Wave 2" reasons — record the one-line why.
- **Re-run after Wave 2:** after the Wave 2 agents return, the orchestrator re-runs this phase once on the new returns, then verification starts. At most one re-run per run, and no second Wave 2 round follows it — gaps that remain after the re-run go in the report as gaps.
- Quick tier runs have no Wave 2 at all.

## Return contract

Return exactly this, nothing else:

- **Per-angle coverage verdicts:** one line per angle — covered / thin / empty, with the coverage score (0–2) and the reason.
- **Key numbers check:** which numbers and comparisons from scoping came back sourced, and which are still missing.
- **Contradictions:** each with both sides (claim, source, date, quality) and one line on which side looks more credible and why. Or "none".
- **Gaps:** each gap with the angle it belongs to and why it matters. Or "none".
- **Wave 2 dispatch plan:** the 1–3 targeted briefs (angle, gap, brief discipline), or **"No Wave 2 needed"** with one line why.
- **Consolidated evidence inventory:** angles, sources, claims, dupes, and budget-dropped — passed to verification.

## Rules

- Never judge angles one at a time. The whole set, together, first.
- Never resolve a contradiction yourself — record both sides and hand it to verification.
- Never invent a gap to justify a Wave 2, and never hide a real gap to skip one.
- Never exceed the caps: at most 3 Wave 2 agents, at most 10 angle agents in total for the run.
- If no claims were extracted at all, return the structured empty result (angles, sources fetched, dupes, budget-dropped, "No claims extracted") — never an invented summary.
