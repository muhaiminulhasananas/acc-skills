---
name: hygiene
description: "Use when the audit prescribes a cleanup: delete no-email contacts, suppress hard-bounced, unsubscribed, or ghost contacts, merge duplicate companies, or reassign deactivated owners — always Plan, Before, Execute, After, with a CSV trail and an abort threshold. Do NOT use without an audit prescription and an explicit per-use approval, and never for bulk-closing deals or automatic merging."
---

# Hygiene (HubSpot Admin, Phase 3)

Your job: carry out one prescribed database cleanup, end to end, under the 4-stage pattern — Plan → Before → Execute → After, plus Rollback. One job per run. One approval per job.

## What you receive

The audit prescription (which fix, how many records, what priority) and the connect-phase return (portal type — sandbox or production). If the portal is production and the same step has not passed on a sandbox first, stop and say so.

## The approval gate — this phase lives under it

- **Present the exact change set and wait for explicit per-use approval before Execute.** One approval covers exactly one named job on exactly the records named. Never treat audit approval ("run the prescription") as approval for a specific delete.
- **Warn about account/ToS risk before any bulk step** in plain language, name the safer alternative (smaller batch, sandbox test, manual review), and proceed only on approval.
- **No automated outreach.** Suppression is not outreach — it stops messages. Never send anything as part of a cleanup.
- Never run a write script against production before its sandbox pass.

## Steps — the 4-stage pattern

### Stage 1: Plan

Confirm with the user before writing anything:

1. **Root cause first.** Ask whether an integration (CRM sync, form tool, import process) is intentionally creating the bad records. If so, fix the inflow first — deleting records a live integration recreates is wasted work.
2. **Threshold.** State the abort threshold for this job (default 500 records for deletes; set per job below) and confirm it. If the user expects more, raise it only with his explicit confirmation.
3. **Recovery window.** Confirm he understands deleted contacts are recoverable for 90 days via Settings → Data Management → Deleted Objects, and that the CSV audit trail is what makes selective restoration possible.
4. **ShopExample check.** Before deleting "no-email" contacts, confirm none of them are riders, partner shops, or customers who legitimately have no email (phone-only contacts are real in a Dhaka delivery business). A contact with no email is not automatically a useless contact.

### Stage 2: Before

Run the count query to establish the baseline and export a CSV baseline of every record the job will touch (ID + identifying fields + create date) under `data/audit-logs/<job>-<date>.csv`. Show the user a sample record for sanity checking, then **present the findings and wait for explicit confirmation to continue**. Never proceed to Execute on a stale or unshown baseline.

### Stage 3: Execute

Collect IDs via paginated search (100 per page, `after` cursor, `time.sleep(0.2)` between search calls, `0.5` between batch writes), export the CSV audit trail **before** any write, then batch in groups of 100. Check the abort threshold first: if the count exceeds it, the script exits without changing anything and you return to the user. A successful batch archive returns HTTP 204 (empty body), not 200 — check for 204.

### Stage 4: After

Re-run the Before query. Zero remaining = success. Anything remaining = investigate (new records may have been created since the run — find the source: form submissions, integrations, imports). Present the before/after comparison to the user with the report path.

### Rollback

Every job names its recovery path before it runs: 90-day recovery in Settings → Data Management → Deleted Objects, plus the CSV audit trail listing every affected record ID for selective restoration. For merges and reassignments, the CSV baseline is the rollback record — there is no un-merge button.

## The jobs — one pattern each

**Suppression is hybrid, not an API write.** `hs_marketable_status` is read-only via the API in every suppression job below: the scripts discover and audit, and the status change happens through a HubSpot workflow triggered by a custom flag property (for example `suppress_reason`, set via API — build that workflow in the UI *before* running the suppression scripts) or through the manual UI path (open the cleanup list → select all → More → Set marketing contact status → Set as non-marketing contact). Non-marketing status changes take effect at the start of the next billing cycle — do not expect immediate billing savings. Suppression is not deletion: the record stays, with its history.

