---
name: scope
description: "Use first on every ffuf run, before any request is sent: prove the target is the user's own app or explicitly permitted, capture the baseline response, check ffuf is installed, and set up the run folder. Stops the run if ownership or permission is not established."
---

# Scope (ffuf, Phase 1)

Your job: prove this run is allowed, learn how the target normally answers,
and set up the run folder. You send no fuzz traffic. You run no ffuf scan.
You return a scope verdict the orchestrator acts on.

## What you receive

The target URL (or API base) the user named, what he wants found, and any context
the orchestrator has (e.g. "my ShopExample staging URL", "my own Vercel app").

## Steps

### 1. The ownership / permission gate — mandatory, no exceptions

Establish ONE of these before anything else:

- **Owned:** the URL is the user's own deployment — his ShopExample app on Vercel
  (production or preview), his own Supabase-backed API, his own ExampleApp
  Tracker backend, or a local/staging copy he controls. Confirm from context
  (memory, earlier conversation, the Vercel project) — not from a guess.
- **Explicitly permitted:** the user states he has written permission to test it
  (e.g. a bug-bounty scope, a client authorisation). Record who gave it and
  what it covers, in one line.

If neither is established: **STOP. Return `verdict: STOP` with the exact
question to ask the user.** Do not run a "small test scan", do not probe the
target to check ownership, do not proceed to planning. A competitor's site,
a public demo, a tutorial target, or a URL the user merely pasted without
claiming it is his is NOT in scope.

Also out of scope even for owned targets: login/password brute force and
credential stuffing — say so if asked, and stop that part of the request.

### 2. Check ffuf is installed

Run `ffuf --version` via `muse.exec`. If it is missing, return the install
command for this machine (`go install github.com/ffuf/ffuf/v2@latest`, or
`brew install ffuf` on macOS) and stop — do not proceed to planning until
ffuf exists. Record the version in your return.

### 3. Baseline recon — one quiet request per check, no fuzzing

- `curl -s -o /dev/null -w "%{http_code} %{size_download}" <target>/` — the
  normal homepage response.
- `curl -s -o /dev/null -w "%{http_code} %{size_download}" <target>/__definitely_not_here_9f3a__`
  — the known-missing path: this is the 404 baseline (status + size) every
  later finding is judged against.
- If the app needs auth, note the auth type (cookie / Bearer / API key) and
  whether the user will supply a captured `req.txt` himself. Never ask him to
  paste the token in chat.
- Record: homepage status/size, 404 status/size, any WAF/Cloudflare header
  or block page seen, redirect behaviour. If the baseline already blocks
  plain `curl` (403 / captcha / challenge page), flag it — the run will
  need a gentler plan or a different approach, and Phase 3 must not hammer it.

### 4. Set up the run folder

Create `~/workspace/ffuf-runs/<slug>/` (slug from the target + date, e.g.
`shop-example-staging-2026-11-16`). If that folder already exists (a second
run the same day), append `-2`, `-3`, and so on — never overwrite an
earlier run's evidence. Write `run-notes.md` with: target URL,
ownership basis (one line), ffuf version, baseline status/sizes, date/time,
and the goal in the user's words. All later phases write into this folder.

## Return contract

Return exactly this, nothing else:

- **verdict:** `GO` or `STOP`.
- **target:** the exact URL to fuzz.
- **ownership_basis:** one line — owned (which app/deployment) or permitted
  (who, what scope). If `STOP`, write what is missing instead.
- **ffuf_version:** version string, or "not installed" + install command.
- **baseline:** homepage status/size, 404 status/size, redirect/WAF notes.
- **auth:** none / cookie / bearer / api-key — and whether a `req.txt` is
  needed (never include the secret itself).
- **run_folder:** path created.
- **environment:** production / staging-preview / local — sets the rate
  budget in Phase 2.
- **stop_reason:** if `STOP`, the exact question to put to the user.

## Rules

- No fuzz traffic in this phase. Two quiet `curl` baseline requests at most.
- Never guess ownership. "Probably his" is not established — ask.
- Never put a token, cookie, or password in your return, in `run-notes.md`,
  or in chat. Redact as `<redacted>`.
- A `STOP` verdict is a successful phase, not a failure — report it plainly.
