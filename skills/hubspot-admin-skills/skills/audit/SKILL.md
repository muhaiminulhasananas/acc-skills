---
name: audit
description: "Use when starting a CRM cleanup, onboarding a new portal, or running a quarterly health check: run the read-only HubSpot portal audit, grade each dimension A-F, and return a prioritized prescription of fixes. Do NOT use to change anything in the portal, to send email, or to audit a portal whose connection and portal type are unverified."
---

# Audit (HubSpot Admin, Phase 2)

Your job: run a full read-only diagnostic of the HubSpot portal and return a graded report that prescribes exactly which fixes to run, in what order, with real record counts. You change nothing. You send nothing.

## What you receive

The connect-phase return (path, portal name, sandbox vs production, scopes). If Phase 1 has not run, stop and say so — never audit a portal whose connection and type are unverified.

## Steps

### 1. Choose the scope — one engine, three lenses

| Scope | Runs | Report file |
|---|---|---|
| `full` (default) | shared + marketing + sales | `reports/hubspot-audit-{date}.md` (+ JSON twin) |
| `marketing` | shared + marketing | `reports/hubspot-marketing-audit-{date}.md` (+ JSON twin) |
| `sales` | shared + sales | `reports/hubspot-sales-audit-{date}.md` (+ JSON twin) |

Use `full` when the user owns the whole portal; hand a team the scoped audit when they own only one side. Shared dimensions run under every scope, so two scoped audits of the same portal agree on the numbers they have in common.

### 2. Run the read-only audit

Run the audit script from the user's project directory so `.env`, `data/`, and `reports/` resolve there (scripts carry PEP 723 inline metadata; run with `uv run`). The script is read-only: it counts with the Search API and grades — it never writes.

```bash
uv run scripts/audit_portal.py              # full
uv run scripts/audit_portal.py --scope marketing
uv run scripts/audit_portal.py --scope sales
```

If no script is available (no clone of the original repo, no local copy), do the audit by hand with the same dimensions below, using MCP lookups and `query_crm_data` for counts — and say plainly in the report that it was a manual audit, not the scripted engine. Never claim the script ran when it did not.

### 3. Dimensions — what to measure

**Shared (every scope):** Database Size (contacts, companies, deals — not graded); Owner Health (unowned contacts/companies, records owned by deactivated owners — graded on unowned + orphaned); Company Data Completeness (missing domain, industry, country — graded on missing domain); Duplicates (flag for merge-duplicate-companies — not graded, exact scans need full pagination).

**Marketing:** Email Deliverability (marketing contacts, hard bounces, global unsubscribes, 3+ bounces, never emailed — graded on hard bounces + unsubscribes); Contact Data Completeness (missing email, lifecycle stage, company, industry, country, job title — graded on missing lifecycle stage); Engagement Health (opened in 90 days, never opened, last open over a year ago, customers at the wrong lifecycle stage — graded on never opened); List, Workflow & Form Health (totals, active vs inactive — not graded).

**Sales:** Pipeline Configuration (pipelines, deals per pipeline, empty pipelines, pipelines with more than 10 open stages — graded on empty + bloated); Deal Data Quality (open deals missing amount, close date, owner, or associated contact; closed-lost with no loss reason — graded on missing amount + close date); Pipeline Hygiene & Velocity (open deals with no activity in 60+ days, close dates in the past, no next activity; 90-day win rate — graded on stale + past-due); Sales Ownership & Handoff (open deals owned by deactivated owners; SQL/Opportunity contacts with no owner or no deal — graded on orphaned deals + unowned sales-stage contacts); Activity & Follow-up (open and overdue tasks; leads and unowned leads — graded on overdue tasks).

Thresholds (stale-deal window 60 days, win-rate window 90 days, stage limit 10) belong in one configuration block at the top of the script or the top of your working notes — never scattered through the run. Name them as the original does: `STALE_DEAL_DAYS` (60), `WIN_RATE_WINDOW_DAYS` (90), `MAX_STAGES_PER_PIPELINE` (10). Tune the stale window to the sales cycle before reading the grades: 60 days is strict for enterprise deals and generous for transactional ones.

**Reading the marketing lens:** start with what is billed but unreachable (hard-bounced and globally unsubscribed contacts still marked marketing are pure cost — P0 for a reason). Separate "never emailed" from "never opened": never emailed is often fine (sales-owned contacts, recent imports), while never opened after many sends is a ghost contact and a deliverability liability. Check Apple Mail Privacy Protection before trusting opens — machine opens inflate open-based engagement, so use clicks as the engagement signal when deciding who to sunset. Read completeness against how the user segments: a missing job title only matters when he segments or scores on it. Treat asset counts as a prompt, not a verdict — whether 300 lists is sprawl depends on the team; the cleanup skills do the per-asset analysis. The marketing audit does not cover campaign/channel performance, content/SEO, or consent/legal basis — it counts unsubscribes, it does not assess whether the consent model is compliant.

