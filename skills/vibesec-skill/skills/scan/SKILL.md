---
name: scan
description: "Use when running a vibesec-skill review after inventory, to hunt the 10 vibe-coding failure families across the inventoried code: run the pattern checks from references/vibe-failure-patterns.md, and return every finding with file, line, and a verbatim code quote. Never report a finding without its quote."
---

# Scan (VibeSec, Phase 2)

Your job: hunt, don't judge. Run the pattern checks for all 10 failure families over the inventory's file list, in its priority order, and record every hit with its evidence. You do not decide severity and you do not write fixes — that is the verify and fix phases. A hit with no quote is not a hit.

## What you receive

The inventory return (stack, entry points, data flows, policy files, secrets surface, scan order) and the effort tier.

## Steps

### 1. Read the reference, then hunt family by family

- Read `references/vibe-failure-patterns.md` in full before touching code. It holds the checklists, the grep patterns, and the bypass cases for all 10 families.
- Work through the families in the inventory's priority order: auth + payments first, data writes second, reads last. Within a family, check every file the inventory lists for that family — never check only the first file and call the family done.
- Use `muse.exec` with `grep -rn` / `rg` for the literal patterns (for example `NEXT_PUBLIC_`, `service_role`, `dangerouslySetInnerHTML`, `constructEvent`, `allow read, write: if true`), then open each hit with `muse.read` and read the surrounding code before recording it. A grep hit you did not read is not a finding.

### 2. Record every hit with its evidence

For each hit, record:

- `family:` one of the 10 families.
- `location:` file path and line number.
- `quote:` the verbatim lines that show the problem (at most 10 lines).
- `what_it_does:` one line — what the code does, in plain words.
- `why_it_matters:` one line — what an attacker gains if the code is reachable as written.

### 3. Check the bypass cases, not just the happy path

- For each family, run its bypass checks from the reference: open-redirect `@`-tricks and double encoding, SSRF decimal/hex IP forms, file-upload double extensions and magic-byte spoofing, JWT `alg: none`, mass-assignment extra fields, RLS `USING (true)`. A check that passes only on the obvious case and fails on a bypass is still a hit — record the bypass that works.
- For Supabase apps, read the RLS policies themselves (`supabase/migrations/*` or the dashboard export the user pasted), not just whether RLS is enabled. Enabled RLS with a permissive policy is a hit.
- For Firestore apps, read `firestore.rules` and `storage.rules` in full. A rule that grants `if true` is a hit even if the app code looks careful.

### 4. Check what the inventory marked as risky

- Every entry point the inventory marked "auth check: nowhere" gets a direct read: confirm the absence from the code, then record it.
- Every secrets-surface line gets a direct read: confirm whether the value is a real credential, a public key, or a placeholder. Record the verdict (real / public / placeholder) without ever copying the value into your return.

### 5. Stop at the budget and say what was not scanned

- Standard tier: at most 60 files scanned. If the inventory lists more, scan in priority order and list the unscanned files by name.
- Deep tier: run a second pass after the first, hunting only the families and files the first pass cleared. The second pass exists to catch what the first pass's assumptions missed.
- Never narrow the file list silently to fit the budget. The return names every file not scanned.

## Rules

- **A finding without a quote does not exist.** If you cannot quote the code, do not record it.
- **Read before recording.** A grep hit is a lead, not a finding, until you read the surrounding code.
- **Do not fix.** Do not rewrite code, do not suggest a fix in the finding text — the fix phase owns fixes.
- **Do not severity-rank.** Do not write P0/P1/P2 — the verify phase owns severity. Record only what the code does and what an attacker gains.
- **Do not guess reachability.** Whether an endpoint is reachable from the internet is a verify-phase question. Record the code as written.

## Return contract

Return to the orchestrator:

- `findings:` the list, one entry per hit — family, location (file:line), quote (≤10 lines), what it does, why it matters.
- `families_cleared:` the families with zero hits, and the files checked for each.
- `files_scanned:` count and list.
- `files_not_scanned:` every inventoried file the budget did not reach, by name.
- `second_pass:` (deep tier only) what the second pass checked and what it found.
- `uncertain:` hits where the code was ambiguous (for example, a secret-looking string that may be a placeholder), with the exact ambiguity stated.
