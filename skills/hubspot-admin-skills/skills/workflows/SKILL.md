---
name: workflows
description: "Use when the user wants HubSpot automation: build a hygiene, suppression, lifecycle, or bounce workflow, or export all workflows to versioned JSON — always created disabled, reviewed in the UI, and approved before enabling. Do NOT use to enable a workflow in the same turn it was created, or to send automated outreach without its own approval."
---

# Workflows (HubSpot Admin, Phase 4)

Your job: build one HubSpot automation workflow (or export the whole workflow estate to versioned JSON) under the 4-stage pattern. Workflows are created **disabled**, reviewed in the HubSpot UI, and enabled only on the user's explicit approval.

## What you receive

The audit prescription or a named workflow request, plus the connect-phase return. If the portal is production and the workflow has not been tested on a sandbox first, stop and say so.

## The approval gate — this phase lives under it

- Creating a workflow is a change: present the full design (trigger, actions, branches, who gets notified) and wait for explicit per-use approval before creating it.
- **Enabling is a second, separate approval.** Creation and enabling are never bundled into one yes. The workflow is created disabled; the user reviews it in the UI; only then does it get turned on.
- **No automated outreach without approval.** Any branch that sends an email, notification, or message to a contact or a customer must be named in the design and approved on its own. Internal admin notifications (e.g. "contact has no company") are still called out, not smuggled in.
- Warn about account/ToS risk: a workflow that auto-enrolls every new contact and writes to records can misfire at scale. Name the blast radius (which contacts enroll, what changes) and the safer alternative (sandbox test, narrow enrollment, manual review) before proceeding.

## Steps — the 4-stage pattern

### Stage 1: Plan

1. Confirm the design with the user: trigger, each action, each branch, re-enrollment on or off, who receives any notification.
2. Confirm prerequisites: Marketing Professional plan or higher for workflow skills; `automation` scope on the service key; workflow creation permissions.
3. Confirm dependencies run first: company enrichment before a workflow that copies company fields; ownership fixed before a workflow that routes by owner.

### Stage 2: Before

Inventory existing workflows (names, states) and check for name collisions. Export the current workflow estate to versioned JSON first (see Workflows-as-Code below) — that export is the rollback baseline.

### Stage 3: Execute

**API status — verify before asserting:** HubSpot documents the Workflows API as **beta** and subject to change. The date-based beta path is `/automation/v4/2027-03-beta/flows`; scripts still call the unversioned `/automation/v4/flows` path, which v4's end of support on 30 March 2027 also covers. Creating workflows disabled and reviewing them in the UI is what makes a beta API acceptable here. If a create call starts failing, fall back to the manual UI build below — check developers.hubspot.com first rather than guessing a new path.

**Option A (primary):** run the scripts (`before.py` → `execute.py` → `after.py` with `uv run`), which create the workflow **disabled** via the API. Then extend it in the UI with anything the API cannot express.

**Option B:** build the whole workflow manually in the UI (HubSpot → Automation → Workflows → Create workflow, contact-based, start from scratch) following the design step by step.

**What the API cannot express (UI steps):** copy-from-associated-object actions (copy company name/industry from the associated company) have no documented v4 action fields — add them in the UI during review, or build the action once in the UI, `GET /automation/v4/flows/{flowId}`, and extend the script with the exact field shapes the portal returns. Notification branches depend on portal-specific recipients — set them in the UI.

### Stage 4: After

Run the after-check (workflow exists, state = disabled, as designed). Then test with a synthetic contact: create a test contact, confirm the expected enrichment and branching, create a test contact with no company association, confirm the admin notification fires after the configured delay. Check workflow history for errors in the first 24 hours. Present results; enabling still waits for the user.

### Rollback

Turn the workflow off in HubSpot → Automation → Workflows. Contacts already enriched keep their values — no destructive changes to undo. If lifecycle stages were set incorrectly, use the Search API to find contacts created after the activation date and reset them to the correct stage. The versioned JSON export (below) restores the previous workflow estate.

## The workflow builders

