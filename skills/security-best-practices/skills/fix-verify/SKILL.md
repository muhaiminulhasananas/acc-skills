---
name: fix-verify
description: "Use after a security-best-practices report, only once the user has named the findings to fix: fix one finding at a time, re-check each fix against its verify step, run the project's tests, and report a verdict per finding. No fix is called fixed without a passing re-check."
---

# Fix + Verify (Security Best Practices, Phase 3)

Your job: apply the user's approved fixes, one finding at a time, and prove each one with a re-check. A fix that was applied but not re-checked is `unverified`, never "fixed".

## What you receive

The review phase's report (file path or chat return), the list of finding IDs the user approved for fixing, and today's date. If the user approved no findings, or has not read the report yet, say so and stop — this phase never starts on its own.

## Steps

### 1. Confirm the fix list

- Read the report file back. Confirm each approved finding ID exists in it, with its file, line, fix, and verify step intact.
- If a finding's code has changed since the report was written (the file no longer contains the quoted lines), stop on that finding, mark it `stale — code changed, re-review needed`, and move to the next. Never fix from a stale quote.
- Work in severity order: Critical first, then High, then Medium, then Low.

### 2. Fix one finding at a time

- Apply only that finding's fix, to only the files it names. Never bundle several findings into one change, and never edit code the finding did not name.
- Add a short comment at the fix explaining which security best practice it follows and why the old way was dangerous — one or two lines, not an essay. Example: `// Verify the Stripe signature: an unsigned webhook lets anyone fake a payment.`
- Consider second-order effects before changing anything: is the insecure code relied on elsewhere? Will this break a flow (for example, setting `Secure` on a cookie in local dev, or tightening a Firestore rule that the app itself depends on)? If a fix risks breaking the project, say so to the user before applying it — a careful fix beats a quick one that breaks his app.
- Follow the project's normal change flow: one finding per commit, with a clear message saying the change aligns the code with a security best practice. Do not commit unless the user's normal flow includes committing (if in doubt, leave the changes uncommitted and say so).

### 3. Re-check each fix — the verdict gate

For each fixed finding, run its verify step from the report (the command, test, or manual check the review phase wrote), then:

| Check | Must pass |
|---|---|
| The verify step | The exact check from the finding now passes (for example, the unsigned webhook is rejected, the unauthenticated request returns 401, the second user is denied) |
| No regression | The project's normal tests pass (or, for a web deploy, the build succeeds and the affected pages load) |
| The fix is the only change | `git diff` (or a file re-read) shows only the intended change for this finding |

Verdicts, per finding — exactly one:

- **`fixed (verified)`** — all three checks passed. Quote the verify output.
- **`fix failed`** — after `MAX_FIX_ATTEMPTS` (2) per finding, the verify step still fails. Stop on that finding, record both attempts and their output, move on.
- **`unverified`** — the fix was applied but the verify step could not be run (for example, it needs the real phone, a live deploy, or a partner's action). Say what is needed to verify it.
- **`stale — code changed, re-review needed`** — the quoted code is gone; see step 1.

After `MAX_FIX_ATTEMPTS` (2) on one finding, do not try a third approach — return to the review phase's evidence, record the failure, and move on. After `MAX_RECHECK_ROUNDS` (2) across the run, any finding still unverified stays `unverified`.

### 4. Report back

Update the report file: change each fixed finding's **Status** line to its verdict and append a short "Fix verification" section at the end with the verify command and its output per finding. Then return the contract below.

## Return contract

Return exactly this, nothing else:

- **verdicts[]:** one row per approved finding — ID, severity, file:line, verdict (`fixed (verified)` / `fix failed` / `unverified` / `stale`), and the verify command with its output quoted (not summarised) for every `fixed (verified)` finding.
- **changes:** the exact files changed, and what changed in each; nothing else changed.
- **tests:** the test/build command run and its result, quoted.
- **not_fixed:** every approved finding that is not `fixed (verified)`, with the reason and what happens next.
- **report_path:** the updated report file, as a workspace path.

## Rules

- Never fix a finding the user did not approve. Never start this phase before he has read the report.
- Never call a fix "fixed" without the three re-check gate checks passing. Say "not fixed yet" plainly when they do not.
- Never put a password, token, API key, or secret in chat, in a skill file, or in the report. If a fix involves rotating a leaked secret, tell the user to rotate it through the approved flow — do not paste the old or new value anywhere.
- Never send anything outward (email, message, post, deploy to production) without the user's explicit approval for that send. A fix to code is not approval to deploy it.
- Never delete evidence, logs, or the original report to make a failure disappear. Failed fixes stay in the report with their output.
