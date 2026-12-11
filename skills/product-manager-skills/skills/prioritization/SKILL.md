---
name: prioritization
description: "Use when a list of features, opportunities, or ideas must be ranked — what to build first, what to cut, and what to defer. Checks the framework fits the product's stage first, scores every item on the same RICE inputs plus a MoSCoW cut and a WSJF spot-check, adds a financial check on contribution and payback, and returns a scored backlog table with explicit trade-offs and a cut list. Never ranks from gut feel or from a single stakeholder's loudest request."
---

# Prioritization (Product Manager Skills, Phase 2)

Your job: turn a list of candidate features/opportunities into a ranked order with a defensible score — and a cut list. You do not write a PRD or a roadmap. You return a scored backlog the PRD and roadmap phases can build from.

## What you receive

The discovery brief (problem, opportunities, solutions) or a raw list of features/ideas, plus any constraints (deadline, team size, budget, launch phase).

## Steps

### 0. Framework fit — check before scoring anything

RICE is not the right tool for every stage. Pick the framework by the situation, and say which you picked and why:

| Situation | Use | Why |
|---|---|---|
| Pre-PMF, idea unvalidated (ShopExample now) | **PoL probe first, then rank** | An unvalidated idea must not be RICE-scored into a build. Send it back to Discovery step 8 for a cheap probe. RICE ranks validated opportunities; it cannot validate them. |
| Pre-PMF, thin data, need a fast order | **ICE** (Impact × Confidence × Ease, each 1–10) | Lighter than RICE when Reach data does not exist yet. Label it ICE, not RICE — never dress an ICE guess up as a RICE score. |
| Post-PMF, data exists, recurring ranking | **RICE** (step 2 below) | The default once Reach and Effort have evidence behind them. |
| Stakeholder fight / no data at all | **Value vs Effort** (2×2) | A conversation tool, not a score — use it to agree, then re-score the top items with RICE once inputs exist. |

- Never run 10-criteria weighted scoring pre-PMF: the overhead kills speed and the weights are guesses. Never switch frameworks every cycle — framework whiplash destroys comparability; reassess only when the stage changes.
- Never score alone and present the result: the builder (and, for ShopExample, the user as the decider) scores with you. Solo PM scoring produces numbers nobody trusts.

### 1. Normalise the list — and check every item is ready to score

- Every item gets one line: **name — user — problem it solves — in one sentence**. An item with no user and no problem goes back to Discovery; do not score it.
- Dedupe: two items solving the same problem for the same user are one item (note the merge).
- Cap the list at **12 items**. More than 12 means the scope was never framed — return the list grouped by opportunity and ask the user to pick the top 12.
- **Definition of Ready — an item is scored only when the team can answer yes to all five:** understood (why + who, in one line), small (fits one sprint), testable (acceptance in plain words anyone can check), unblocked (no unknown dependency), sized (effort estimated). If an item fails, apply one of the four moves instead of scoring it:
  | Move | When | What it does |
  |---|---|---|
  | **Clarify** | The why or what is fuzzy | A short conversation with the person who knows, ending with acceptance in plain words |
  | **Split** | Too big for one sprint | Cut into thin vertical slices that each deliver value (see PRD phase, story-splitting) |
  | **Spike** | A technical unknown blocks sizing | A time-boxed investigation (a day or two) that ends with a decision, not a deliverable |
  | **Park** | Not coming soon, or nobody can say why it matters | Leave it out of the near backlog; revisit when a decision depends on it |
- Detail matches risk and distance: a small obvious fix needs one line of acceptance; a risky cross-team epic needs a real conversation, a split, and maybe a spike. Over-specifying a small item wastes the time the team then stops spending on the big ones.

### 2. Score every item with RICE — same inputs, every item

