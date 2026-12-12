# Production Audit — Deep Reference

Evidence procedure, lens-by-lens probes, scoring arithmetic, and worked
examples behind the main skill.

## 1. Scope: when this audit applies and when it does not

Apply it when someone asks "is this production-ready", "what would break
in prod", "what did we miss", "audit this repo", or "ready to ship?";
after a merge that needs a pre-deploy/post-merge risk pass; before a
public launch, demo, customer rollout, or investor walkthrough; when CI
is green but the question is production risk rather than test status;
and when a deployed URL, release branch, PR, or checkout exists as
evidence.

Do not apply it: mid-implementation where the right lens is line-level
secure coding (use a security-review skill first); to pure libraries,
templates, docs-only repos, or scaffolds unless packaging/release
readiness is the actual question; as a formal compliance audit — this
is engineering triage, not legal, financial, medical, or regulatory
certification; or when the only evidence is an idea with no repo,
deployment, CI, or runtime surface. Naming the non-applicability is
part of the answer, not a refusal to help: redirect to the right lens.

Safety boundary: build the audit from local and user-authorized
evidence. Never run unpinned remote code (`npx <pkg>@latest`), upload
repository contents to third-party audit services, or call external
scanners unless the user explicitly approves that specific tool and
data flow. Source, secrets, customer data, and private topology stay
local by default.

## 2. Evidence-gathering procedure (ordered)

1. **Release surface.** What is deploying, from which branch/commit, to
   whom, and what changed:
   `git status --short --branch`, `git log --oneline --decorate -20`,
   `git diff --stat origin/main...HEAD`. Note uncommitted work — it is
   not part of the release unless someone says so.
2. **Project surface inventory.** Package scripts, CI workflows, release
   scripts, Docker files, deployment manifests. Then the runtime
   boundaries that actually exist: API routes, webhooks, auth
   middleware, background workers, cron jobs, database migrations.
3. **Configuration surface.** Environment-variable documentation and
   startup validation; observability hooks, error reporting, logs,
   health checks, dashboards.
4. **Recovery surface.** Rollback, seed, migration, and backfill
   instructions — written down and, ideally, rehearsed.
5. **User-path coverage.** E2E coverage for the paths that matter most
   (signup, checkout, core task), on desktop and mobile.
6. **Deployed URL (if in scope).** Browser/HTTP checks against that URL
   only; no credentialed actions unless the user supplies a safe test
   account. Never probe production with real customer credentials.

Record evidence as you go: file paths, command outputs, CI run IDs.
Every later finding cites one of these; a finding without a citation
is an opinion and gets labelled as such or dropped.

## 3. Risk lenses as probes

**Security and auth.** Are public, API, and admin routes clearly
separated, with authorization enforced server-side rather than by
hiding UI? Are secrets absent from client bundles, logs, example
output, and checked-in files (grep the bundle, not just the repo)? Are
rate limits, CSRF protection, CORS policy, and upload validation
present where the app's shape needs them — and absent-by-design
documented where it doesn't? Does any AI/agent surface defend against
prompt injection, tool abuse, and untrusted content crossing into
privileged actions?

**Data integrity.** Do migrations run forward cleanly, with a rollback
or forward-fix plan per migration? Are destructive migrations,
backfills, and data imports staged (expand → migrate → contract)
rather than one irreversible step? Do database policies, grants, and
service-role boundaries match the tenancy model — can tenant A reach
tenant B's rows through any path, including service-role shortcuts?
Are retries idempotent for writes, jobs, and webhook handlers?

**Payments and webhooks.** Are signatures verified before any trusted
payload field is parsed or acted on? Is each payment, subscription,
and fulfillment webhook idempotent under duplicate delivery? Are
replay and out-of-order delivery handled (e.g. cancellation arriving
before creation)? Are test-mode and live-mode credentials separated so
a test event can never fulfill a real order?

**Operations.** Can the app start from a clean checkout using only
documented commands — actually try it in a temp clone when feasible?
Are required env vars named, validated, and fail-fast at boot rather
than failing on first request? Does the health check prove
dependencies (database, payment provider) are reachable, or only that
the process is alive? Are deploy, rollback, and incident-owner paths
documented with names, not just commands? Are logs useful without
leaking secrets or personal data?

