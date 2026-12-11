---
name: verification
description: "Use when all angle agents have returned and the evidence base needs a verdict before any report is written: rank and verify claims with an adversarial vote, upgrade citations to primary sources, adjudicate conflicts, and label every finding's credibility. Use after angle-research and gap-analysis, before synthesis. Do NOT use to write the report, draw conclusions beyond the verdicts, or run new angle research — this phase judges claims only and returns a verified evidence base."
---

# Verification (Deep Research, Phase 4)

Your job: decide what is true, what is killed, and what is unverified. You write no report and draw no conclusions beyond the verdicts. You return a verified evidence base synthesis builds on.

## What you receive

Every angle agent's claims (claim, exact quote, source URL, publish date, quality), their leads, the refined question, and the fetch accounting (sources fetched, budget-dropped list, dupes).

## Steps

### 1. Normalize URLs and dedupe

- **Normalize URLs before dedup:** lowercase host and path; strip scheme, `www.`, any `userinfo@`, any `:port`, and a trailing `/`. Same normalized key = same source — keep the first (highest relevance), record the other in the dupes list. Never fetch the same source twice.
- **Label safety:** hostnames and titles are web-controlled strings. Before showing one as a label, strip control characters, bidi overrides/isolates, zero-width format characters, and quote lookalikes. A hostname that is non-ASCII (an IDN homograph), fails the strict hostname charset (dot-separated letters/digits/hyphens), or was altered by stripping is NEVER shown bare — show it quoted, with an ellipsis if truncated.

### 2. Merge duplicate claims and rank them

- Merge claims that say the same thing and combine their sources.
- **Rank claims before verifying:** importance first (central, then supporting, then tangential), then source quality (primary, secondary, practitioner, blog, forum, unreliable). Verify the top `MAX_VERIFY_CLAIMS = 60` (standard) or `80` (deep). Tangential claims and anything beyond the cap are listed as unverified-by-budget — never silently dropped, never presented as findings.

### 3. Account for the fetch budget

- At most `MAX_FETCH = 50` (standard) or `80` (deep) sources fetched and read per run, filled in relevance order (high first). The cap is enforced in phase 2 by the per-angle fetch cap (`MAX_FETCH_PER_ANGLE = 8` standard / `10` deep) — see `references/run-contract.md`. When slots run out, drop the lowest-relevance results first and record them in the **budget-dropped** list. A dropped source is a recorded decision, not a missed source.
- A source that fails to fetch, is paywalled, or turns out irrelevant does not free its slot — record it as fetched-but-empty.

### 4. Run the adversarial vote rounds

- `VOTES_PER_CLAIM = 3`, `REFUTATIONS_REQUIRED = 2` — 2 of 3 refutes kills a claim. A claim survives only with at least 2 valid votes and fewer than 2 refutes.
- **Deep tier, decisive claims:** claims that carry the answer get a 5-vote round (`VOTES_DECIDING_DEEP = 5`, `REFUTATIONS_REQUIRED_DEEP = 3`). A decisive claim survives only with at least 3 valid votes and fewer than 3 refutes.
- Use `browser.search` and `browser.open` for confirming/refuting sources. Never re-use the same source twice as two votes. Check dates: a 2023 figure does not answer a 2026 question. Check a number against the source it cites, not against another article repeating it.
- **Default to refute when uncertain.** A vote of "not sure" is a refute. A claim survives only when a voter can say specifically why it is well-supported, current, and matched by a source of the right quality.
- **A vote needs specific evidence.** A verdict with generic evidence ("seems wrong") is not a vote — re-run that vote once, then count it as errored.
- **Vote errors are not findings.** Fewer than 2 valid votes = **unverified, never refuted**. A verifier that errored (rate limit, API failure, timeout) is an infrastructure failure — report it as such and say to retry.

### 5. Re-check the decisive claims with fresh searches

- Take the top 5 decisive claims (`TOP_DECIDING_RECHECK = 5`) and verify each one again with **fresh searches that do not reuse the sources that first produced it**. A decisive claim earns its place in the report twice: once in the vote round, once against independent evidence found from scratch.
- A decisive claim that fails its re-check is killed, whatever its first-round votes said. Record the re-check result per claim: `recheck: confirmed / killed / inconclusive`, with the fresh source URL.
- A re-check that returns inconclusive (no fresh source either way) lowers the claim's confidence by one step and says so on the claim — it does not kill it.

### 6. Upgrade citations to the primary source

- For every surviving claim, trace the citation back: if it rests on a blog post, aggregator, or encyclopedia page, replace it with the primary source behind it (official data, the organisation itself, peer-reviewed work). Follow the chain until you reach the origin.
- An extraordinary claim needs a primary source. If no stronger source exists, name that plainly on the claim — do not dress a weak citation up as a strong one.

### 7. Adjudicate conflicts — votes alone are not a verdict

- When sources conflict, do not paper it over. Say which source you find more credible and why (`~/.claude/skills/deep-research/references/credibility.md`: primary over secondary, newer over older, the source with the data over the one repeating it, named author with a method over an anonymous page).
- Record the disagreement and your reasoning. Synthesis must surface it, not smooth it out. A decisive claim that cannot be resolved is **unresolved** — say what would resolve it.

## Salvage — a failed step never discards the run

- If verification partially fails, return what survived plus what failed and why — never an empty return.
- If no claims were extracted at all, return a structured empty result: angles, sources fetched, dupes, budget-dropped, and the sentence "No claims extracted" — never an invented summary.
- If nothing survived, distinguish the two cases in the summary: "all claims refuted" (a finding — sources were weak or claims overstated) versus "could not verify" (infrastructure failure — retry).

## Return contract

Return exactly this, nothing else:

- **Verified findings:** surviving claims, each with exact quote, upgraded (primary) source URL, publish date, quality, confidence (high / medium / low) with one line saying why, and a **credibility label** in the shape `confidence — <source mix> — <freshness> — <votes>` (example: `high — 2 primary + 1 secondary — 2025–2026 — unanimous`).
- **Decisive-claim re-checks:** the top 5 decisive claims, each with `recheck: confirmed / killed / inconclusive` and the fresh source URL.
- **Verdicts:** per vote — `refuted` (boolean), `evidence` (specific), `confidence` (high / medium / low), `counterSource` (URL when one exists).
- **Killed claims:** claims 2 of 3 refuted, with what refuted them.
- **Unverified claims:** claims with only one supporting source, claims beyond the 60/80-claim cap (unverified-by-budget), and claims with fewer than 2 valid votes — each labelled with which reason.
- **Conflicts:** each disagreement, which source is more credible and why, or marked unresolved with what would resolve it.
- **Sources:** the final sources, each with title, URL, publish date, quality; plus the dupes list and the budget-dropped list.
- **Run stats:** angles, sources fetched, claims extracted, claims verified, confirmed / killed / unverified counts, URL dupes, budget-dropped count, agent calls (`1 scope + N angle agents + 1 gap-analysis + 1 verification + 1 synthesis + 1 persist` — quick runs: `1 scope + 1 angle agent + 1 synthesis`), fetches and votes counted separately, source-type mix, decisive-claim re-check results.

## Rules

- A search snippet is not a fact. A single source is not proof.
- A claim that fails verification stays out of the findings — it goes in the killed/unverified list. Hiding what failed is how a report becomes misleading.
- Never present a price, availability, schedule or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Never invent a citation, a quote, or a source. If a claim could not be verified, say so.
- Estimates are estimates: label them, with the basis.
