---
name: product-manager-skills
description: "Use when the user asks for product management work — discovering what to build, prioritizing features, writing a PRD, planning a roadmap or launch, positioning and sizing a market, pricing a change, or measuring a product with SaaS metrics — for a startup or app such as ShopExample or ExampleApp. Delivers a decision-ready PRD, a scored backlog, an outcome roadmap, or a metrics verdict, never a vague feature list. Do NOT use for a single quick fact, for writing code, or for marketing copy alone."
---

# Product Manager Skills (Muse)

Turn a product idea into a decision: what problem it solves, what to build first, what "done" means, when it ships, and how success is measured. One phase at a time, one dedicated agent per phase, with a deterministic method underneath — scored prioritization, a PRD template with testable acceptance criteria, a Now/Next/Later roadmap, and metrics with formulas, not vibes.

Built from the job of deanpeters/Product-Manager-Skills (a large Claude Code prompt library of 80+ single-purpose skills). This version does **not** copy all of them: 80 loose prompts with no method, no scoring, and no verification is worse than 5 tight phases that chain together. What survives here is the core loop — discover → prioritize → specify → plan → measure — rebuilt as Muse-native phases with fixed budgets, return contracts, and gates.

## When to use

- The user asks what to build, what to build first, or whether an idea is worth building (ShopExample feature, Merchant app, ExampleApp change).
- The user asks for a PRD, product spec, user stories, or acceptance criteria.
- The user asks for a roadmap, launch plan, or release plan.
- The user asks how a product is doing: churn, LTV, CAC, retention, activation, revenue, unit economics.
- The user asks for market/competitor sizing (TAM/SAM/SOM) or positioning for a product decision.
- The user asks whether to raise a price or fee, add a tier, or change packaging — a pricing change is evaluated with churn and payback modelled first, never on ARPU lift alone.
- The user asks whether to scale, test, or kill an acquisition channel, or whether the business as a whole is healthy.
- The user asks how to plan a sprint (solo-founder capacity included), who decides what, or whether to retire a feature.

## When NOT to use

- A single quick fact — answer directly with `browser.search`.
- Writing code or building the app — use the app-development workflow / `ai-studio-workflow` instead; this skill specifies, it does not implement.
- Marketing copy, ads, or a pitch deck alone — use `marketingskills` / `startup` for those; this skill may feed them a positioning statement.
- A live price, availability, or account check — check the live source directly.

## User context (ground every run in this)

- **ShopExample** is the user's first startup: hyperlocal delivery in Dhaka, priority order fashion items → medicine → gadget accessories, everyday grocery as a starting category; shops in a user-selected 4–5 km radius, quick vs express delivery tiers. Launch Phase 1: example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan; Phase 2 Gulshan–Banani; then east Dhaka, then Mirpur/Uttara. SME grant form (in Example Person's name) targets example-port-city month 11, Gazipur month 20. Known unit economics from the Claude import: **Tk 71 income per order, Tk 49 contribution per order** — treat as the baseline to beat or verify, never as a fact to re-derive silently; if new numbers disagree, say so.
- **ExampleApp** is finished as of 15 Nov 2026 — do not propose new work on it unless the user asks.
- Stack: Vercel + Supabase; Stripe connected; Zapier connected. No Supabase/Firebase connector here — metrics that need live product data must say which source holds the data (Stripe, Supabase export, Sheets) and stop if it is not reachable.
- **Token discipline:** never pad work, never fake results, explicit stop conditions. Never claim a number, interview, or competitor fact that was not actually run or seen. Estimates are labelled estimates, with their basis.
- **Approval before any outward action:** never email, message, post, contact a user/customer/competitor, or send a survey without the user's explicit approval for that send.
- Language: product docs in English unless the user asks for Bengali. (Bengali is for HSC exam prep, not product work.)

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Discovery | `skills/discovery/SKILL.md` | Problem framing + empathy narrative, JTBD (jobs/pains/gains), interview plan with methodology + saturation rule, research synthesis, opportunity-solution tree, assumption mapping (5 risk types) + PoL probe, positioning, TAM/SAM/SOM, competitive snapshot, survey-fit decision |
| 2. Prioritization | `skills/prioritization/SKILL.md` | Framework-fit check (probe-first pre-PMF), Definition of Ready + Clarify/Split/Spike/Park, RICE + MoSCoW scoring, financial check on contribution + payback, epic hypotheses, retire check, scored backlog table, explicit trade-offs, what is cut and why |
| 3. PRD writing | `skills/prd-writing/SKILL.md` | Full PRD from the template (executive summary, strategic context, epic hypothesis, guardrail metrics): problem, users, stories, acceptance criteria, non-goals, open questions; story-splitting with the 9 Humanizing Work patterns; press-release test for major initiatives |
| 4. Roadmapping | `skills/roadmapping/SKILL.md` | Now/Next/Later outcome roadmap, launch plan with tier dial + four dates + premortem, launch metrics with triggers + 30/90/180-day reviews, release-readiness levels + seven checks, sprint plan (solo-founder capacity), decision-rights matrix |
| 5. Metrics | `skills/metrics/SKILL.md` | SaaS metrics with formulas, unit economics + capital efficiency (burn, runway, Rule of 40, Magic Number), retention four-cause diagnosis, activation design, usage-data investigation, channel scale/test/kill, pricing-change evaluation, business-health scorecard |

**Which phases run depends on the ask — never run all five by default:**

