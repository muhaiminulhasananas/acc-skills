---
name: metrics
description: "Use when the user asks how a product is doing — churn, LTV, CAC, retention, activation, revenue, or unit economics — or what targets to set for it. Every metric shows its formula, inputs, source, and date, with a diagnosis from the shape of the numbers and targets with owners and dates. A metric with no source is reported as not measurable yet, never invented or filled in with a plausible guess."
---

# Metrics (Product Manager Skills, Phase 5)

Your job: measure the product honestly — compute the metrics that matter, diagnose what they say, and set targets. You do not invent data. You return a metrics verdict: numbers with sources, a diagnosis, and targets.

## What you receive

The product, the metric question (viability? growth? retention?), and the data source(s) available (Stripe, Supabase export, Sheets, analytics — or none). If no source is named, ask which holds the data before computing anything.

## Steps

### 1. Name the data source before any number

- For each metric: **source + date range + who provided it**. Stripe (connected) for revenue/payments; Supabase export or Sheets for product usage; no source → metric is **"not measurable yet"** — list it, do not fill it with a guess.
- Never compute from memory alone when a live source exists. Never present a search snippet as a metric.

### 2. Compute with the formulas — show inputs alongside results

#### Revenue & growth

| Metric | Formula | Notes |
|---|---|---|
| MRR | Sum of monthly recurring revenue in the month | For ShopExample (per-order, not subscription): use **monthly gross income** instead and say so. |
| ARR | MRR × 12 | Only for true subscriptions. |
| MoM growth | (This month − Last month) ÷ Last month | Show both months. |
| NRR (net revenue retention) | (Starting MRR + expansion − contraction − churn) ÷ Starting MRR | >100% = existing customers growing. Needs cohort data. |

#### Unit economics (the viability test)

