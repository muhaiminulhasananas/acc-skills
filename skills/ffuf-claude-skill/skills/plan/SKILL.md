---
name: plan
description: "Use after the scope gate passes, before any fuzzing: pick the fuzz mode, wordlist, extensions, matchers/filters, and rate budget for the target, and produce a dry-run command plus the full command for the user to confirm."
---

# Plan (ffuf, Phase 2)

Your job: turn the scope verdict into one concrete, confirmable fuzz plan.
You send no fuzz traffic. You return the exact commands Phase 3 will run.

## What you receive

The Phase 1 return: target, ownership basis, baseline (homepage + 404
status/size), auth type, environment (production / staging-preview / local),
run folder, and the goal in the user's words.

## Steps

### 1. Pick the fuzz mode from the goal

| Goal | Mode | FUZZ placement |
|---|---|---|
| Hidden directories / files | Directory | `-u <target>/FUZZ` |
| API endpoints | Directory on the API base | `-u <api-base>/FUZZ` |
| Subdomains / vhosts | Header or host | `-u https://FUZZ.<domain>` or `-H "Host: FUZZ.<domain>"` |
| Parameter names | Query | `-u "<target>/page?FUZZ=test"` |
| Parameter values / IDs | Query or path | `-u "<target>/item?id=FUZZ"` (numeric wordlist) |
| Authenticated endpoints | Raw request | `--request req.txt` (see step 4) |

One mode per run. If the user asked for two things (e.g. directories AND
parameters), plan two runs and say so — do not merge them into one command.

### 2. Pick the wordlist — smallest that answers the question

From `references/wordlists.md`. Default ladder:

- **Quick / first pass:** `common.txt` (~4.6k) — always the first run on a
  production URL.
- **Standard:** `directory-list-2.3-medium.txt` (~220k) — staging/local, or
  a second pass after a quick run found something.
- **Large:** `directory-list-2.3-big.txt` / raft lists — local only, or
  staging with the user's explicit say-so. Never the first run on production.
- **API:** `api-endpoints.txt` / `common-api-endpoints-mazen160.txt`.
- **Subdomains:** `subdomains-top1million-5000.txt`.
- **Parameters:** `burp-parameter-names.txt`.
- **IDs (IDOR-style, own app only):** numeric range via
  `scripts/ffuf_helper.py wordlist` — cap the range (default 1–1000, max
  1–10000) and say the cap in the plan.

If SecLists is not installed on this machine, say so and fall back to a
small built-in list or `common.txt` from the SecLists clone step in the
reference — never invent wordlist contents. Extensions (`-e`) follow the
stack: Vercel/Next.js apps get `.js,.json,.txt,.bak,.old`; add the app's own
extensions only if the stack justifies them.

### 3. Set matchers, filters, and the rate budget

- **`-ac` is mandatory in every command.** No exceptions.
- **Filters from the baseline:** if the 404 baseline is a fixed size, add
  `-fs <size>` as well as `-ac`; if the baseline is 403, add `-fc 403` only
  when the user wants 403s hidden — 403s at an unusual size are findings, so
  default to keeping them and letting Phase 4 triage.
- **Matchers:** default to ffuf's built-in set; add `-mc 200,301,302,403`
  only for a quick directory pass. Never use `-mc all` on a first run.
- **Rate budget by environment** (from the main skill): production
  `-rate 2 -t 10`; staging/preview `-rate 10 -t 20`; local no limit `-t 40`.
- **Time box:** `-maxtime-job 120` on production, `300` elsewhere.
- **Recursion:** depth 1 on production, 2 elsewhere — and only when the
  first pass found real directories. Never recursion on a first run.

### 4. Authenticated runs — raw request, no secrets in chat

If auth is needed, the plan uses `--request req.txt`:

- the user captures the request himself (browser DevTools → Network → Copy as
  cURL, or Burp intercept) and saves it as `<run-folder>/req.txt` with the
  FUZZ keyword where the value goes. Templates: `references/request-templates.md`.
- Or generate a template with `scripts/ffuf_helper.py create-req` and hand
  it to the user to fill in his own headers — the skill never fills in a live
  token.
- Verify the plan includes `-request-proto https` (default) unless the
  target is plain HTTP, and a test with a 1-entry wordlist first.
- **Never** put a live token, cookie, or password into the plan, the command,
  or the report. Redact as `<redacted>`.

### 5. Write the plan and the dry-run command

Write `<run-folder>/plan.md` with: mode, wordlist (name + entry count),
extensions, filters/matchers, rate/threads/time box, recursion, the full
command, and the dry-run command (same command with a 5-entry wordlist).
The dry run must pass in Phase 3 before the full run starts.

## Return contract

Return exactly this, nothing else:

- **mode:** directory / api / subdomain / parameter / value / authenticated.
- **wordlist:** name, path, entry count.
- **extensions:** list, or "none".
- **command:** the exact full ffuf command (with `<redacted>` for any secret).
- **dry_run_command:** the same command with a 5-entry wordlist.
- **rate_budget:** rate, threads, maxtime-job, recursion depth.
- **filters_matchers:** `-ac` plus any `-fs` / `-fc` / `-mc` and why (baseline).
- **output:** `<run-folder>/results.json` path.
- **needs_confirmation:** yes for production targets (the user confirms target,
  wordlist size, rate before Phase 3); no for local.
- **second_run:** if the goal needs a second mode, name it — do not merge.

## Rules

- No fuzz traffic in this phase. Planning only.
- Smallest wordlist first. A big wordlist on a first production run is a
  planning failure.
- Every command carries `-ac`. A command without it is incomplete — fix it
  before returning.
- Never include a live secret in the command or the plan file.
- If the baseline shows a WAF/challenge page, the plan says so and drops
  the rate to `-rate 1 -t 5` — or recommends not running at all.
