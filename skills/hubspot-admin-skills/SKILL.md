---
name: hubspot-admin-skills
description: "Use when the user asks about HubSpot — auditing a portal, cleaning contacts, companies or deals, fixing a pipeline, building an automation workflow, enriching or scoring leads, or maintaining a CRM. Covers contacts, deals, pipelines, workflows, lists, lead scoring, and HubSpot cleanup, read-only first and approval-gated for every change. Do NOT use for sending email or messages, for connecting an account on its own, or for any CRM other than HubSpot."
---

# HubSpot Admin Skills (Muse)

Administer a HubSpot CRM the safe way: audit first, prescribe second, change third — every change approved per use, every destructive step backed by a CSV audit trail and an abort threshold, and nothing ever run against production before it has passed on a disposable sandbox portal.

Built from Tom Granot's `hubspot-admin-skills` (40 Claude Code skills, v2.0) — re-engineered for Muse: no Claude Code slash commands, no `claude mcp add`, no cloned repo, no tokens pasted in chat. This version adds what the original lacks: a hard approval gate on every write, a sandbox-first rule, honest handling of the fact that Muse has no HubSpot connector, and grounding in the user's own context.

## The approval gate — reads first, never bends

This is the rule the whole skill runs under. It is not a suggestion.

1. **Read-only work needs no approval.** Audits, counts, spot-checks, reports, and plans run freely.
2. **Every create, update, archive, delete, or message needs explicit per-use approval from the user.** One approval covers exactly one named action on exactly the records named — never "clean up the CRM" as a blanket. Present the exact change set (what, how many, which records) and wait for a yes before running it.
3. **No automated outreach, ever.** No marketing email, sequence, or message is sent by this skill. If the user asks for outreach, draft it for his review and let him send it himself.
4. **The skill never connects any account by itself.** the user connects HubSpot himself (see Phase 1). The skill never asks for, accepts, or stores a password, token, or API key in chat or in any file. Credentials go through Muse's secure connection flow or HubSpot's own OAuth screens only.
5. **Warn about account and ToS risk before any bulk or automated action.** Bulk deletes, bulk enrichment, and workflow automation can breach HubSpot's acceptable-use rules or a portal's plan limits. Say the risk in plain language, name the safer alternative (smaller batch, sandbox test, manual review), and proceed only on explicit approval.
6. **Sandbox before production.** Any destructive or bulk step runs first against a free HubSpot developer test account. Production is locked out until the sandbox run passes. The way to prove the toolkit on a disposable portal is the sandbox self-test suite (Phase 1): preflight gate, seed, run suite, teardown — never a hand-waved "it should work".
7. **Suppression is hybrid, never a direct API write.** `hs_marketable_status` is read-only via the API: no script in this skill sets a contact to non-marketing directly. Suppression works by API discovery plus a custom flag property (for example `suppress_reason`) that a HubSpot workflow — built in the UI *before* the suppression scripts run — turns into non-marketing status, or by the manual UI path (list → select all → More → Set marketing contact status → non-marketing). Any plan that claims an API call suppresses a contact is wrong; say so and use the hybrid path.

## What this skill does — and does not do

**Does:** audit a portal (contacts, companies, deals, pipelines, engagement, deliverability, owners, lists, workflows, forms); prescribe the fixes in priority order; clean the database (delete no-email contacts, suppress bounces/unsubscribes/ghosts, merge duplicate companies, reassign deactivated owners); enrich and standardize data (company name, industry, geo, lifecycle stages); build segmentation and scoring (ICP tiers, lead scoring, smart lists); build automation workflows (new-contact hygiene, sunset/suppression, lifecycle progression, bounce monitoring) and export them as versioned JSON; run weekly and quarterly maintenance.

**Does not do:** connect a HubSpot account on its own; send email or messages; run against a portal it has not verified; promise results from a search snippet or a stale report. **Muse has no HubSpot connector.** Access is through HubSpot's own paths (Phase 1): its remote MCP server for conversational reads, its Agent CLI (beta) for bulk terminal work, or plain-Python REST scripts the user runs with `uv run`. Zapier is connected and can bridge a few HubSpot actions, but it is not a substitute for the MCP/CLI/script paths — say so when it matters, and never invent a connector that does not exist.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and counts on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Connect | `skills/connect/SKILL.md` | Pick the access path, verify the connection read-only, confirm sandbox vs production, record scopes |
| 2. Audit | `skills/audit/SKILL.md` | Read-only portal audit, A–F grades per dimension, prioritized prescription with record counts |
| 3. Hygiene | `skills/hygiene/SKILL.md` | 4-stage cleanup (Plan → Before → Execute → After) with CSV trail, abort threshold, 90-day recovery |
| 4. Workflows | `skills/workflows/SKILL.md` | Build automation workflows via the beta Workflows API (created disabled, reviewed in UI) + workflows-as-code |
| 5. Maintain | `skills/maintain/SKILL.md` | Enrich, score, segment, and run the weekly (5 min) and quarterly maintenance routines |

**Which phases run:** a new portal or a cleanup request runs 1 → 2, then the prescription decides 3–5. A single named job (e.g. "merge duplicate companies") runs Phase 1, then only the phase that owns it — never the whole chain. A look-only question runs Phase 1 (read-only verify) and stops.

## The 4-stage pattern (every change follows it)

Every phase that changes anything follows **Plan → Before → Execute → After**, plus Rollback:

