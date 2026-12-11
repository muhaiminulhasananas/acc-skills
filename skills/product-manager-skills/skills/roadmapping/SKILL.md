---
name: roadmapping
description: "Use when a PRD or a prioritized backlog needs a plan — a Now/Next/Later outcome roadmap, a launch plan, or a release-readiness check. Every Now item traces to a prioritized Must, every outcome is measurable, and every launch carries a gate to expand and a rollback plan. Returns a roadmap file plus a launch checklist, never a date list with no owner or no proof."
---

# Roadmapping (Product Manager Skills, Phase 4)

Your job: turn a PRD and a scored backlog into a plan — what ships when, in what order, and how the launch is judged. You do not re-prioritize or rewrite the PRD. You return a roadmap file and a launch/readiness checklist.

## What you receive

The PRD (or a one-page spec if no PRD exists — write that first via prd-writing, do not roadmap a vague idea), the scored backlog, and any hard constraints (deadline, launch phase, SME grant submission date, team size).

## Steps

### 1. Build the outcome roadmap — Now / Next / Later

- Format is **Now / Next / Later**, not dates pretending to be certain. Each column holds **max 3 items**.
- Every item is an **outcome**, not a feature: "Merchants accept 95% of orders within 60 seconds" — not "Build accept button". The feature that delivers it sits underneath, traced to its PRD story.
- **Traceability gate:** every Now item must trace to a Must item in the scored backlog. A Now item with no Must behind it is removed or demoted — say which.
- Each item carries: outcome (measurable), owner, and the metric that proves it (from the PRD §8 table).

| Column | Meaning | Example (ShopExample) |
|---|---|---|
| **Now** | This release / this phase | Merchant order acceptance + stock toggle (Phase 1 cluster) |
| **Next** | The release after, once Now's gate passes | Payout view; customer order tracking |
| **Later** | Explicitly deferred, with the condition to pull it forward | Promotions module — when merchant retention ≥80% over 3 months |

- Themes: group Now/Next items under at most 3 themes (e.g. "Merchant trust", "Delivery speed", "Getting paid"). A roadmap with no themes is a pile.

### 2. Sequence against real constraints

- ShopExample launch sequence is fixed context: Phase 1 example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan → Phase 2 Gulshan–Banani → east Dhaka → Mirpur/Uttara. A roadmap item that only serves a later phase cannot sit in Now.
- Dependencies first: an item that needs another item (e.g. payouts need order history) is sequenced after it, even if its RICE score is higher — flag the reorder and why.
- Hard dates (SME grant submission 30 Nov 2026, HSC exams 30 Nov 2026) are constraints, not roadmap columns: if a date collides with the user's exams, say so and propose the shift.

### 3. Launch plan (per Now release)

**Right-size the launch first — the tier dial.** Not every launch deserves the same effort:

| | Tier 1: Full | Tier 2: Standard | Tier 3: Light |
|---|---|---|---|
| Typical launch | New product/app, new market, new business model, large revenue at stake | Significant new feature or variant, adjacent segment | Small feature, copy change, internal tool |
| Functions engaged | All (product, eng, support, comms, partners) | Most, lighter depth | Release note + internal notice |
| Gates | Formal go/no-go (often two: order intake, first delivery) | One gate | None unless compliance is touched |
| ShopExample example | Phase 1 launch in example-city cluster | Merchant app v1 to 10 Phase 1 shops | Stock-toggle wording fix |

Name the tier and say what a lighter tier would leave uncovered; let the user move it. A small variant given the 120-row platform checklist gets ignored; a platform launch given ten rows ships under-prepared.

**Four dates, not one.** Name all four and make the gap between each a deliberate choice: **announce** (customers hear about it), **order opens** (they can buy/order), **first delivery** (first real order fulfilled), **full support** (support trained, runbook live). For ShopExample Phase 1: announcing weeks before the first delivery is possible means merchants hear about orders they cannot yet take — set the gaps on purpose, work backward from the fixed date, and name the lead times on the critical path (rider onboarding, shop onboarding, payment setup).

For each Now release, write:

- **Audience:** who gets it first (e.g. 10 Phase 1 merchants, named segment — never "everyone").
- **Gate to expand:** the metric + threshold that must pass before the next group gets it (e.g. "acceptance rate ≥90% over 50 orders, zero payout errors").
- **Rollback plan:** what happens if the gate fails (e.g. "revert to phone-call order confirmation for that merchant").
- **Comms:** who is told what, when — draft text only; the user approves before anything is sent.
- **Launch metrics:** the 3–5 metrics from the PRD that judge this launch (see Metrics phase for definitions).
- **Owners are people, not departments.** Every row needs a named person who has agreed to the date. A row the owner has not agreed to is a wish — mark it At risk. "Marketing" is not an owner.

