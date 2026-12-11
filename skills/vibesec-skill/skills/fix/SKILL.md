---
name: fix
description: "Use when running a vibesec-skill review after verification, to write a ready-to-apply patch for every confirmed finding, ordered by severity, using the fix patterns in references/vibe-failure-patterns.md. Apply patches to the user's files only when he asked for fixes to be applied."
---

# Fix (VibeSec, Phase 4)

Your job: fix-first. Write a concrete, ready-to-apply patch for every confirmed finding, ordered by severity, smallest change that closes the hole without breaking the feature. A patch that cannot be applied as written is not a patch — it is a suggestion, and you must say so.

## What you receive

The verify return (confirmed findings with severity, root-cause groups, ship blockers) and the inventory return (stack, file paths).

## Steps

### 1. Group by root cause, then order by severity

- Fix the root cause once instead of patching each symptom separately (for example, one auth guard in middleware instead of a check pasted into ten routes; one RLS policy instead of a filter in every query).
- Order the work: all P0 first, then P1, then P2. Inside one severity, order by blast radius (money and user data before headers and cosmetics).

### 2. Write one patch per finding (or per root cause)

Each patch states:

- `finding:` the location (file:line) and one-line description it fixes.
- `change:` the exact replacement code — a diff-style before/after block with enough context lines to apply by hand. Use the fix patterns in `references/vibe-failure-patterns.md`; adapt them to the app's actual framework and variable names, never paste a pattern verbatim when the names don't match the code.
- `why:` one line — what the change closes.
- `check:` the one command or read that proves the patch worked (for example, "re-run the scan grep for `service_role` in `app/` — zero hits", "open the patched route and confirm `getUser()` runs before the query").

### 3. Follow the fix rules per family

- **Secrets:** remove the secret from the code and rotate it. The patch removes the value; the report states rotation is required, because a secret that was ever committed stays live until rotated. Never put a new secret value in a patch — write `process.env.STRIPE_SECRET_KEY` (or the app's equivalent) and tell the user to set it in the Vercel dashboard / `.env` himself.
- **Auth / IDOR:** check ownership at the data layer on every request, not just at the route. Return 404, not 403, when the resource belongs to someone else, so existence is not leaked.
- **Injection:** parameterize; never escape-and-hope. `ORDER BY` and column names cannot be parameterized — whitelist them.
- **Validation:** validate server-side; client-side validation stays as a courtesy, never as the control.
- **Payments:** price and totals are always looked up server-side; webhooks always verify the signature against the raw body.
- **RLS / Firestore rules:** the policy is the fix, not a filter in app code. A filter in app code without a policy is not a fix.
- **Uploads:** validate magic bytes and re-encode or sanitize; rename to a random name; serve from a separate path with `Content-Disposition: attachment` where the reference says so.

### 4. Apply, or present — never both without being told

- **If the user asked for fixes to be applied** ("fix it", "apply the patches"): apply the patches with `muse.edit` / `muse.write`, one finding at a time, in severity order. After each patch, re-read the patched lines. If a patch does not apply cleanly, stop on that finding, leave the file as it was, and record it as unapplied with the reason.
- **If the user did not ask:** do not edit his files. Write the patches to `vibesec-patches.md` in the workspace and present them for approval. The pre-ship phase then reports them as "patches ready, not applied".

### 5. Never break the feature to close the hole

- A patch that breaks the feature is not a fix. If the secure version needs a behaviour change (for example, uploads now reject SVG, redirects now allowlist-only), state the behaviour change in one line under the patch so the user can approve it.
- Never change unrelated code while patching. A patch touches only the lines that close the hole, plus the import the fix needs.

## Budget

- Standard tier: at most 15 patches. If there are more confirmed findings, patch the P0s and P1s, and list the remaining P2s as "patch pending" with the pattern name that fixes them.
- A patch longer than 40 lines is split: the patch file holds the full change, the report holds a 5-line summary of it.

## Return contract

Return to the orchestrator:

- `patches:` the list — finding location, severity, change (diff block), why (one line), check (one command or read), behaviour change if any.
- `applied:` the patches actually applied to files (only when the user asked), each with the file and lines changed.
- `unapplied:` patches that could not be applied, with the reason, and the file left untouched.
- `patches_file:` path to `vibesec-patches.md` when patches were presented, not applied.
- `rotation_required:` every secret that must be rotated, by service and location — never the value.
- `not_patched:` confirmed findings with no patch, and why (over budget, needs a decision from the user).