| Metric | Formula | ShopExample baseline (verify, don't assume) |
|---|---|---|
| Contribution per order | Income per order − variable cost per order | Claude import: Tk 71 income, **Tk 49 contribution** — re-verify against current rider/shop costs; if new costs disagree, report the new number and the gap. |
| Gross margin | Contribution ÷ Income | Tk 49 ÷ Tk 71 ≈ **69%** on the baseline. |
| Contribution margin | (Revenue − all variable costs) ÷ Revenue | Not the same as gross margin: after variable support and payment-processing costs, contribution margin is lower than gross margin — report both, never quote gross margin as the true margin. |
| CAC (customer acquisition cost) | Sales + marketing spend in period ÷ new customers in period | Include referral/discount cost. CAC is calculated on paying customers, not signups. |
| LTV (lifetime value) | Average contribution per order × orders per customer per month × average customer lifetime (months) | For subscriptions: ARPU × gross margin ÷ churn rate. **LTV must use margin, not revenue** — "Tk 100/month × 36 months = Tk 3,600" is wrong after 30% COGS (real: Tk 2,520). |
| LTV : CAC | LTV ÷ CAC | **≥3:1 is healthy; <1:1 loses money on every customer.** >5:1 can mean under-investing. |
| CAC payback | CAC ÷ monthly contribution per customer | Months to recover CAC; **<12 months** is the usual bar for a startup. A high LTV:CAC with a 48-month payback is a cash trap — you run out of money before recovering CAC. |

#### Capital efficiency (can the business afford to grow?)

| Metric | Formula | Bar / red flag |
|---|---|---|
| Burn rate | Monthly cash spent − revenue (net burn) | Net burn accelerating without revenue growth = cut costs or raise urgency. |
| Runway | Cash balance ÷ monthly net burn | 12+ months good; 6–12 ok; **<6 months is a crisis**. Annual-upfront contracts flatter runway; monthly billing shortens it — state the billing mix. |
| Rule of 40 | Revenue growth % + profit margin % | >40 healthy; 25–40 ok; <25 concerning. Does not account for absolute burn — a Rule of 40 of 50 with 3 months runway is still a crisis. |
| Magic Number | (This quarter revenue − last quarter revenue) × 4 ÷ last quarter S&M spend | >0.75 efficient; 0.5–0.75 ok; **<0.5 = fix go-to-market before scaling spend**. Doubling S&M with a 0.3 magic number accelerates burn, not growth. |
| Operating leverage | Revenue growth vs OpEx growth | Revenue growth must exceed OpEx growth; OpEx growing faster than revenue quarter after quarter is negative leverage. |

- **Segment-split rule:** unit economics vary by segment — never report a blended number alone. A blended CAC of Tk 500 can hide one channel at Tk 100 (great) and one at Tk 5,000 (terrible). Split by segment, channel, and phase (ShopExample: by neighbourhood cluster, by quick vs express, by customer vs merchant) or say why you cannot.

#### Revenue & retention (the momentum test)

| Metric | Formula | Notes |
|---|---|---|
| ARPU / ARPA | Total revenue ÷ total users (ARPU); MRR ÷ active accounts (ARPA) | Track by segment — a blended ARPU hides mix shift (ARPU can rise because small customers left, not because monetisation improved). |
| NRR (net revenue retention) | (Starting MRR + expansion − contraction − churn) ÷ Starting MRR | >120% excellent (true expansion); 100–120% good; <100% = the base is contracting. NRR >100% from very low churn alone is not expansion. |
| GRR (gross revenue retention) | (Starting MRR − contraction − churn) ÷ Starting MRR | NRR without expansion — the honest retention floor. |
| Quick Ratio | (New MRR + expansion MRR) ÷ (churned MRR + contraction MRR) | >4 excellent; 2–4 healthy; **<2 = leaky bucket** — fix retention before scaling acquisition. |
| Revenue concentration | Top customer ÷ total revenue; top 10 ÷ total | Top customer <10%, top 10 <40%; a top customer above 25% is an existential risk (losing one customer halves the business, and the roadmap becomes hostage to their requests). |
| Revenue mix | Segment/product revenue ÷ total revenue | No single product >60% is ideal; >80% means no diversification. |
| Net vs gross revenue | Net = gross − discounts − refunds − credits | Gross revenue up 20% while discounts/refunds doubled means net is flat — discounts hide pricing-power problems, refunds hide product problems. |

- **Churn compounds:** 3% monthly churn is 31% annual, not 36% (1 − (1 − 0.03)^12). Never annualise by multiplying by 12.
- **Logo churn vs revenue churn:** losing 2% of customers can mean losing 10% of revenue if the big ones leave. Report both, by cohort — never blended across phases or neighbourhoods.

Worked example (labelled estimate, basis shown): if a ShopExample customer orders 4×/month at Tk 49 contribution = Tk 196/month, lifetime 12 months → LTV ≈ Tk 2,352. If CAC is Tk 500 → LTV:CAC ≈ 4.7:1, payback ≈ 2.6 months. **Every input in that sentence must be replaced by the user's real numbers or kept labelled as an estimate.**

#### Retention & churn

| Metric | Formula | Notes |
|---|---|---|
| Logo churn | Customers lost in period ÷ customers at start of period | Monthly, by cohort — never blended across phases. |
| Revenue churn | Revenue lost from churned/contracted customers ÷ starting revenue | Separates "small customers left" from "big customers left". |
| Retention curve | % of a cohort still active at week/month N | The shape diagnoses the problem (see step 3). |
| Activation rate | Users reaching the "aha" moment ÷ new signups | Define the aha moment first (e.g. first completed order). No definition → no metric. |

#### Activation & funnel

- Funnel: signup → first order → second order → repeat. Report the conversion at **each step** with counts, not the overall rate alone — the leak is in a step, not in the average.
- Time-to-value: median time from signup to first completed order. A slow time-to-value is a product problem, not a marketing problem.

### 3. Diagnose from the shape, not from one number

- **Retention curve flat after week 4** → onboarding is the problem, not the core product.
- **Retention curve keeps falling** → core value is missing; send back to Discovery, do not prescribe features.
- **High activation, low week-4 retention** → the first experience promises more than the product delivers.
- **LTV:CAC < 1** → stop spending on acquisition; fix contribution or churn first. Say this plainly even if it is unwelcome.
- **Churn concentrated in one cohort/area** (e.g. one Phase 1 neighbourhood) → name the cohort; a blended churn rate hides it.
- Always give the diagnosis **and** the evidence (the numbers), and the alternative explanation if one fits.

#### Retention diagnosis — four causes, four different fixes

Never treat all churn as one problem: a discount saves the customer who found it too expensive and does nothing for the one who never got value.

| Cause | What it looks like | Typical timing | The fix that fits |
|---|---|---|---|
| **Never activated** | Signed up/bought but never got first value | Early: first weeks; usage never started | Fix the path to first value (see activation design below) |
| **Never a fit** | Wrong customer: wrong size, use case, or expectation set in the sale | Early to mid; leaves after trial or first renewal | Change who you sell to; adjust the story and qualification |
| **Value faded** | Got value, then stopped: needs changed, usage dropped, a champion left | Mid to late; usage falls before the exit | Re-engage on the changed need; win back the champion |
| **Something changed** | Budget cut, merger, a competitor, a regulation, a product retired | Any time; often not about your product | Do not "fix" the product for a cause that is not the product |

- **Read the timeline, not the rate.** Look at *when* in the customer's life they leave (months since start) and *what they did before* (usage curve, support contacts, champion changes). The average churn rate hides the pattern.
- **Stated reasons are weak evidence.** "Too expensive" is the most common exit reason and the least informative — it usually means "didn't see the value". Treat it as a starting question ("What did you expect it to do for you?"), not a cause.
- **Leading signals** (watch these before the exit): usage trend, breadth of use (how many people/features), support sentiment, champion turnover, missed milestones.
- **Who to save and who to let go:** not every customer is worth saving. Ask: would they have been a good customer if the cause were fixed? Saving a bad-fit customer at a discount trains the market and fills support with the wrong people. Act before the cancellation — by then the decision is already made.

#### Activation design — define the moment, then shorten the path

- **The activation moment** is the first time the customer gets the outcome they bought for, in their own terms — a behaviour or a result, not a page view or a delivery. ShopExample customer: first *completed* order. ShopExample merchant: first order *accepted* within 60 seconds. "Account created" or "tour finished" is not activation — a metric that rises while customers get nothing is a lie.
- **Time-to-value:** median time from signup to activation, plus the slow tail — the tail is where customers disappear. Shorten the path by removing steps, pre-filling data, and naming an owner for each step. Onboarding is the shortest path to the activation moment, not a tour of features: one action per checkpoint, an owner each, stall handling for customers who go quiet (day 4 silence is a signal, not a shrug).
- **Validate the aha moment against retention:** the moment must predict retention. An untested aha moment optimises a step that predicts nothing — check it before building the onboarding around it.
- **Handoffs:** what sales (or the shop visit) learned must reach onboarding — asking twice makes the customer feel unheard.
- Track the share of new customers reaching activation within N days (N set by ShopExample's reality, not a benchmark), with the count beside it, plus median time-to-activate and where customers stall.

#### Usage-data investigation — read what customers do, not what they say

When product data exists (Supabase export, Sheets, analytics), read it in five steps:

1. **Frame the question first** ("which step loses the most trials, for which kind of account, and did it change over time?"). "Let's look at the data" finds what is easy to count, not what decides anything.
2. **Check the data before believing it:** is the event tracked correctly (does "activated" fire when you think it does)? Is the definition stable (did it change mid-period)? Who is missing from the data? Is the sample big enough (rates without counts are noise — "conversion doubled" on a cohort of five means nothing)?
3. **Look: funnel, cohort, segment.** Funnel — the conversion *between* steps, where the biggest drop is. Cohort — group by start month/channel/release and follow each over time; later cohorts performing worse than older ones means product-market fit is degrading. Segment — cut by size, plan, source, neighbourhood; an average blends groups with opposite behaviour ("30% use the feature" can be 80% of one segment and 0% of another).
4. **Label every finding Fact / Inference / Assumption.** Fact: directly in the data, metric defined ("41% of March trials reached a first order within 7 days"). Inference: your reading of what the fact suggests. Assumption: believed, not shown by this data. Correlation is not cause — customers who use feature X retain better does not mean X causes retention; engaged customers use more of everything.
5. **Hand the "why" to people.** Every investigation ends by naming the question the data cannot answer, the segment or cohort to talk to, and the interview questions to ask (Discovery step 4). An investigation that ends with a chart taught nobody anything.

### 3b. Channel evaluation — scale, test, or kill

For each acquisition channel (paid ads, content/SEO, referral, partner shops, events), score the same four inputs and apply the decision matrix:

| LTV:CAC | Payback | Customer quality | Scalability | Decision |
|---|---|---|---|---|
| >3:1 | <12 months | Good retention | High volume | **Scale aggressively** |
| 2–3:1 | 12–18 months | Average retention | Medium volume | **Test & optimise** |
| <2:1 | >18 months | Poor retention | Low volume | **Kill or fix** |
| Poor, but strategic | — | — | — | **Invest to learn, with a limit** (a named budget and a date to re-judge; "strategic" without a limit is burning cash) |

- **Channel comparison table:** one row per channel — CAC, LTV, LTV:CAC, payback, Magic Number, retention/NRR by channel, quality, recommendation. Never average across channels: a blended CAC hides the Tk 10,000 channel inside the Tk 500 average.
- **Quality beats cheap CAC:** low CAC with terrible retention is worse than high CAC with great retention. CAC is calculated on paying customers, not signups — 10,000 signups at 5% conversion is not a cheap channel.
- **Incrementality:** a retargeting campaign with great ROI may be paying for conversions that would have happened anyway — measure with a holdout before scaling it.
- **Over-reliance:** 90% of customers from one channel means one algorithm change, one competitor outbidding you, or one saturation point stops the business. Name the concentration.
- **Do not kill too early:** channels need time to optimise; judge a channel on its learning curve, not on two weeks.

### 3c. Pricing-change evaluation — model the downside before the upside

For any pricing change (raise a fee, add a tier, add an add-on, usage-based pricing, discount, packaging change):

1. **Revenue impact:** ARPU/ARPA lift × customer base — shown as a range (conservative / optimistic), never a single confident number.
2. **Churn risk:** model it. A 30% price rise with no churn modelling is a hope, not a plan — churn wipes out the revenue gain. Grandfather existing customers where the change would feel like a betrayal; a churn spike from existing customers is the most expensive kind.
3. **NRR and CAC-payback effects:** a higher price that drops conversion 30% raises effective CAC and explodes payback. A discount that locks customers into low prices for a year destroys LTV while improving cash.
4. **Recommendation patterns:** implement broadly (net impact clearly positive: >10% ARPU lift, <5% churn risk); test first with an A/B (uncertain impact, wide range — and only with enough customers for statistical power; 10 customers is noise); modify the approach (significant risk in the original proposal); do not change (net impact negative or marginal).
5. **Sensitivity analysis:** show the what-ifs (what if churn is 2pp higher? what if adoption is half?). **Comms plan:** a price change with no customer communication churns surprised customers and earns bad reviews.
6. **Pitfalls:** copycat pricing ("the competitor raised prices, so should we") — different customers, value, and cost structure; pricing without value justification ("we need more revenue" is not a reason a customer accepts); premature optimisation (47 price-point tests while missing a 50% growth opportunity elsewhere); forgetting expansion revenue (high upfront pricing prevents landing customers you could expand later).
- ShopExample example: raising the express-delivery fee — model ARPU lift × express orders, churn risk among express users (who have Foodpanda as the substitute), payback effect on rider economics, and grandfather the Phase 1 launch cohort; test on one neighbourhood before rolling out across the cluster.

### 3d. Business-health verdict — the whole picture in one scorecard

When the user asks "is the business healthy?", score four dimensions together and give one verdict — never celebrate a single metric:

| Dimension | What it covers | Healthy (early-stage bar) |
|---|---|---|
| Growth & retention | MoM growth, NRR/GRR, churn, Quick Ratio | Growth >20% YoY and NRR ≥100%, Quick Ratio ≥2 |
| Unit economics | LTV:CAC, payback, gross/contribution margin | LTV:CAC ≥3:1, payback <12 months, contribution margin ≥60% |
| Capital efficiency | Burn, runway, Rule of 40, Magic Number | Runway ≥12 months, Rule of 40 ≥40, Magic Number ≥0.75 |
| Revenue quality | Concentration, mix, net vs gross | Top customer <10%, no product >60% of revenue, refunds <10% |

- **Verdict:** Healthy / Moderate / Concerning / Critical, with the red flags named and prioritised by urgency. Critical red flags (fix immediately): runway <6 months, LTV:CAC <1.5:1, Quick Ratio <2, NRR <100% for 3 quarters.
- **Rules:** do not try to fix everything at once — one primary issue, one 90-day plan, one "what success looks like" target set. **Do not scale acquisition until retention is fixed** — you will churn faster, not grow faster. Stage matters: early-stage burn is acceptable if unit economics are sound; scale-stage burn is not.

### 4. Set targets — one per metric, with a date

- Format: metric, current value (or "not measurable yet"), target, by when, and what would have to change to hit it.
- Max 5 targets per verdict. A target with no owner and no date is a wish — give it both or drop it.
- ShopExample starter targets (propose, the user confirms): order-acceptance rate ≥95%, merchant monthly churn <5%, LTV:CAC ≥3:1, CAC payback <6 months, repeat-order rate (2nd order within 30 days) ≥40%.

## Return contract

Return exactly this, nothing else:

- **metrics_table:** each metric with `metric`, `formula`, `inputs` (values + source + date), `result`, `status` (measured / estimate / not measurable yet).
- **diagnosis:** 2–4 sentences: what the numbers say, the evidence, the alternative explanation if any.
- **retention_diagnosis** (when churn was the question): the most likely of the four causes, the timeline evidence, leading signals, who to save / who to let go.
- **activation** (when onboarding was the question): activation-moment definition, time-to-value (median + tail), blockers per step, activation rate within N days.
- **usage_investigation** (when data was supplied): question, data checks, funnel/cohort/segment findings labelled Fact/Inference/Assumption, the "why" questions handed to interviews.
- **channel_table** (when channels were the question): per channel — CAC, LTV, LTV:CAC, payback, Magic Number, quality, recommendation (scale / test / kill / invest-to-learn with limit).
- **pricing_verdict** (when a price change was the question): revenue impact range, churn risk, NRR + payback effects, sensitivity analysis, recommendation (implement / test first / modify / don't change), comms plan.
- **health_scorecard** (when overall health was the question): four-dimension scores, verdict (Healthy / Moderate / Concerning / Critical), red flags, 90-day plan.
- **targets[]:** max 5, each with `metric`, `current`, `target`, `by_when`, `owner`, `what_must_change`.
- **not_measurable_yet[]:** metrics asked for with no data source, and what source would unlock them.
- **not_checked:** what this phase did not verify (e.g. costs not re-verified, cohort data missing).

## Rules

- Never invent a number. A metric with no source is "not measurable yet" — never a plausible-looking fill-in.
- Never report a single blended rate when cohorts differ (phase, neighbourhood, merchant vs customer, channel, segment). Split or say why you cannot.
- Never present an estimate as a measurement. Estimates carry their basis and their range.
- Never recommend spending more on acquisition when LTV:CAC < 1. That is the one hard stop in this skill.
- Never recommend a price rise on ARPU lift alone — churn risk and payback must be modelled first.
- ExampleApp note: it is finished — metrics work on it only if the user asks; ShopExample is the live product for this skill.