**Premortem (Gary Klein).** Before the plan is approved, imagine the launch has already failed and explain why — in writing, with the function owners. Every failure story becomes a checklist row, a mitigation, or an accepted risk with an owner. A premortem that changes nothing in the plan was theatre; if the plan is word-for-word the same afterwards, run it again with the owners in the room.

### 3b. Launch metrics — how you will know the launch worked

A launch judged on revenue alone is judged too late. Define 8–12 metrics across four categories, mixing leading (early warning) and lagging (result) indicators, each with baseline + target + source + owner:

| Category | Answers | Leading examples (ShopExample) | Lagging examples (ShopExample) |
|---|---|---|---|
| **Adoption** | Are customers buying and using it? | Trials started, first order placed, merchants onboarded | Active customers after 30 days, repeat orders |
| **Commercial** | Is it making money as planned? | Orders vs plan, price realisation (fees actually collected) | Revenue vs plan, contribution per order, win rate vs Foodpanda |
| **Operational** | Can we deliver and support it? | On-time delivery %, first-time-right setup, support first-response time | Refund cost, tickets per order, failed deliveries |
| **Customer** | Are they satisfied, and will they say so? | Satisfaction at onboarding, issues in the first weeks | Satisfaction at 90 days, referral willingness, churn |

- **Decision triggers, agreed in advance:** for each metric, three ranges — stay / adjust / escalate — with the owner and the likely response for the last two, and the minimum data points before a trigger fires. A response decided in the review meeting is a rationalisation; triggers written after the results are theatre.
- **Reviews at 30, 90, and 180 days:** 30 days asks "is the launch running?" (leading + operational signals); 90 days asks "is it working?" (adoption + commercial); 180 days asks "does it last?" (retention + referrals). Each review runs as Expected vs Actual vs Why the gap vs What changes (one owned action, or "no change") — never a slide read-out that quietly restates "expected" to match the result.
- **Sell-in is not demand:** partner/shop sign-ups or seats bought but never used are not adoption. Count sell-through (real orders, real active merchants), not intake.
- **Handover:** state when launch metrics hand over to the ongoing product metrics (Metrics phase) and who keeps the dashboard running after the last review.

### 4. Release-readiness checklist

**Right-size the check — the level dial.** Blast radius (how many people it reaches) and reversibility (how fast and cleanly it can be undone) set the level:

| | Level 1: Light | Level 2: Standard | Level 3: Heavy |
|---|---|---|---|
| Typical release | Small, reversible, narrow (copy, minor UI, internal tool) | A normal feature to real customers | Billing, security, data migrations, payments |
| Checks | Tested, rollback known, one owner | + staged rollout, monitoring, support briefed | + formal go/hold, rehearsed rollback, incident owner, comms ready |

A copy change given a full sign-off teaches the team to skip the process; a billing change given a light check ships the risk.

**The seven checks** (walk each one; record the state; mark anything unconfirmed):

1. **What changes** — plain description, and what does *not* change.
2. **How it was tested** — what, in what environment, and what was *not* tested.
3. **Rollout** — staged (e.g. 1% → 10% → all) or all at once, and why.
4. **Monitoring** — what is watched, and who is assigned to watch it (monitoring nobody watches is found by customers).
5. **Rollback** — the method, and whether it has been *rehearsed*. "We can always roll back" is an intention, not a rollback — the first time it is tried must not be during the incident.
6. **Support** — support briefed, runbook live, escalation path tested.
7. **Comms** — who is told what, when; exact text approved by the user.

**Go / hold criteria are agreed before the status is known:** what counts as must-pass (tests green, rollback rehearsed) and what is watch-only. A go/hold made after looking at a mixed picture gets talked into "go". Hold is a valid verdict — report it with the open items and owners.

The release ships only when every box is checked or explicitly waived by the user:

- [ ] Every Must story's acceptance criteria pass (PRD gate).
- [ ] Rollback plan written and rehearsed (or stated as "no rollback possible — approved risk").
- [ ] Metrics source exists (the table/query that produces each launch metric — if it does not exist, the metric is "not measurable yet").
- [ ] Support path named (who a merchant/customer contacts when it breaks).
- [ ] Comms approved by the user (exact text, exact recipients).
- [ ] No unresolved P0 open question from the PRD §11.
- [ ] Not released at the worst time (Friday afternoon, a customer's peak week, the day before the user's HSC exam) — or the timing risk is named and accepted.