Every builder decomposes its design into small linear flows the beta API expresses cleanly — never force a nested design through it. All workflows are created with `isEnabled: false`. The scripts use documented v4 action types (`0-5` set property; `0-31` set marketing contact status, with automatic fallback when a portal rejects its undocumented field shape). When a filter shape is rejected, build the workflow once in the UI, `GET /automation/v4/flows/{flowId}`, and adapt the script to the exact shapes the portal returns. Copy-from-associated-object actions and internal-notification actions have no documented v4 field shapes — add them in the UI during review (notification recipients are portal-specific).

| Workflow | Design (API path) | Config | Notes |
|---|---|---|---|
| New-contact hygiene | One contact-based flow: trigger contact created with lifecycle stage unknown; action set stage = Lead (only when empty); 5-minute delay; branch: company still unknown → notify admin. Copy company name + industry from the associated company in the UI (no documented v4 fields). | Re-enrollment: each contact goes through once. | Imported contacts fire the trigger — exclude imports via a list filter when imports carry their own data. Copy actions silently fail with no company association; the branch handles notification. Multiple associated companies: copies from the primary only. |
| Engagement suppression (sunset) | **Two linear workflows, not one nested branch.** Tier 1 — Flag for Re-engagement: enrollment = last open older than the sunset window (or never) AND email known AND not globally unsubscribed AND `engagement_flag` unknown; action set `engagement_flag` = "re-engagement sent". Tier 2 — Suppress Non-responders: enrollment = flag = "re-engagement sent" AND still no open/click after sunset + re-engagement windows; actions set flag = "suppressed" + set non-marketing. The script creates the `engagement_flag` dropdown property when missing. | `SUNSET_DAYS` = 180 (typically 120–270), `REENGAGE_DAYS` = 30 (typically 21–45). | Suppression is the last step, never the first: Tier 1 re-engages (a 1–2 email "Still interested?" series) before Tier 2 suppresses. Add the "enroll in re-engagement sequence/email" action to Tier 1 in the UI (email/sequence IDs are portal-specific); add set-marketing-status to Tier 2 when the script reports it omitted it. The single-workflow manual design uses re-enrollment OFF and an optional goal (open/click exits early). Tune: shorten the sunset window to 90–120 days for aggressive deliverability improvement; lengthen the re-engagement window to 45–60 days when email cadence is low. Exclude recent customers (lifecycle = Customer or a closed-won deal in the last 12 months). After: spot-check 10–20 contacts, monitor deliverability weekly for the first month, track how many re-engage vs get suppressed and change the sunset window. A re-engagement email/sequence must be ready *before* building. |
| Lifecycle progression | **Four linear workflows, one per transition.** Lead → MQL: score property ≥ threshold AND stage = Lead. MQL → SQL: `engagements_last_meeting_booked` known AND stage = MQL. SQL → Opportunity: `num_associated_deals` ≥ 1 AND stage = SQL. Opportunity → Customer: `hs_current_customer` = true AND stage = Opportunity. | `LEAD_SCORE_PROPERTY` = the score property's internal name (post-2025 tool generates one per score — find it under Settings → Properties; never the retired `hubspotscore`); `MQL_SCORE_THRESHOLD` = 50 (typically 40–60 on a 0–100 scale, revisit after 30–60 days). Re-enrollment OFF everywhere. | `hs_current_customer` is the read-only system property HubSpot introduced in June 2026 marking contacts of a current customer — a cleaner signal than inspecting associated deal stages. Stages move forward only — never regress a stage automatically; a deal-lost regression needs a separate regression workflow. Score decay may drop a contact below the MQL threshold after promotion — that is fine, the stage will not regress. With multiple deals the Opportunity → Customer flow fires when *any* associated deal is closed-won. Enable one workflow at a time, watching the first enrollments; test each with a test contact (change the score / book a meeting / create a deal / close a deal); verify no contact enrolls in two progression workflows at once; after one week review history for stuck contacts and unexpected volumes. |
| Bounce monitoring | **Three linear workflows, not one nested branch.** (1) Hard Bounce Suppression: enrollment = `hs_email_hard_bounce_reason_enum` known; actions set `email_health_flag` + set non-marketing. (2) Suppress at N+ Bounces: enrollment = `hs_email_bounce` ≥ suppression threshold, re-enrollment ON; action set non-marketing. (3) Flag for Review at M+ Bounces: enrollment = `hs_email_bounce` ≥ review threshold, re-enrollment ON; action set `email_health_flag` (feeds the weekly bounced-contacts review). The script creates the `email_health_flag` property when missing. | `SUPPRESSION_THRESHOLD` = 2 (commonly 2–3), `REVIEW_THRESHOLD` = 3 (commonly 3–5). | Add the internal-notification actions in the UI (hard-bounce alert, review alert — recipients are portal-specific), and add "Set marketing contact status" manually when the script reports it omitted it. After: check workflow history after the first week of email sends. Weekly review of flagged contacts: is the email domain still active (quick MX check)? known customer or high-value contact? bounce recent or historical? Delete invalid domains or clearly fake emails; keep suppressed when the domain is valid but soft bounces repeat; clear the flag after review. |