| Job | Before query | Execute | Threshold | Notes |
|---|---|---|---|---|
| Delete no-email contacts | `email NOT_HAS_PROPERTY` | Batch archive, 100/call, typed `DELETE` | 500 (house; original script: 1000) | Contacts with no email can't receive marketing, sales, or transactional messages and inflate billing. The script's log is written after the delete (IDs + status) — the Before CSV baseline is the real audit trail. |
| Suppress hard-bounced | `hs_email_hard_bounce_reason_enum HAS_PROPERTY` | Hybrid: API creates the `CLEANUP: Hard Bounced Contacts` dynamic list (+ optional `REVIEW: 3+ Bounces - Possible Delete` list, `hs_email_bounce` > 2); UI or flag-workflow sets non-marketing | 500 | Protects sender reputation. Suppression ≠ deletion — the record stays. Bounce reasons: `UNKNOWN_USER` (mailbox does not exist, most common), `OTHER` (generic/server config), `SPAM` (content flagged — investigate what was sent), `POLICY` (server policy), `MAILBOX_FULL` (a soft bounce HubSpot escalated to hard after repeats). `hs_email_bounce` is stored as a string that may hold a decimal (`"3.0"`) — always cast with `int(float(value))`. Re-measure before executing: counts drift as new emails bounce. Unbouncing an address is separate — HubSpot Support can do it only in limited cases. |
| Suppress global unsubscribes | `hs_email_optout EQ true` | Hybrid: API creates the `CLEANUP: Globally Unsubscribed` dynamic list; UI or flag-workflow sets non-marketing | 500 | Compliance: never re-market to these contacts. **Never re-subscribe anyone** — even when a batch unsubscribe looks like an import error (CAN-SPAM/GDPR/CASL); the only compliant path is a non-email channel plus an opt-in form. Uniform unsubscribe patterns across subscription types signal a batch event (migration, import error, compliance sweep) — investigate the origin. The lifecycle breakdown surfaces unsubscribed *customers* — investigate those before suppressing. Keep the list active permanently; it captures future unsubscribes. Do not confuse the global flag with per-subscription opt-outs (`hs_email_optout_<ID>`). |
| Suppress ghost contacts | `hs_email_delivered GT 0` AND `hs_email_open NOT_HAS_PROPERTY` AND `hs_email_bounce NOT_HAS_PROPERTY` | Hybrid: API creates `CLEANUP: Ghost Contacts - Never Opened` (+ `REVIEW: Ghost Contacts - High Delivery No Opens` above the delivery threshold); UI or flag-workflow sets non-marketing | 500 | **Ghost means delivered, never opened, never bounced.** "Never opened" is null, not 0 — `EQ 0` returns nothing; use `NOT_HAS_PROPERTY` (in the Lists API the same test is `operationType: ALL_PROPERTY` + `IS_UNKNOWN`). `hs_email_delivered` is the delivery count (not `hs_email_sent`). Graduated approach first: suppress only contacts above the delivery threshold (typically 5–15 delivered, worst-offender default 15) — contacts below it may not have had enough chances to engage. Some clients block tracking pixels, but thousands of zero-opens across sends means genuinely unengaged; and Apple Mail Privacy Protection pre-loads pixels, so a contact with no opens *despite* that is almost certainly truly unengaged. Measure the overlap with prior suppressions (already non-marketing) so the billing impact is not double-counted. Segment the CSV export by delivery brackets (1–5, 6–10, 11–20, 21–35, 36–50, 51+) past the 10,000-result cap. Keep both lists active permanently; suppress monthly, review for deletion quarterly. After 1–2 sends post-suppression, open rates should improve noticeably. |
| Merge duplicate companies | Domain match (lowercase + strip) + normalized-name match | **Manual, one pair at a time, in the HubSpot UI** — HubSpot has no bulk merge API; only detection is scripted (`before.py` exports `duplicate-companies-by-domain.csv` and `-by-name.csv`) | No threshold — per-pair human review | **Merging is irreversible — there is no un-merge.** The only recovery is recreating the secondary company manually from the Before CSV and re-associating its contacts and deals. Review each pair before approving: domain match is strong evidence, fuzzy name alone is not (name matches have high false positives — "State University" can be different institutions). Confirm intentional duplicates first (regional offices of one company may be deliberate — exclude them). When both records hold a value for one property, the *primary* (surviving) record's value wins — review phone, address, and industry before confirming. Pick the survivor by most associated contacts/deals, most recent activity, having an owner, and most complete data. Prioritise Customer-stage companies first, then Opportunity, then the rest; budget 2–4 hours for critical duplicates, 8–12 hours for a full cleanup. The built-in Duplicates tool (Settings → Data Management → Duplicates) is plan-tier dependent — check availability first. Third-party bulk tools exist (Dedupely, Insycle, Koalify) when the volume calls for them. Prevention: auto-association ON with company domain name as the unique identifier. |
| Reassign deactivated owners | Owners API with `archived=true` | Reassign contacts/companies to active owners, batch 100/call | 200 (house; original script: 50,000) | Confirm the receiving owner with the user per team/territory; never reassign to a placeholder. **The Owners API returns only active owners by default — pass `archived=true` to see deactivated users** (they carry `"archived": true`); without it you see zero deactivated owners and wrongly conclude the data is clean. Deactivated users may not appear in the UI Contact Owner filter dropdowns — use the API. Strategies, per deactivated user (an explicit business decision, never auto-decided): unassign (set blank, fresh start), distribute round-robin across active reps, or assign to a shared owner. Optional territory analysis first (customer %, lifecycle distribution, industry breakdown per owner's portfolio). Recommend a "Previous Owner" custom property to preserve historical ownership. Owners with more than 10,000 contacts need a multi-pass loop (fetch up to 10k IDs, update them, search again — updated contacts no longer match the filter). Batch update returns HTTP 200 (unlike batch archive's 204); pass the owner ID as a string in filters. Stop processing an owner when batch failures occur. After reassignment, check workflows and sequences that reference deactivated users by name or ID and update them. Contacts with no owner at all are a separate population and a separate decision — handle them with assign-unowned-contacts, not here. |

