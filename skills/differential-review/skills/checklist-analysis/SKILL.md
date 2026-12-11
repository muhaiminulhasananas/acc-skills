---
name: checklist-analysis
description: "Use after history-context in a differential review: run the per-hunk security checklist (removed validation, new input paths, auth changes, secret handling), check test coverage, and count blast radius for every changed function."
---

# Checklist Analysis (Differential Review, Phase 3)

Your job: judge every hunk against the security checklist, with the history record beside it. You do no exploit scenarios (phase 4) and no verdict (phase 5). You return scored candidate findings — each with file+line evidence — plus coverage and blast-radius numbers.

## What you receive

The intake return (file list, tier, work order) and the history-context return (hunks, regressions, invariants, unverified leads). Read both versions of every HIGH file in full with `muse.read` (or `get_file_contents` at base and head) — never judge a hunk from the diff snippet alone.

## Steps

### 1. Run the checklist on every hunk, in work order

For each hunk, answer each item YES/NO with the exact lines. A YES without a line citation is not recorded.

**A. Removed validation**
- Was a check removed without a replacement in the same hunk or an obvious caller? (`require`/`check`/`if` guard, null/empty/range check, `validate*()` call, Kotlin `require()`/`check()`.)
- Was validation moved elsewhere? Prove it: cite the new location's file+line, or record "not found".
- Cross-check the history record: if the removed check was added in a security-fix or hardening commit, this is automatically a candidate finding at HIGH or above.
- ExampleApp example: removing the partner-email check before `disableBlocking()`; removing the PIN-length check; dropping the Firestore rule that only the partner can write the approval document.

**B. New input paths**
- Does the change add a new way for outside data to enter? New endpoint, new intent filter, new exported Activity/Service/Receiver, new deep link, new file picker / share target, new form field, new WebView `loadUrl` / `addJavascriptInterface`, new API query parameter.
- For each new path: who can reach it (any app? any user? unauthenticated?), and is the input validated before use? Unvalidated new input is a candidate finding.
- Android specifics: `android:exported="true"` without a permission, an intent filter with no data scheme restriction, a `ContentProvider` with `exported=true`, cleartext (`http://`) traffic, a WebView with JavaScript enabled loading remote content.

**C. Auth and permission changes**
- Did a permission check move, weaken, or disappear? (Removed `onlyOwner`/role check, partner approval, `isAuthenticated` guard, `checkSelfPermission`, Firebase Auth check, Firestore rule change.)
- Did a function's visibility widen? (`private` → `public`, `internal` → `public`, new public API, new admin endpoint.)
- Did the trust model change? Say in one line who can now do what that they could not before. "Anyone can now call X" is a finding; "the same role, different code path" usually is not.

**D. Secret handling**
- Does the diff ADD a secret, token, password, API key, or keystore password? Cite file+line only — never copy the value into any output, report, or chat. Tell the user to rotate it.
- Does it log, toast, or return a secret? (Logcat lines with tokens, error messages echoing credentials, `printStackTrace` of auth responses.)
- Does it weaken storage? (Plaintext PIN/token storage, `SharedPreferences` without encryption for credentials, hardcoded fallback key.)
- Does it send secrets over an insecure channel? (HTTP instead of HTTPS, token in a URL query string, token in a GET request.)

**E. State, money, and logic (when the code touches them)**
- Double state updates for one logical action (balance/streak decremented twice).
- Arithmetic without checks on untrusted values (overflow, negative amounts, zero-amount transfers).
- External call before state update (checks-effects-interactions violation).
- Unbounded loops over user-controlled collections; loops that call out per item.
- Time-dependent security logic (expiry, streak day boundaries) that a caller can manipulate.

**F. Invariant check**
- Test every HIGH-file change against the phase-2 invariant list. A change that breaks an invariant is a candidate finding even if no checklist item above fires — cite the invariant verbatim.

### 2. Test coverage — per changed function

- For each changed function, find its tests: search the test tree (`grep -rn "functionName" test/` locally, or `search_code` via the GitHub connector) and check whether the diff itself adds or updates a test for it.
- Record per function: `tested` (YES / NO / PARTIAL), and the test file+line when YES.
- Apply the elevation rules: NEW function + NO tests → elevate one band. MODIFIED validation + UNCHANGED tests → HIGH risk, flag it. Complex logic (> 20 lines changed) + NO tests → HIGH risk, flag it.
- A missing test is never, on its own, a security finding — it is a coverage gap that raises the severity of a real finding and is listed in the coverage table.

### 3. Blast radius — count callers, don't guess

- For each changed function in a HIGH or MEDIUM file: count callers with `grep -rn "functionName(" --include="*.kt" --include="*.java" --include="*.ts" .` locally, or `search_code` via the GitHub connector when there is no checkout.
- Classify: 1–5 callers LOW, 6–20 MEDIUM, 21–50 HIGH, 50+ CRITICAL.
- Also count the reverse: what the changed function now calls that it didn't before (new dependencies = new trust assumptions — list them).
- A caller count is a number from a real search, never an estimate. If the search could not run, record `blast radius: unknown (no checkout)`.

### 4. Score every candidate finding — the rubric, applied here

Score 0–2 on each axis (from the main skill): reachability, impact, history. Total 5–6 CRITICAL, 4 HIGH, 2–3 MEDIUM, 0–1 LOW. Write the three numbers next to every finding — a severity without its three scores is not scored.
- A candidate with no file+line evidence is dropped to the `suspicions` list, never scored, never counted.

## Return contract

Return exactly this, nothing else:

- **findings[]:** each with `id` (F1, F2…), `severity` (CRITICAL/HIGH/MEDIUM/LOW), `scores` (reachability/impact/history), `title`, `file`, `line` (new-version line number), `commit` (current PR head or commit hash), `before` (verbatim old code, max 5 lines), `after` (verbatim new code, max 5 lines), `change` (what behaviour changed, one line), `security` (why it matters, with the history fact behind it — commit hash + message when the removed code came from a fix), `regression` (YES/NO + fix commit when YES).
- **suspicions[]:** claims without file+line evidence, each with `claim` and `why_unproven` — never scored.
- **coverage[]:** per changed function: `function`, `file`, `tested` (YES/NO/PARTIAL), `test_file` (or "none"), `elevation` (raised a band or not, and why).
- **blast_radius[]:** per changed function in HIGH/MEDIUM files: `function`, `callers` (number or "unknown"), `band` (LOW/MEDIUM/HIGH/CRITICAL), `new_calls` (functions it now calls that it didn't before).
- **invariants_broken[]:** each with `invariant` (verbatim from phase 2) and `file`+`line` that breaks it.
- **clean_files[]:** HIGH/MEDIUM files reviewed with zero findings — named, so the report can say what was checked and found clean.
- **not_checked:** files or hunks cut off by budget, each with why.

## Rules

- Every finding needs file+line evidence and a before/after pair. No evidence, no finding.
- Never copy a secret value anywhere. File+line only.
- Judge the change against the baseline, not against an ideal codebase. Pre-existing issues outside the diff go in one `pre-existing (out of scope)` line each, never scored as findings of this change.
- A refactor is HIGH until proven LOW: if you cannot prove the behaviour is identical (same checks, same order, same callers), say so and keep the higher severity.
