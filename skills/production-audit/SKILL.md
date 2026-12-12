---
name: production-audit
description: Evidence-based production-readiness audit from local repo, CI, and deployment signals — auth, data integrity, payments/webhooks, operations, and launch-critical UX — ending in a scored ship/block call with named blockers. Use when asked "is this ready to ship", "what breaks in prod", before a launch, or after a merge. Not a formal compliance certification.
---

# Production Audit

Green CI proves tests pass; it says nothing about webhooks replaying,
migrations locking, or secrets sitting in a client bundle. This audit
builds a ship/block judgement from evidence you can inspect locally —
repo, CI, config, and (if provided) the deployed URL. Do not upload source
or customer data to external scanners, and don't run unpinned remote code,
unless the user explicitly approves that tool and data flow.

## Workflow

1. **Fix the release surface**: branch, diff vs main, recent commits,
   what's actually deploying and to whom.
2. **Inventory the boundaries that exist** — only audit what's real:
   API routes, auth middleware, webhooks, workers/cron, migrations,
   payment flows, AI/agent surfaces, file uploads.
3. **Check the operational basics**: package scripts, CI workflows,
   deploy/rollback path, env-var documentation and fail-fast validation,
   health checks, logging/error reporting, seed/backfill instructions.
4. **Walk the risk lenses** (below), recording evidence per finding:
   file, command output, CI run — not impressions.
5. **Score and decide**, then name the single next action.

## Risk lenses

- **Security/auth**: public vs admin routes separated; authorization
  enforced server-side (not just hidden UI); secrets absent from client
  bundles, logs, and history; rate limits, CSRF, CORS, upload validation
  where relevant; agent/AI surfaces resist prompt injection crossing into
  privileged tools.
- **Data integrity**: migrations run forward cleanly with a rollback or
  forward-fix plan; destructive/backfill steps staged; tenancy policies
  match the data model; retries idempotent for writes, jobs, webhooks.
- **Payments/webhooks**: signatures verified before trusting payload
  fields; handlers idempotent under duplicate, replayed, and out-of-order
  delivery; test/live credentials separated.
- **Operations**: clean-checkout startup works from documented commands;
  required env vars validated at boot; health check proves dependencies
  reachable, not just process alive; incident owner and rollback documented;
  logs useful without leaking secrets or personal data.
- **Launch UX**: critical paths work on mobile and desktop; loading,
  empty, error, and permission-denied states explain themselves; a support
  or recovery path exists when a critical operation fails.

## Scoring (prioritization aid, not mathematics)

0–49 blocked · 50–69 risky (small/internal rollout only) · 70–84
launchable with caveats · 85–100 strong. Hard caps regardless of other
strengths: cap at 69 if authz is missing on sensitive data, payment
webhooks aren't idempotent, migrations can't run safely, secrets are
exposed, or there's no rollback for a high-impact release. Cap at 84 if CI
isn't green or the launch-critical path was never tested end to end.

## Output

Lead with one sentence: score, band, and the top risks. Then Blockers
(must-fix before deploy), High-value fixes, Evidence checked, Evidence
missing (what would change confidence), and one concrete Next action.
Keep strengths brief — the user asked about remaining risk.

Example: "68/100, risky — webhook signatures verify but fulfillment isn't
idempotent, and the pending migration has no rollback note. Blockers:
dedupe `checkout.session.completed` before fulfilling; write and test the
migration rollback."

## Pitfalls

- Scoring without naming evidence; treating green CI as readiness.
- Auditing hypothetical surfaces the app doesn't have.
- Credentialed poking at a deployed URL without a supplied test account.
- Presenting engineering triage as legal/compliance certification.

## Verification gate

- [ ] Every blocker cites inspected evidence; caps applied honestly.
- [ ] Evidence-missing list states what would raise/lower confidence.
- [ ] Ends with one next action, not a menu.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
