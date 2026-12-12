---
name: terminal-ops
description: "Evidence-first terminal work in a repository: inspect before editing, fix narrowly, re-run the proving command, and report exact state — inspected, changed, verified, committed, pushed, or blocked. Use when asked to run something, check a repo, debug CI, or push a fix with proof."
---

# Terminal Ops

The failure mode this skill prevents is the confident report that outruns reality: "fixed and pushed" when the fix was never re-tested and the push never happened. Every claim in the final report must be backed by a command whose output you actually saw.

## Establish the surface first

Before touching anything, pin down:

- **Where:** absolute repo path, current branch, dirty/clean state (`git status --short`), and how far ahead/behind upstream.
- **Mode:** is the user asking to inspect, fix, verify, or push? "Check the repo" is read-only. "Push it" authorizes a push of existing work, not new edits. When the mode is ambiguous and the action is irreversible, ask.
- **Existing work:** unrelated local changes are not yours to stash, commit, or discard. Note them and work around them.

## Read the failure before fixing it

Reproduce first. Run the failing command, test, or CI step locally if possible and read the actual error — not a summary of it. Then read the implicated file. Fixing from the error message alone, without seeing the code, is how narrow bugs become broad churn.

Prefer the repo's own scripts (`npm test`, `make check`, `./scripts/ci.sh`) over improvised equivalents; they encode flags and environment the project depends on. If you must improvise, say what you ran and why it differs.

## Fix narrowly, prove locally

- One dominant failure at a time. Make the smallest change that addresses it.
- Re-run the *same* command that failed. Green on a different, easier command is not proof.
- Then widen: the affected test file, then the suite, then build/lint if relevant. Escalate only after the narrow proof passes.
- If the same failure signature repeats after two genuine attempts, stop retrying variations and re-diagnose — read more code, check assumptions, or report blocked with what you learned.

## State words, used exactly

Report status with precise vocabulary, and only the strongest word the evidence supports:

- **Inspected** — looked, changed nothing.
- **Changed locally** — edits exist in the working tree, unproven or proven only partially.
- **Verified locally** — the proving command was re-run and passed; name it.
- **Committed** — a commit exists; give its short hash and message.
- **Pushed** — the upstream branch actually moved; name branch and remote. A push command that errored, or a commit that exists only locally, is not pushed.
- **Blocked** — cannot proceed; state the blocker and what would unblock it.

## Report shape

```text
SURFACE   repo path · branch · mode
EVIDENCE  failing command and its key output line
ACTION    what changed (files, one line each)
PROOF     command re-run and result
STATUS    one of the state words above
```

## Example

"CI is red on the parser PR." → Inspect: branch `fix/parser`, clean tree, CI log shows `test_parse_empty` failing with `IndexError`. Reproduce locally: same failure. Read parser: indexes `tokens[0]` without an empty check. Fix: guard clause. Re-run that test: pass. Run parser suite: 42 pass. Commit `a1b2c3d fix(parser): handle empty input`. Push: `origin/fix/parser` updated. Report each step with its evidence — not "all fixed!"

## Pitfalls

- Working from memory of the repo instead of its current state; branches and files move.
- Destructive git (`reset --hard`, `clean -fd`, force-push) to make a problem disappear. These need explicit user instruction, every time.
- Committing unrelated dirty files because `git add -A` was convenient. Stage deliberately.
- Claiming CI will pass because local tests pass, when CI runs more (different OS, matrix, services). Say what's verified and what isn't.
- Long-running or hanging commands: set timeouts, and if a command hangs, report that as evidence rather than waiting forever.

## Deep reference

### Mode detection from phrasing

| User says | Mode | Authorized |
|---|---|---|
| "check / look at / what's wrong with" | inspect | read-only commands, no edits |
| "fix / debug / make it pass" | fix | narrow edits + local verification |
| "verify / confirm / is it green" | verify | run gates, report; edits only if asked |
| "commit it" | commit | stage intended files, commit; no push |
| "push it / ship it" | push | push existing commits; clarify if uncommitted work exists |
| "open a PR" | PR | push + create PR with summary/test evidence |

Ambiguity between adjacent modes (fix vs inspect) resolves to the less destructive reading, stated in the report. "Ship it" with failing tests: report the failure and ask, don't push red work silently.

### Surface resolution commands

```bash
pwd; git rev-parse --show-toplevel; git branch --show-current
git status --short; git log --oneline -3
git rev-list --left-right --count @{upstream}...HEAD 2>/dev/null  # ahead/behind
```

Monorepos: identify the package/subproject in scope; run its scripts, not root equivalents, unless CI does. Nested repos/submodules: note boundaries; commits in a submodule are separate operations.

### Reading failures

Full error output, not the last line: first error is usually causal, later ones cascade. Compiler errors: fix the first, recompile. Test failures: assertion diff + test name + file. CI failures: fetch the failing job log; identify whether it reproduces locally (environment differences: OS, versions, env vars, services, parallelism). Flaky vs deterministic: re-run the single failing test once; note result either way. Never fix from the error message alone — read the implicated code and its recent history (`git log -p -2 -- file`) when a regression is suspected; `git bisect` for "worked last week" with a testable criterion.

### Narrow-fix discipline

Smallest change that addresses the root cause; no drive-by refactors in a fix commit (separate commit/PR if worthwhile). If the fix grows beyond the failure (touching many files, changing interfaces), pause and report the expanded scope before proceeding. Preserve unrelated local work: stage by path/hunk (`git add -p`), never `git add -A` on a dirty tree you didn't create. Generated files: regenerate via the project's command rather than hand-editing.

### Verification escalation ladder

1. The exact failing command/test.
2. The containing test file/module.
3. Related modules (importers of changed code).
4. Full suite + build + lint/typecheck as CI runs them.
5. CI itself after push (watch/report result; don't claim green until it is).

Each rung's result reported; skipping rungs is fine when justified (huge suite, CI covers it) — saying so is mandatory.

### Commit and push mechanics

Commit message: imperative subject, body with why + evidence when non-trivial; follow repo convention (Conventional Commits if present). Check `git diff --cached` before committing — what's staged is what's committed. Push: confirm remote/branch, upstream tracking, no force unless explicitly instructed and understood (force-with-lease minimum). After push, verify upstream moved (`git status` clean/ahead 0, or remote ref check). PR creation: title/body with summary, test evidence, risks; link issues; don't request reviewers unasked if that's not the repo norm — follow the norm.

### Blocked reporting

Blocked means: missing credentials/access, failing infrastructure, ambiguous requirement with destructive options, repeated failure with same signature after genuine diagnosis. Report: what was tried (commands + outcomes), current state (nothing changed / partial change stashed where), what unblocks it and who can provide it. Partial work left in tree is stated explicitly so the user isn't surprised by a dirty repo.

### Command safety

Read before running repo scripts that install/network/delete (`curl | sh` never; install scripts inspected). Destructive commands (`rm -rf`, `git clean -fd`, `reset --hard`, DB drops) require explicit user instruction naming the target. Long commands: timeouts + background with log file for builds/servers; report how to stop anything you started. Secrets in command output: don't echo them into reports/logs; redact and note.

### Worked example: CI-only failure

"CI red, works on my machine." Inspect: CI log shows test failing on timezone assertion. Reproduce: `TZ=UTC pytest tests/test_dates.py` fails locally — CI is UTC, dev machine isn't. Fix: make test (and code, if code is wrong) timezone-explicit. Verify: failing test under TZ=UTC and local TZ, module suite, full suite. Commit, push, watch CI, report green with job link. State words track each step; "verified locally" before push, "pushed" after, "CI green" only when observed.