- **Plan** — state the approach, confirm root cause, name the approval needed, name the risk.
- **Before** — audit current state, export a CSV baseline, show the user exactly what will change.
- **Execute** — make the change only after explicit approval, in batches, under the abort threshold.
- **After** — re-run the Before query, compare before/after, confirm success or roll back.
- **Rollback** — every destructive step names its recovery path before it runs (HubSpot keeps deleted records recoverable for 90 days under Settings → Data Management → Deleted Objects; the CSV trail lists every affected record ID).

## Grounding in the user's context

- **ShopExample (his delivery startup):** the natural HubSpot shape is contacts = customers, riders, and partner shops; companies = partner shops and suppliers; deals = orders and shop partnerships; pipelines = order fulfilment and partner onboarding. When mapping ShopExample data into HubSpot, say the mapping out loud before acting, and keep the launch-cluster order (example-city first, then Gulshan–Banani, then east Dhaka) in mind when segmenting by area.
- **Language:** reports and prescriptions in English by default (HubSpot's UI and API are English); a Bengali summary on request — the same rule as his HSC Chemistry prep, where Bengali is the delivery language.
- **Token discipline:** never paste a token or password in chat, never write one into a file, never ask the user for one. If a step needs a credential, point him at the secure connection flow and wait.
- **Approval before any outward action:** email, message, post, or send always waits for the user. This skill's gate is the same standing rule, applied to CRM writes.
- **Stack honesty:** Vercel + Supabase is his stack; HubSpot is a CRM tool, not part of it. Do not suggest moving ShopExample's app data into HubSpot, and do not claim a HubSpot–Supabase sync exists unless the user asks for one (then route it through Zapier, which is connected, and verify what it can actually do first).

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run read-only checks and the plain-Python REST scripts (`uv run scripts/...`) from the user's project directory, so `.env`, `data/`, and `reports/` resolve there. Never run a script the user has not approved, and never run a write script against production before its sandbox pass.
- `browser.search` / `browser.open` — HubSpot's own docs (knowledge.hubspot.com, developers.hubspot.com) when an API fact is uncertain; the Workflows API is beta and its paths move — verify before asserting.
- `muse.memory_search` — check what is already known about the user's CRM setup before asking him anything twice.
- Artifact tools — write the audit report and the phased plan as documents when the user asked for a file; the report lives on disk (`reports/`), not in chat alone.

## Rules that never bend

- A search snippet is not a fact. A claim about a portal's state needs the live read or the audit report behind it — never a guess.
- Counts come from the Search API's `total`, which is exact past the 10,000-result paging cap; paging through more than 10,000 records needs segmented queries (e.g. by create-date range).
- `n/a` is not zero: when a metric cannot be read (missing scope, hub not purchased), the row shows `n/a` and the dimension grades `?`. Fix the scope and re-run; never read it as clean.
- HubSpot stores "never happened" as an absent property, not 0 or an empty string — use the `NOT_HAS_PROPERTY` operator, never `EQ ""`.
- Rate limits depend on tier (Search API: 5 requests/second). Pace scripts under the limit; never hammer the API.
- API versioning moves: most scripts target `/crm/v3/`, `/automation/v4/`, `/marketing/v3/`; the deal-cleanup scripts already target the date-based version `2026-09` (and have not been run against a live portal — verify through the sandbox self-test first). The original's own scripts are amber on the migration list: v4 support ends 30 March 2027, v1–v3 enforcement lands September 2027, and from `2026-09` a CRM write that omits an admin-required property is rejected with HTTP 400 (`MISSING_REQUIRED_PROPERTY`). If a call starts failing, check `/audit-api-usage` thinking (Phase 2) before retrying blindly.
- Abort thresholds are this skill's own stricter house values, not the original's: 500 deletes (original: 1000), 200 reassignments (original: 50,000). Company merges have no threshold at all — HubSpot has no bulk merge API, so merging is manual, one pair at a time, reviewed by a person.
- Never claim what wasn't run or seen. Every report ends with what was not checked.
- No passwords, tokens, or API keys in chat or in skill files, ever. No apps connected by the skill, no emails or messages sent, no purchases, no GitHub writes.

## Worked example

the user: "My HubSpot is a mess — where do I start?" Phase 1 verifies the connection (read-only, sandbox confirmed). Phase 2 runs the full audit and returns a graded report: Owner Health C, Email Deliverability D, Deal Data Quality B, with a prescription — P0: delete 1,240 no-email contacts, suppress 380 hard-bounced; P1: clean up 210 stale deals. the user approves only the P0 delete. Phase 3 runs Plan → Before (CSV baseline of 1,240 IDs) → Execute (batch-archive in 100s, abort threshold 500 — so it stops and asks, because 1,240 exceeds it) → After (0 remain). The stale deals wait for his next approval. Nothing was sent, nothing was connected by the skill, and the CSV trail sits in `data/audit-logs/` for the 90-day recovery window.

**Example 2 — single workflow job.** the user: "New ShopExample customers keep arriving with no lifecycle stage." Phase 1 verifies the connection. Phase 4 (workflows) presents the design — trigger: contact created with lifecycle stage unknown; action: set stage to Lead; copy company name and industry from the associated shop; 5-minute delay; branch: still no company → notify the CRM admin. the user approves the design. The workflow is created **disabled** via the API; the copy actions are added in the UI during review. A test contact confirms the stage is set and the company copies across. Enabling waits for a second, separate approval — the workflow stays off until the user says turn it on.

## Return contract

Each phase returns its own schema (see the sub-skill file): connect returns path, portal type, and verification; audit returns the report path, grades, and prescription; hygiene and workflows return before/after counts, approval quotes, and rollback paths; maintain returns the plan path, costs, and routine summary. The orchestrator never reports a phase as done from a subagent's word alone — it verifies the report, CSV, or workflow state on disk first.
