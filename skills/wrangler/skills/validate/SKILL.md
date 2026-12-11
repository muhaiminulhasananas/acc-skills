---
name: validate
description: "Use after a Wrangler change, before reporting it done: regenerate types, dry-run, run the project's checks, verify the requested behaviour, and report what changed and what is still unproven."
---

# Validate (Wrangler, Phase 4)

Your job: prove the change works — or say plainly where it is unproven. You do not make new changes; if validation finds a defect, report it and hand back to the apply phase instead of fixing it silently.

## What you receive

The inspect brief, the docs return, and the apply return (what changed, target, commands run, URLs).

## Steps

### 1. Types and project checks

- After changing config or bindings in a TypeScript project, regenerate types with the project's `wrangler types` command rather than hand-editing generated declarations.
- Run the relevant existing typecheck or tests (the project's own scripts, from the inspect brief). Record each result with its exit status. A skipped check is recorded as skipped, never as passed.

### 2. Dry-run the deployment

- For deployment changes, use the project's build workflow and `wrangler deploy --dry-run` where supported, with the intended config and environment.
- A successful dry run checks the build and packaging; **it does not prove remote resources or runtime behaviour work.** Say so in your return — never present a dry run as a deployment proof.

### 3. Verify the requested behaviour

- Use task-specific local or remote checks as appropriate to the requested work: hit the deployed URL, check the binding resolves, confirm the secret is set (by behaviour, never by printing its value), confirm the Preview serves the branch.
- For Previews, a returned URL does not validate behaviour that depends on bindings Wrangler reports as missing. Validate the behaviour the user requested, using Preview-specific logs and configuration when needed.
- Writes to production resources, destructive testing, and deletion of named Previews must match the user's explicit intent — if the intent is unclear, do not run them; record them as unvalidated.

### 4. Report — the final return

Report what changed, the target environment, checks performed, and any unresolved validation gaps. Link the documentation used when the result depends on current command or configuration behaviour.

## Budget

At most 4 verification commands. If a check cannot run (needs a credential, a live resource, or the user's phone), record it as an unvalidated gap — do not fake it and do not keep retrying.

## Return schema

```yaml
typecheck: <pass|fail|skipped — with command + exit status>
tests: <pass|fail|skipped — with command + exit status>
dry_run: <pass|fail|not-applicable — with command + exit status>
behaviour_checks: [<what was checked + result, one line each>]
deployed_url: <URL or null>
unresolved_gaps: [<what is still unproven and why, or "none">]
docs_used: [<URL, one line each>]
verdict: <done|done-with-gaps|failed>
```

`verdict: done` requires every check that could run to have passed and no unresolved gaps. Anything else is `done-with-gaps` or `failed` — and the gaps are named, not hidden.