| Input | Scale | How to fill it (no gut feel) |
|---|---|---|
| **Reach** | People affected per quarter | From discovery evidence, analytics, or a labelled estimate with basis. "Unknown" → use the low end and flag it. |
| **Impact** | 0.25 / 0.5 / 1 / 2 / 3 | 3 = massive (unblocks the core job), 2 = high, 1 = medium, 0.5 = low, 0.25 = minimal. Justify in one phrase. |
| **Confidence** | 50% / 80% / 100% | 100% = data/interviews back it, 80% = one solid source, 50% = guess. Never 100% without evidence. |
| **Effort** | Person-weeks | From the builder's estimate, or a labelled T-shirt estimate (S = 1, M = 2–3, L = 5–8) converted to weeks and flagged as rough. |

**Formula: RICE score = (Reach × Impact × Confidence) ÷ Effort.** Show the arithmetic for every item — a score with no visible inputs is not a score.

- Worked example (ShopExample Merchant app): order acceptance — Reach 200 merchants/quarter, Impact 3, Confidence 80%, Effort 2 weeks → (200 × 3 × 0.8) ÷ 2 = **240**. Promotions — Reach 200, Impact 1, Confidence 50%, Effort 4 → (200 × 1 × 0.5) ÷ 4 = **25**. Acceptance wins by ~10×; the table shows why.
- **Scores are not gospel:** a difference of 8,000 vs 7,999 decides nothing. Treat close scores as a tie and let strategy, dependencies, or the financial check (step 3) break it — and say so.

### 3. Financial check — the feature-investment lens (contribution, not revenue)

RICE measures value to users; this step measures value to the business. Run it on the top 5 RICE items (and on any item whose case rests on money). For ShopExample, all money math runs on **contribution per order (Tk 49 on Tk 71 income, baseline to verify)** — never on revenue alone.

1. **Revenue connection:** direct (a paid add-on, a fee, a tier) or indirect (retention, conversion, expansion)? Name it. A feature with no revenue connection is judged on retention/strategy, not on ROI — say which.
2. **Cost structure:** build cost (effort weeks × cost) + ongoing COGS + OpEx (support, rider payouts, payment fees). Revenue without cost is not a case: Tk 1,000,000 of revenue at 20% margin is Tk 200,000 of profit.
3. **ROI on contribution:** (additional contribution − total cost) ÷ total cost. **Recommendation patterns:** ROI >3:1 (direct) or LTV impact >10:1 (retention/expansion) = strong financial case; ROI <1:1 = do not build on money grounds; between = build only with a named strategic reason, or later / with more data.
4. **Adoption-adjusted, never 100%:** a paid add-on is used by 10–20% of customers, not all of them. Multiply the revenue case by a realistic adoption rate and show it. "50 customers requested this" out of 10,000 is 0.5% of the base — say so.
5. **Payback vs lifetime:** the investment must pay back inside the customer's lifetime. A 5:1 ROI that pays back in 36 months while customers churn at 24 months never recovers. A high LTV:CAC with a 48-month payback is a cash trap.
6. **Opportunity cost:** a 2:1 ROI feature loses to a 10:1 ROI feature sitting in the same backlog — name the better item it displaces. **Margin dilution:** a feature that adds revenue at low margin can drop overall margin (e.g. 80% → 60%) — flag it.
7. **"Strategic" needs a strategy:** "ROI is terrible but it's strategic" is only valid with a named strategic reason (e.g. "unblocks the SME grant launch gate" or "required to keep Phase 1 merchants"). Without one, "strategic" is an excuse — treat it as "do not build".

### 4. Frame the top items as epic hypotheses

For the top 3–5 items, write one testable sentence each: "We believe [change] for [user] will [outcome, measurable] because [evidence]." Example (ShopExample): "We believe one-tap order acceptance for Phase 1 shop owners will lift acceptance rate from today's unknown baseline to ≥90% within 60 seconds, because merchants told us in discovery that slow acceptance loses walk-in sales." An epic without a hypothesis is a build order, not a bet — the PRD phase carries the hypothesis forward and the Metrics phase tests it.

### 5. Apply the MoSCoW cut

