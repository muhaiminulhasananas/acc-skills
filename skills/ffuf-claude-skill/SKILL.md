---
name: ffuf-claude-skill
description: "Fuzz the user's OWN web apps with ffuf to discover hidden paths, parameters, and files — scope gate, planned wordlists, safe rate limits, and triaged findings. Use when the user asks to fuzz, enumerate, or discover hidden content on an app or API he owns or has explicit permission to test. Never use on a site he does not own."
---

# ffuf Web Fuzzing (Muse)

Discover hidden paths, parameters, and files on the user's **own** web apps with
ffuf (Fuzz Faster U Fool) — one phase at a time, one dedicated agent per phase,
with a hard scope gate underneath. Built from the method of jthack's
`ffuf_claude_skill` (read in full 2026-11-16) and rebuilt as a Muse-native skill:
the original was one flat file with no scope check, no plan step, no dry run,
no result schema, and a login brute-force pattern; this version fixes all of that.

## Scope gate — read first, never skipped

**ffuf sends real HTTP requests at speed. It is only ever run against a target
the user owns or has explicit written permission to test** — his own ShopExample
deployment (Vercel preview / production he controls), his own Supabase-backed
API, his own ExampleApp backend, or a local/staging copy. **Never fuzz a
third-party site, a competitor, a client, or any URL the user did not name as his
own.** If ownership or permission is not established, STOP and ask — do not
run, do not "just try a small scan".

Out of scope, always:
- Login / password brute force and credential stuffing (the original's POST
  login pattern is deliberately NOT carried over).
- Any target the user does not own or have explicit permission to test.
- Fuzzing a production app at full speed — production runs are always
  rate-limited (see `references/wordlists.md`).
- Secrets in commands or chat: never ask the user to paste a token, cookie, or
  password. Authenticated fuzzing uses a `req.txt` file he captures himself
  (browser DevTools / Burp), and tokens are redacted in every report.

## When to use

- the user asks to find hidden directories, files, API endpoints, parameters, or
  subdomains on his own app or API.
- the user asks to check his own deployed app (e.g. a ShopExample Vercel URL) for
  exposed backup, config, `.git`, or admin paths.
- the user hands over ffuf JSON output and asks what is interesting in it.

## When NOT to use

- Any URL that is not the user's own or explicitly permitted — stop and ask.
- A single quick check of one URL (use `browser.open` or `curl` directly).
- Login brute force, vulnerability exploitation, or payload fuzzing for
  SQLi/XSS/command injection — this skill discovers content; it does not
  exploit it.
- A target that is already known to be someone else's (competitor, public
  demo, tutorial site such as ffuf.me) — out of scope.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents don't inherit context). Phases run in order; a phase's
"success" report is never evidence on its own — verify the files on disk
before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Ownership/permission gate, baseline recon, install check, run folder |
| 2. Plan | `skills/plan/SKILL.md` | Fuzz mode, wordlist, filters, rate budget, dry-run command |
| 3. Run | `skills/run/SKILL.md` | Execute ffuf via `muse.exec`, save JSON, watch for blocks |
| 4. Analyze | `skills/analyze/SKILL.md` | Triage findings, severity tiers, report, follow-up fuzz plan |

Phase 1 is mandatory and can stop the whole run. Phase 2's dry run (5-entry
wordlist) must pass before any full run. Never skip ahead to running ffuf.
Exception: when the user hands over ffuf JSON directly with no run, dispatch
only Phase 4 (analyze) — the scope gate still applies to any follow-up
fuzzing it suggests.

## Fixed budgets (defaults — change only with a stated reason)

| Setting | Production (own live app) | Staging / preview | Local |
|---|---|---|---|
| Rate | `-rate 2 -t 10` | `-rate 10 -t 20` | no limit, `-t 40` |
| Max time per job | `-maxtime-job 120` | `-maxtime-job 300` | `-maxtime-job 300` |
| Recursion depth | 1 | 2 | 2 |
| Default wordlist | `common.txt` (~4.6k) | `directory-list-2.3-medium.txt` | medium or large |
| Auto-calibration | `-ac` always | `-ac` always | `-ac` always |

- `-ac` is mandatory in every command. Without it the results are noise.
- Every run saves JSON: `-o <run-folder>/results.json -of json`.
- Every run lives under `~/workspace/ffuf-runs/<slug>/` with the exact command,
  the wordlist name, and the start time recorded in `run-notes.md`.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order.
- `muse.exec` — `ffuf --version`, baseline `curl`, and the ffuf runs themselves.
- `muse.read` / `muse.write` — run folder, `req.txt`, reports.
- `scripts/ffuf_helper.py` — analyze JSON results, build `req.txt` templates,
  generate numeric wordlists. Local only; it never sends a request.
- `browser.open` — only to read ffuf/SecLists docs; never to probe the target.

## Rules that never bend

- No run without the Phase 1 scope gate passing. A vague "test this site"
  with no ownership signal stops the run.
- Never claim a finding that is not in the saved JSON output. A status code,
  size, or URL in the report must trace to a row in `results.json`.
- Never present a 403/404 as a vulnerability — it is a finding only if its
  size, timing, or content differs from the baseline.
- Never paste a live token, cookie, or password into chat, a command, or a
  file that leaves the workspace. Redact as `<redacted>` in every report.
- Never retry a blocked run (403 storm, WAF block, rate-limit page) by
  raising threads or rate — back off, lower the rate, and tell the user.
- Approval before any outward action: fuzzing is itself an outward action,
  so the plan (target, wordlist size, rate) is shown to the user and confirmed
  before Phase 3 runs on a production URL.
- Say what was not checked. Every report ends with coverage and limits.

## Worked example

the user: "Check my ShopExample staging URL for hidden admin or backup paths."
Scope confirms the staging URL is his Vercel preview deployment and records
the baseline (404 size, 403 behaviour). Plan picks directory mode,
`common.txt` + `-e .bak,.old,.txt`, `-rate 10 -t 20`, `-ac`, dry run first.
Run executes, saves `results.json`, spots a 403 storm at 60% and stops
rather than hammering. Analyze triages: `/admin` returns 403 at a different
size from baseline (worth a follow-up), `/.git/HEAD` returns 404 (not a
finding), and the report lists exactly what was and was not covered.