**Reading the sales lens:** past-due close dates come first — an open deal with a close date in the past is wrong by definition. Stale is a conversation, not a deletion: no logged activity in 60 days can mean a dead deal or a rep who does not log — check a sample (MCP is good for this) before deciding; the fixes differ. Missing amounts skew weighted pipeline more than missing deals — a deal with no amount contributes zero to every weighted report, so make amount conditionally required from the stage where it should exist. Orphaned open deals are P0. Handoff gaps (SQL/Opportunity contacts with no owner, Opportunity-stage contacts with no deal) usually have their root cause on the marketing side — share those two rows with marketing ops. Loss reasons are the cheapest win/loss data available: when most closed-lost deals have none, make the property required on the Closed Lost stage. Win rate is context only and does not affect any grade. Forecast accuracy and time-in-stage are not available by API (UI forecast and pipeline reports own them); forecast submissions are readable by API on Sales Hub Professional and above (`crm.objects.forecasts.read`). Sequences cannot be audited with an account-level token (the Sequences API needs user-level authentication). Per-owner breakdowns are a deliberate omission — the audit measures data quality, not people; add them only when the team has agreed how they will be used. Prevention matters more than cleanup here: required properties per deal stage, pipeline rules that restrict skipping stages and backward movement, and a workflow that creates a task for the owner when an open deal has had no activity for the stale window — all three are configured in the HubSpot UI.

### 4. Grade with the fixed rubric

| Grade | Meaning | Criteria |
|---|---|---|
| A | Healthy | < 5% of records affected |
| B | Minor issues | 5–15% |
| C | Needs attention | 15–30% |
| D | Significant problems | 30–50% |
| F | Critical | > 50% |
| ? | Unknown | The metric could not be read |

Treat the grade as a starting point: a portal with 40 open deals and 3 stale ones is in a different place than one with 4,000 and 300, even though both grade B. Say the absolute counts next to every grade.

### 5. Build the prescription — every finding names its fix

The report opens with a prioritized prescription: every metric with a non-zero count that maps to a fix becomes one row, each fix appears once, ordered by priority (P0 first) then record count. P0 = billing, compliance, or deliverability risk (no-email contacts, hard bounces, unsubscribes, deactivated owners). P1 = data quality that blocks selling (stale deals, missing amounts). P2 = maintenance (list/form/workflow sprawl).

Add judgment the script cannot: which findings share a root cause, which are expected for this business (e.g. ShopExample rider contacts legitimately have no email — flag that before prescribing deletion), and what order respects dependencies (enrichment before scoring, ownership before routing, company data before ICP tiers).

### 6. Handle gaps honestly

- If the audit reveals a problem **no existing skill covers**, tell the user clearly: "This audit found an issue that isn't covered by any existing skill: [description]." Offer to create a new skill for it on the spot — and only with his approval. Never silently expand scope.
- **API usage check (audit-api-usage):** if the portal's stack still calls legacy v1–v4 endpoints or a legacy private app, flag it: v4 support ends 30 March 2027, v1–v3 enforcement lands September 2027. The fix is migration, not another audit run. See the full method below — it is a separate audit in its own right, run every 6 months.

### 6b. Audit API usage — the 2027 migration check

HubSpot replaced semantic versioning (v1–v4) with date-based versions in March 2026 (`/2026-09/`-style paths, March and September releases, at least 18 months of support each, immutable versions). Two clocks run now: v4 loses support 30 March 2027; v1–v3 have been unsupported since 15 September 2026, with enforcement in September 2027. Separately, legacy private apps are retiring in favour of service keys (creation disabled 26 October 2026 for existing accounts, 28 September 2026 for new ones; existing apps keep working and must migrate by September 2027; service keys are bearer tokens with no webhooks — an integration that needs webhooks needs a projects-based app, not a service key). The legacy v1 OAuth API is deprecated too. Re-check sunset dates before quoting them — HubSpot has moved them before.