**User experience.** Are launch-critical paths covered on desktop and
mobile? Are mobile forms usable without input zoom, layout overlap, or
blocked submission states? Do loading, empty, error, and
permission-denied states tell the user what happened and what to do
next? Is there a support or recovery path when a critical operation
fails halfway?

## 4. Scoring with caps (worked arithmetic)

Bands: 0–49 Blocked (do not ship until top risks fixed); 50–69 Risky
(ship only behind a small rollout or internal beta); 70–84 Launchable
With Caveats (ship if owners accept the listed risks); 85–100 Strong
(no obvious launch blockers from available evidence). Scores force
prioritization; they are not measurements and must never be presented
with false precision.

Hard caps override the arithmetic:
- Cap at **69** if any of: authentication/authorization missing on
  sensitive data; payment/fulfillment webhooks not idempotent;
  required migrations cannot be run safely; secrets exposed in client
  bundles, logs, or committed files; no rollback path for a
  high-impact release.
- Cap at **84** if CI is not green, or the launch-critical path was
  not tested end to end.

Worked example: an app scoring ~88 on lenses but with a non-idempotent
`checkout.session.completed` handler and an untested migration rollback
is reported as 68–69, Risky — the cap is the story, and the report
says which cap bound it. Conversely, do not let one cosmetic finding
drag a strong app into Risky; caps are reserved for the listed
conditions.

## 5. Output format, fully worked

Lead with one sentence: score, band, top risks. Template: "Production
audit: 76/100, launchable with caveats, with webhook idempotency and
rollback docs as the two risks to fix before public launch."

Then, in order: **Blockers** (must-fix before deploy, each with
evidence citation); **High-value fixes** (next improvements if the user
wants the score up); **Evidence checked** (files, commands, CI runs,
deployed URL, PRs inspected); **Evidence missing** (what would change
confidence if provided — e.g. "no staging deploy observed; migration
timing on production-sized data unknown"); **Next action** (one
concrete fix or verification step, offered as a question the user can
accept: "Want me to patch webhook idempotency first?"). Keep strengths
short; the user asked about remaining risk.

Full example: "68/100, risky, because Stripe webhooks are verified but
not idempotent and there is no rollback note for the pending
migration. Blockers: add idempotency for `checkout.session.completed`
before fulfilling orders; write and test the rollback path for
`20260511_add_billing_state.sql`. High-value fixes: health check
verifying database and payment-provider reachability; one E2E path for
upgrade → webhook fulfillment → billing-page refresh. Evidence checked:
`api/stripe/webhook.ts`, the migration file, GitHub Actions run for the
release branch. Next action: patch webhook idempotency first?"

## 6. Edge cases and judgement calls

- **Green CI, red audit** is normal: CI proves tests pass, not that
  webhooks, migrations, or secrets are safe. Say so explicitly.
- **No evidence available** for a lens (e.g. payments handled by a
  third party with no code here): mark it evidence-missing, do not
  score it as passing.
- **Time pressure** ("launching in an hour"): compress to blockers and
  caps only, state what was not checked, and make the residual risk
  explicit for the owner to accept.
- **Post-merge audit**: scope to the diff plus the boundaries it
  touches; a full-repo audit when only one feature changed wastes the
  signal.
- **Related skills**: security-review (line-level), deployment-patterns
  (how to ship), e2e-testing (path coverage), tdd-workflow,
  verification-loop. Route to them rather than duplicating their depth.

## 7. Verification of the audit itself

Before delivering: every blocker cites inspected evidence; caps were
applied even when inconvenient; evidence-missing is honest about
confidence; the next action is singular and concrete; no external tool
ran and no data left the machine without explicit approval; the score
sentence could be pasted into a launch channel as-is. Anti-patterns to
check against: unpinned remote scanners as default path, uploading
source/secrets/customer data externally, scoring without evidence,
treating green CI as readiness, ending with a generic "let me know
what you'd like to do".