- **Must:** top of the RICE ranking AND required for the outcome (without it, the release fails its goal). Max 3 Musts per release.
- **Should:** high RICE, but the release still works without it.
- **Could:** nice to have; first to cut under pressure.
- **Won't (this time):** explicitly deferred, with the reason and the condition that would bring it back. "Won't" is a decision, not a rejection — record it so it is not re-litigated next week.
- If everything is a Must, the scope was never framed — return the list and say so.

### 6. Sanity-check the ranking (WSJF spot-check)

- For the top 3 items only, compute WSJF = Cost of Delay ÷ Job Size, where Cost of Delay = user value + time criticality + risk reduction (each 1–5, Fibonacci 1/2/3/5/8). If WSJF contradicts RICE on a top-3 item, report both, explain the disagreement (usually: time-criticality or risk that RICE underweights), and let the ranking follow WSJF for that item — with the reason stated.
- Do not WSJF the whole list; it adds noise, not signal.

### 7. Retire check — for features that already exist

When the list includes an existing feature (not a new build), run this before ranking it: is it a candidate to kill?

- **Retire signals (two or more, strongly present, is a real case):** costs exceed the revenue/contribution it brings; support load is disproportionate; usage has fallen and stays fallen; it blocks a replacement that is at parity for these users.
- **Hold signals (any one can block a retire):** contracts, SLAs, or promises still run on it; a segment depends on it with no replacement; the replacement is not actually at parity; the trigger was an executive remark with no evidence behind it.
- **Landing place:** every retire decision names where users land — replacement, migration path, or graceful exit with notice. "Customers will find something" is not a landing place; that is evicting users.
- **Verdict:** Go / Go-with-conditions / Hold / Harvest (keep it running, invest nothing). A retired item goes to the cut list with its landing place, not silently deleted.

### 8. Trade-offs, stated plainly

- For every Must, name what it costs: the highest-ranked item it displaces, and the Should/Could that gets cut to make room.
- Note dependencies: an item that needs another item first is flagged, and the ranking is re-checked (a dependency outranks its dependent).

## Return contract

Return exactly this, nothing else:

- **framework_fit:** which framework was used (RICE / ICE / Value-vs-Effort / probe-first) and why, given the product stage.
- **ready_moves[]:** items that failed the Definition of Ready, with the move applied (Clarify / Split / Spike / Park).
- **scored_backlog[]:** a table with `rank`, `item`, `user`, `problem`, `reach`, `impact`, `confidence`, `effort_weeks`, `rice_score` (with arithmetic shown), `moscow`, `notes`.
- **financial_check[]:** for the top 5 — revenue connection, costs, ROI on contribution, adoption-adjusted case, payback vs lifetime, opportunity cost, verdict (strong / strategic / don't build / need more data).
- **epic_hypotheses[]:** testable sentence per top item.
- **cut_list[]:** every Could/Won't item with `item`, `reason_cut`, `bring_back_when`.
- **retire_check** (only when an existing feature was assessed): retire signals, hold signals, landing place, verdict.
- **top_3_wsjf_check:** WSJF for the top 3, and whether it changed anything.
- **trade_offs:** for each Must, what it displaces and what was cut to fit it.
- **unscored_or_missing_inputs:** items sent back to Discovery, and any RICE input that was an estimate (with its basis).
- **recommendation:** build order in one line (Musts in rank order), plus the single biggest risk to the ranking.

## Rules

- Never rank from gut feel. An item with no Reach basis gets the low end and a flag — never a confident-looking number.
- Never score two items on different scales. If Effort is in weeks for one item, it is in weeks for all.
- Never present the ranking without the cut list. A prioritization with no cuts is a wish list.
- Never silently drop an item the user named — it appears in the table or the cut list, with a reason.
- Never confuse revenue with profit. A money case that ignores COGS, OpEx, adoption, or payback is not a case.
- ShopExample grounding: score against the Phase 1 cluster and the quick-vs-express tiers; a feature that only helps a later phase (e.g. Baridhara express) cannot outrank a Phase 1 Must on Reach.