**Nested branches:** decompose nested branch designs into small linear flows the API expresses cleanly — never force a nested design through the beta API.

**Breeze AI is not a substitute here:** it creates event-based (OR) triggers and cannot create "is unknown" conditions, copy-from-association actions, or re-enrollment rules.

## Workflows-as-Code (export, diff, restore)

HubSpot has no workflow recycle bin — this is the replacement:

1. **Export** every workflow to versioned JSON (`data/workflow-exports/<YYYY-MM-DD>/` in the project directory, one `flow-<flowId>.json` per workflow plus a `manifest.csv` with flowId, name, type, isEnabled, revisionId, file). The export lists flows via `GET /automation/v4/flows`, fetches full definitions via the batch read endpoint (`POST /automation/v4/flows/batch/read`, falling back to per-flow GETs), and handles 429s with backoff. A 403 means the Automation API needs the `automation` scope and a plan tier that includes workflows.
2. **Diff** exports over time to see what changed, when, and by whom (`diff -u` between dated exports — timestamps and revision IDs always differ; meaningful changes show up in `actions` and `enrollmentCriteria`).
3. **Restore** a workflow from its backup JSON when one is broken or deleted: `restore.py <export-file.json>` strips server-assigned fields (`id`, `revisionId`, timestamps), renames the flow with a "(restored)" suffix to avoid collisions, and creates it **disabled** after a typed `RESTORE` confirmation. Review it in the UI, verify enrollment criteria and actions against the original, then rename and enable.
4. Run the export **before** any workflow change (it is the Before baseline) and after (it is the After verification). Export cadence: before any workflow cleanup (mandatory — see Phase 5), after building new workflows, and monthly.

**Gotchas that decide whether a restore works:** updating a workflow in place requires the current `revisionId` and `type`; a stale revision is rejected, and any field omitted from the body is removed from the workflow — omitting an action deletes it (restore sidesteps both by creating a new flow). Deleted workflows are not restorable through the API (HubSpot Support can sometimes recover one) — an export taken beforehand is the only restore path the user controls. Some actions round-trip imperfectly (copy-from-associated-object, notification recipients) — the restore script reports per-action errors; add rejected actions in the UI. v3 workflow IDs are not v4 flow IDs (mapping endpoints exist for migration); new tooling uses v4 exclusively, v3 is legacy. Reading workflows that use sensitive properties needs the matching `.sensitive.read` scope; creating or deleting them needs `.sensitive.write`. Exports may contain internal data (workflow names, property names, list IDs, notification text) — treat them like configuration secrets and keep them in a private repo (`data/workflow-exports/` is gitignored by default for that reason).

## Return schema

```markdown
## Workflows — result
- Workflow: <name> — Portal: <name> (SANDBOX/PRODUCTION)
- Design approved: <what the user approved, when — quoted>
- Created: <disabled, workflow ID, path/URL> — Enabled: NO (awaiting separate approval)
- UI steps still open: <copy actions / notification branch / other>
- Test: <test contact results, or "not yet tested">
- Rollback: <turn off path + JSON export path>
- What I did not check: <...>
```

## Rules that never bend

- Created disabled, reviewed in the UI, enabled only on a second explicit approval.
- Never enable a workflow the same turn it was created.
- Never regress a lifecycle stage automatically.
- Never suppress a customer with an open deal without naming that case to the user first.
- Never claim the beta Workflows API path is stable — verify it on developers.hubspot.com when a call fails.