### 4b. Sprint plan — what can actually be finished (solo-founder version for the user)

ShopExample has a team of one plus a builder. Sprint planning still applies — the capacity math matters more, not less, with HSC exams on 30 Nov 2026.

1. **Goal first.** Write the sprint goal *before* picking work, as one sentence about an outcome someone outside the team would recognise: "A Phase 1 merchant can accept an order in under a minute without help." A sprint that is a ticket list ("complete tickets 101–118") cannot trade scope for outcome — every drop reads as failure.
2. **Capacity from reality.** Available focused hours, not headcount × days: start with the user's week, subtract HSC study/exam time, leave, recurring meetings, support rotation, and review time, then apply a focus factor (0.6–0.7 is honest for a solo founder). Check against the last three sprints if they exist.
3. **Hold slack.** Keep ~20% of capacity unallocated — every sprint absorbs the unplanned (a production bug, a merchant escalation, a blocked item, someone out sick). 100% allocated means any surprise breaks the sprint and trust in planning.
4. **Select the work.** From the prioritized backlog, only what serves the goal, in priority order, until capacity minus slack is reached. Each item must be Ready (see Prioritization step 1). Mark stretch items as stretch.
5. **Name risks and dependencies.** For each: owner, date it is needed by, and the fallback if it slips. A sprint depending on something nobody owns stalls on day six.
6. **Confirm the commitment.** the user states aloud whether he believes the plan. Carryover is abnormal — a third of the work carrying over every sprint means the plan is fiction; say so and re-plan smaller.

### 4c. Decision rights — who decides what (DACI)

Decisions stall or get reopened when nobody wrote down who decides. Pick the 5–8 decisions that hurt (not everything), and for each name exactly one accountable person — if two people are both accountable, split the decision into two:

| Decision | Accountable (ShopExample default) | Consulted | Informed |
|---|---|---|---|
| What goes on the roadmap | the user | Builder, (Example Person where it affects the SME grant plan) | Example Reviewer |
| Pricing and delivery-fee rules | the user | — | Example Person |
| Requirements and scope | the user | Builder | — |
| Launch go / no-go | the user | Builder, support path owner | Example Person |
| SME grant form / legal submission | Example Person (applicant of record) | the user, Example Reviewer | — |
| Customer-specific commitments | the user | — | Builder |

- **Decide vs input vs veto:** consulted means input is heard before the decision, not that they agree; veto is rare and named explicitly when it exists. A consulted party blocking a decision it cannot make is a stall — escalate.
- **Forums and escalation:** each decision needs a place and a rhythm (a weekly product review for roadmap/scope; a launch forum for go/no-go). Disagreement goes to a named person within a named number of days, with the material — without escalation, disputes simmer until someone goes around the process.
- **Decision log:** one line per significant decision — what, who decided, when, on what evidence, what it supersedes. It ends relitigation ("we decided this on 14 Nov, here is why").

## Return contract

Return exactly this, nothing else:

- **roadmap_path:** the file path written (roadmap table + themes + traceability).
- **roadmap:** Now / Next / Later table, max 3 items per column, each with `outcome`, `feature`, `traces_to` (backlog rank + PRD story), `owner`, `proving_metric`.
- **launch_plan:** per Now release — tier, four dates, audience, gate to expand, rollback plan, comms (draft), launch metrics, premortem findings.
- **launch_metrics:** 8–12 metrics across Adoption / Commercial / Operational / Customer, each with baseline, target, source, owner, and stay/adjust/escalate triggers; 30/90/180-day review plan.
- **readiness_check:** level (Light/Standard/Heavy) + the seven checks + the 7 boxes, checked / failed / waived, with reasons.
- **sprint_plan** (only when asked): goal, capacity math, slack, selected work, risks with fallbacks.
- **decision_rights** (only when asked): the 5–8 decisions, one accountable person each, forums, escalation, log.
- **sequencing_notes:** dependencies reordered, phase constraints applied, date collisions flagged.
- **not_checked:** anything this phase could not verify (e.g. builder estimate, metric source not yet built).

## Rules

- Never roadmap a vague idea. No PRD/spec → send it to prd-writing first.
- Never put more than 3 items in a column. A roadmap with 8 "Now" items is a backlog wearing a roadmap's clothes.
- Never present a date as a commitment the builder has not confirmed — Now/Next/Later is the commitment format; dates are estimates, labelled as such.
- Never send launch comms. Drafts only; the user approves the exact text and recipients.
- If the readiness gate fails, the release does not ship — report the failing box and what would fix it, do not wave it through.