## Technical gotchas (do not get these wrong)

1. **`NOT_HAS_PROPERTY` vs `EQ ""`:** use `NOT_HAS_PROPERTY`. HubSpot treats "property not set" differently from "property set to empty string."
2. **Search API paging cap:** hard cap of 10,000 results per query. Past that, segment queries (e.g. by create-date ranges).
3. **Rate limiting:** Search API 5 requests/second per token; batch archive is more restrictive — sleep between calls.
4. **Batch archive returns 204:** check `status_code == 204`, not 200.
5. **Records may reappear:** if an integration or form keeps creating them, new ones appear after deletion. Investigate the root cause; do not re-run the delete blind.
6. **Archived contacts audit:** retrieve deleted contacts via the standard contacts endpoint with `archived=true` to verify what was removed.

## Return schema

```markdown
## Hygiene — result
- Job: <name> — Portal: <name> (SANDBOX/PRODUCTION)
- Approval: <what the user approved, when — quoted>
- Before: <count> records — CSV baseline: <path>
- Execute: <changed: n, failed: n> — Audit trail: <path>
- After: <remaining: n> — Status: SUCCESS / INVESTIGATE
- Rollback: <90-day recovery path + CSV path>
- Root cause: <fixed / still open — what creates these records>
- What I did not check: <...>
```

## Rules that never bend

- No Execute without the Before baseline shown and explicitly approved.
- No Execute past the abort threshold without a fresh, explicit approval for the higher number.
- No silent re-runs: if records reappear, investigate the source first.
- Never claim a delete is permanent — 90-day recovery exists, and the CSV trail is what makes it usable.
- Never merge on fuzzy name alone, and never reassign to a placeholder owner.
