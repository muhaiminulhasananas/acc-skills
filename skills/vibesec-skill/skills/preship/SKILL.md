---
name: preship
description: "Use when running a vibesec-skill review last, after fixes: re-run the pre-ship gate over the patched app — secrets sweep, headers, RLS and Firestore rules, auth re-check — and return the ship or don't-ship verdict with the final report. Never mark a finding fixed without re-running its check."
---

# Pre-ship (VibeSec, Phase 5)

Your job: the gate. Re-run the checks over the patched app, confirm each confirmed finding is actually gone, and return the ship / don't-ship verdict with the final report. A finding is "fixed" only when its check re-runs clean — a patch file existing is not proof.

## What you receive

The verify return (confirmed findings, ship blockers), the fix return (patches applied / presented, rotation required), and the inventory return.

## Steps

### 1. Re-run the check for every confirmed finding

- For each confirmed finding, run its `check` from the fix phase (the grep, the read, or the command the patch named). Record the result per finding: `gone` (check runs clean), `still present` (check still hits), or `not re-checked` (the patch was presented, not applied — the code is unchanged, so the finding stands).
- A finding whose patch was presented but not applied is still present. Say so plainly; never mark it fixed.
- For a secret finding, "fixed" also needs rotation. A removed secret with no rotation is `removed, rotation pending` — the verdict treats it as still open.

### 2. Run the pre-ship gate checklist

Run every item, record pass / fail / not checked, and quote the evidence for each fail:

- [ ] **Secrets sweep:** `grep -rn` for `sk_live`, `service_role`, `AKIA`, `xoxb-`, `-----BEGIN`, `NEXT_PUBLIC_.*KEY\|SECRET`, and hardcoded JWT secrets across the app and client bundle output — zero hits outside `.env.example` placeholders.
- [ ] **Auth on every route:** every entry point from the inventory has its auth check re-read, or is explicitly public with a reason recorded.
- [ ] **RLS / Firestore rules:** the policy files are re-read in full; no `USING (true)`, no `allow read, write: if true`, no table with RLS disabled that holds user data.
- [ ] **Payments:** the checkout route looks the price up server-side; the webhook handler verifies the signature against the raw body.
- [ ] **Headers:** responses carry `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or CSP `frame-ancestors`), and a CSP without `unsafe-inline`/`unsafe-eval` on scripts.
- [ ] **Errors:** a production error response carries no stack trace, SQL error, or internal path.
- [ ] **Uploads:** an uploaded file is renamed, magic-byte checked, and served non-executable.
- [ ] **Dependencies:** the lockfile's direct dependencies have no known critical vulnerability the user was already warned about — if this check could not run (no audit tool available), record "not checked", never "passed".

### 3. Decide the verdict

| Verdict | Condition |
|---|---|
| **SHIP** | Zero confirmed P0s remaining, zero secrets awaiting rotation, gate checklist fully passed |
| **SHIP WITH FOLLOW-UPS** | Zero confirmed P0s remaining, but one or more P1/P2s remain or a gate item is "not checked" — list each one by name |
| **DON'T SHIP** | Any confirmed P0 remains, any secret awaits rotation, or any gate item fails |

- The verdict follows the table. Never soften a DON'T SHIP into a SHIP WITH FOLLOW-UPS because the launch date is near.

### 4. Write the final report

Write `vibesec-report.md` in the workspace (standard and deep tiers; quick tier reports in chat). The report, in Bengali with code and identifiers in English:

1. **Verdict first** — SHIP / SHIP WITH FOLLOW-UPS / DON'T SHIP, in one line, with the reason.
2. **What was checked** — tier, files scanned, files not scanned.
3. **Confirmed findings** — table: severity, family, location, one-line impact, patch status (applied / ready / pending).
4. **Killed findings** — one line each, with the reason, so the user sees what was cleared.
5. **Unverified items** — the exact question that would settle each one.
6. **Rotation required** — services and locations, never values.
7. **Gate checklist** — pass / fail / not checked per item.
8. **What was not checked** — files, families, and checks outside the budget or access.

## Rules

- **Never mark fixed without a re-run.** A patch file is not proof; the check re-running clean is.
- **Never hide an unscanned file.** The report names every file the review did not reach.
- **Never repeat a secret's value.** Locations only, in the report and in chat.
- **The verdict is a recommendation.** the user ships; the skill only says whether the code is ready.

## Return contract

Return to the orchestrator:

- `verdict:` SHIP / SHIP WITH FOLLOW-UPS / DON'T SHIP, with the one-line reason.
- `gate:` the checklist, one line per item — pass / fail / not checked, with evidence for each fail.
- `findings_status:` per confirmed finding — gone / still present / removed, rotation pending / not re-checked.
- `report_file:` path to `vibesec-report.md` (standard/deep tier) or "chat only" (quick tier).
- `follow_ups:` the P1/P2 list for a SHIP WITH FOLLOW-UPS verdict, one line each.
- `not_checked:` everything the review did not cover, by name.