| Ask | Phases |
|---|---|
| "Should we build X / what should we build?" | 1, then 2 |
| "Prioritize this backlog / what first?" | 2 (1 only if the problem is unframed) |
| "Write a PRD for X" | 1 (light, if problem unclear) → 3; 2 if scope must be cut |
| "Roadmap / launch plan for X" | 3 (if no PRD exists, a one-page spec first) → 4 |
| "How is the product doing / is it viable?" | 5 (1–2 if the diagnosis needs a new bet) |
| "Position ShopExample / how big is the market?" | 1 (positioning + TAM/SAM/SOM + competitive snapshot) |
| "Should we raise the fee / add a tier / change pricing?" | 5 (pricing-change evaluation; 2 if it displaces backlog work) |
| "Scale, test, or kill this channel?" | 5 (channel evaluation table) |
| "Is the business healthy overall?" | 5 (health scorecard verdict) |
| "This story/epic is too big" | 3 (story-splitting step) |
| "Plan the sprint / what can we finish this week?" | 4 (sprint-planning step; solo-founder capacity for the user) |
| "Should we kill / retire this feature?" | 2 (retire signals vs hold signals) → 4 (landing place) |
| Full product cycle ("take this idea to launch") | 1 → 2 → 3 → 4 → 5, in order |

## Run contract

1. **Scope first.** Before any phase, record in one paragraph: product, user, decision to be made, and what "done" looks like. If the decision is unclear, ask one clarifying question (max 2) — never research a vague product question.
2. **Memory first.** Run `muse.memory_search` on the product/topic before searching the web. the user's own records (ShopExample model, SME grant form, launch sequence, unit economics) outrank a web guess. Contradictions with memory are flagged, never silently overwritten.
3. **Fixed budgets.** Discovery: max 5 interviews planned, max 3 web sources per competitor claim. A PoL probe costs hours to days, never weeks — if it takes longer, it is a build, not a probe. Prioritization: score every item on the same 4 RICE inputs — no item gets a score from gut feel alone. PRD: one PRD per feature/product, max 2 open questions left unresolved per section. Roadmap: max 3 items per Now/Next/Later column. Metrics: every number carries its source + date, or is labelled an estimate.
4. **Verification gates.** A PRD ships only when every user story has ≥1 testable acceptance criterion and every non-goal is named. A roadmap ships only when every Now item traces to a prioritized item. A metrics verdict ships only when each metric shows formula + inputs + source; a metric with no source is listed as "not measurable yet", never invented. A pricing change ships only when churn risk and CAC-payback impact are modelled, not only ARPU lift. A positioning statement ships only when the "Unlike" names a real alternative buyers actually consider and the differentiation has proof.
5. **No outward action without approval.** Interviews, surveys, customer contact, and stakeholder messages are planned here, sent only after the user approves the exact text and recipients.
6. **Evidence on disk.** PRDs, backlogs, roadmaps, and metrics sheets are written to `~/workspace/` (product docs the user keeps go under `~/workspace/goals/<goal-slug>/files/` when they serve a goal, e.g. ShopExample; otherwise `~/workspace/`), never left in chat alone.

## Worked examples

**Example 1 — ShopExample Merchant app PRD.** the user: "Write a PRD for the ShopExample Merchant app." Discovery (light): merchants are shop owners in the Phase 1 cluster who need to accept orders, manage stock, and get paid — JTBD: "when an order arrives, I want to accept it in under a minute so I don't lose the sale." Prioritization: RICE-scores order acceptance, stock toggle, payout view, promotions — promotions cut to Later. PRD writing: full PRD with user stories and acceptance criteria ("merchant accepts an order within 60 seconds of notification, 95% of the time"). Roadmapping: Now = order acceptance + stock toggle; Next = payout view; Later = promotions. Metrics: order-acceptance time, acceptance rate, merchant churn.

**Example 2 — "What should ShopExample build next?"** Discovery finds the riskiest assumption is not demand but merchant onboarding speed; prioritization scores onboarding automation above a new customer feature; the answer is a scored table with the cut list, not a brainstorm.

**Example 3 — "Is ShopExample viable per order?"** Metrics phase only: contribution Tk 49 on Tk 71 income (from the Claude import, flagged as needing re-verification against current costs), CAC payback and LTV formulas with ShopExample's actual inputs or "not measurable yet" where data is missing.

## Rules that never bend

- A feature without a named user and a named problem is not a feature — it is a wish. Send it back to Discovery.
- **Pre-PMF rule (ShopExample is pre-PMF):** an unvalidated idea is never ranked by RICE and never built on a score. It gets a cheap PoL probe first — hours to days, disposable, one falsifiable hypothesis with a pass/fail threshold set before testing. RICE ranks validated opportunities; probes validate unvalidated ones.
- Never score, rank, or recommend from gut feel when the scoring inputs exist — fill the table or say the input is missing.
- Label every research claim **Fact** (directly in the data, metric defined), **Inference** (your reading of what a fact suggests), or **Assumption** (believed, not shown). Never present an inference as a fact, and never present a stated intention ("I would use it") as behaviour.
- Never present a competitor claim, market size, or metric without its source and date. A search snippet is not a fact; a single source is not proof.
- Never invent user quotes, interview results, or usage data. Planned interviews are plans, not findings.
- Estimates are estimates: label them, with the basis and the range.
- Say what was not checked. Every deliverable ends with open questions / unmeasured metrics.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in sequence (discovery → prioritization → PRD → roadmap → metrics).
- `muse.memory_search` — check the user's own product context first.
- `browser.search` / `browser.open` — competitor and market research in Discovery; copy URLs verbatim, never guess them.
- `muse.read` / `muse.write` — read existing PRDs, plans, and SME grant material from `~/workspace/`; write deliverables there.
- Artifact tools — build the PRD / roadmap / metrics sheet as a document when the user asked for a file.
- `deep-research` — hand off to it only when Discovery needs a full sourced market/competitor report; this skill's own Discovery is the light default.
- `startup` — hand off for business-plan, pitch, and financial-model work; this skill owns the product decisions that feed them.