- **Build the caller inventory** (owner, what it does, endpoints/versions used) from: legacy private apps and service keys (Settings → Integrations → Private Apps / Service Keys; each legacy app's **Logs** show the exact request paths — the ground truth, because code greps miss dynamically-built URLs); connected/marketplace apps (note each vendor — certified apps are being pushed to migrate, confirm with the vendor for anything business-critical); internal codebases (grep for `api.hubapi.com/[a-z-]+/v[0-9]`, `/contacts/v1`, `/email/public/v1`, `hubapi.com/automation/v[23]`); middleware (Zapier, Make, Workato, n8n — platform-managed connectors migrate on the vendor's schedule, custom HTTP steps inside them do not, check those by hand); account-wide API usage (`GET /account-info/v3/api-usage/daily` — confirms how much traffic flows, not which versions).
- **Classify every caller:** Red = v1/v2 endpoints (`/contacts/v1/`, `/email/public/v1/`, forms v2) or legacy OAuth v1 — migrate now (Contact Lists v1 returns 404 since 30 April 2026; Pipelines v1 sunsets 4 December 2026). Amber (v4) = `/v4/` endpoints — supported until 2027-03-30. Amber (v3) = `/v3/` endpoints — already unsupported, still working, migrate to `2026-09` paths before September 2027. Amber (app) = runs on a legacy private app token, whatever it calls — move to a service key before September 2027. Green = date-based paths with a service key or projects-based app, or vendor-managed and confirmed migrating.
- **Migration notes:** usually mechanical — same resources, new path shape (`/crm/v3/objects/contacts` → `/crm/objects/2026-09/contacts`), sometimes renamed fields; test each endpoint rather than assuming, and batch the work per codebase, not per endpoint. Test writes in particular: from `2026-09`, a create or update that omits a property an admin marked required is rejected with `MISSING_REQUIRED_PROPERTY` or `MISSING_CONDITIONAL_REQUIRED_PROPERTY` — an integration that wrote sparse records through v3 starts failing after migration unless it sends those properties. If an integration uses an official HubSpot SDK, the SDK's major version determines which API version it calls — check the SDK changelog, not the code. "Unsupported" means no fixes or guarantees, not an instant shutoff — do not treat "it still works" as "we're fine".
- **This skill's own scripts are amber** (they target `/crm/v3/`, `/marketing/v3/`, `/automation/v4/`, except the deal-cleanup scripts which already use `2026-09`). Say so in the report; the migration list includes the toolkit itself.

## API technical notes (do not get these wrong)

- **Null checks:** use `NOT_HAS_PROPERTY` — HubSpot stores "never happened" as an absent property, not 0 or an empty string.
- **Counting:** the Search API's `total` is exact even past the 10,000-result paging cap. Paging through more than 10,000 records requires segmenting the query (e.g. by create-date range).
- **Search limits:** 5 requests/second, 5 filter groups per query, 6 filters per group. Pace under the limit.
- **n/a is not zero:** a metric that cannot be read (missing scope, hub not purchased) shows `n/a` and grades `?`. Fix the scope and re-run; never read it as clean.
- **Deactivated owners:** the Owners API only returns them with `archived=true`.
- **Open deals:** filter `hs_is_closed = false` — works across every pipeline regardless of stage names.
- **Marketing contact status:** `hs_marketable_status` is readable and filterable but read-only via API.
- **Not available by API:** per-email open/click rates (marketing email statistics API or UI), forecast accuracy and time-in-stage (UI forecast and pipeline reports). Say so when asked; do not invent numbers.

## Report structure

```markdown
# HubSpot CRM Audit Report
**Date:** YYYY-MM-DD — **Scope:** full — **Portal:** <name> (SANDBOX/PRODUCTION)

## Executive Summary
| Dimension | Lens | Grade | Records affected |

## Prescription
| # | Fix | Why | Records | Priority |

## 1. Database Size
...one section per dimension, each a Metric | Count | % table...

## What I did not check
<everything out of scope or unreadable, with why>
```

Save the markdown report plus its JSON twin (same name, `.json`) under `reports/` — the phased plan (Phase 5's planning step) reads the JSON twin. Present the ordered prescription to the user grouped by urgency, highlight the top 3 most critical findings, flag anything with no matching fix, and end with: run the phased plan next, or jump straight to the first prescription item — his call, per item.

## Return schema

```markdown
## Audit — result
- Report: <path to reports/hubspot-audit-{date}.md> (+ JSON twin)
- Scope: full / marketing / sales — Date checked: <date>
- Grades: <dimension: grade (count)>
- Prescription: <numbered P0/P1/P2 list with counts>
- Top 3 findings: <...>
- Uncovered issues: <none, or description + offer to build a skill>
- What I did not check: <...>
```

## Rules that never bend

- Read-only. This phase never creates, updates, archives, or deletes anything.
- Never re-derive counts by hand when the report exists — the report and its JSON twin are the source of truth.
- Never present a grade without its absolute count, and never present `?` as clean.
- Never claim the script ran when the audit was manual.
