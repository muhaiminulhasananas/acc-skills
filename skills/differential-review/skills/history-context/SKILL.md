---
name: history-context
description: "Use after intake in a differential review, before any checklist analysis: for every removed line and re-added pattern, trace git blame and pickaxe history to find why the old code existed and whether the change is a regression of a previous fix."
---

# History Context (Differential Review, Phase 2)

Your job: answer, for every removed line that matters, "why did this code exist, and who removed it before?" You do no checklist analysis and no exploit scenarios. You return a per-hunk history record — the next phase scores findings against it.

## What you receive

The intake return: source (PR / commit range / pasted diff), the classified file list, the work order, the tier, and the limits. If the intake return says `blocked`, stop — there is nothing to trace.

## Steps

### 1. Set up read-only git access

- **Local checkout:** use `muse.exec` with read-only git only: `git log`, `git blame`, `git show`, `git diff`. Never `git checkout`, `git reset`, `git clean`, or any command that moves HEAD, touches the working tree, or deletes anything.
- **No local checkout, GitHub repo accessible:** use the GitHub connector read tools — `list_commits` (with a path filter per file), `get_file_contents` at the base commit for the before version. `search_code` can find when a pattern existed, but it searches the current tree, not history — never claim a search_code hit proves a historical fact. Per-file history is CHEAP here: one `list_commits` call with the `path` filter returns the commits that touched that file (newest first) — use that instead of any tree walk. Without local git there is no true line blame: a file's touching commits prove the file changed then, not that a specific line came from that commit — label every such attribution `file-level history (no line blame available)` and never upgrade it to a line-level claim. The intake rate-limit gate applies here too: on the first HTTP 429, stop and return what was traced plus `not_checked` for the rest.
- **Pasted diff with no repo:** skip blame entirely. Record `history: unavailable (no repo)` for every hunk and fall back to step 4 (pattern matching against the diff text only). Never invent a commit.

### 2. Blame every removed line (HIGH files first, then MEDIUM)

For each removed (`-`) line in the work order, up to 30 hunks per file (removed lines first):

- `git blame <base> -- <file>` on the removed line's original line number, or `git log -L <start>,<end>:<file>` for the exact hunk.
- Record: commit hash, author, date, and the full commit message of the commit that added the line.
- Then read that commit: `git show <hash> --stat` and its message. Classify it:
  - **security-fix** — message contains fix/security/CVE/vulnerability, or the diff shows a check being added.
  - **hardening** — message contains harden/validate/protect/auth, or the code is a check with no feature context.
  - **feature** — the line arrived with a feature.
  - **unknown** — message is vague ("fix stuff", "update") — say so, do not guess.

### 3. Pickaxe: was this pattern removed before, and is it coming back?

For each removed security-relevant pattern (a `require`/`check`/`if` guard, an auth check, a validation call):

- `git log -S "<exact removed code>" --all --oneline` — every commit that added or removed that string.
- `git log -S "<pattern>" --all --grep="security\|fix\|CVE" --oneline` — whether any of those commits was a security fix.
- **Regression test:** if the pattern was added in a security-fix commit, later removed, and now re-added (or its removal is what the current diff does), that is a REGRESSION — the single most important output of this phase. Record the full chain: fix commit → removal commit → current diff.
- Also check the reverse: code the current diff ADDS that was previously removed for security — `git log -S "<added code>" --all -p` and look for a removal commit with a security message.

### 4. Pattern matching when there is no history

When the repo is unavailable, scan the diff text itself for the red-flag shapes and record them as `unverified by history`:
- Removed lines matching `require|assert|check|validate|if.*==|permission|onlyOwner|isAuthenticated|verify`.
- Added lines matching `exported|intent-filter|WebView|loadUrl|http://|apiKey|password|token`.
- These are leads for phase 3, not findings — label them clearly.

### 5. Build the baseline invariant list

From the before version of each HIGH file (read with `muse.read` or `get_file_contents` at base), write down in one line each:
- What must ALWAYS be true (e.g. "blocking can only be disabled with partner approval").
- What must NEVER happen (e.g. "the PIN is never stored in plaintext").
- Which validation pattern the file relies on (e.g. "every Firestore write checks the partner email").
Phase 3 tests each change against these invariants; a change that breaks one is a finding even if the code "looks fine".

## Return contract

Return exactly this, nothing else:

- **hunks[]:** each with `file`, `new_line` (line number in the new version, or "removed"), `old_line`, `removed_code` (verbatim, max 3 lines), `added_by` (commit hash + date + message, or "unknown"), `added_by_class` (security-fix / hardening / feature / unknown), `history_note` (one line: why the code existed).
- **regressions[]:** each with `pattern`, `fix_commit` (hash + message), `removal_commit` (hash + message, if any), `current_diff_action` (removed / re-added), `severity_hint` (CRITICAL if the fix commit was security-related).
- **invariants[]:** each with `file`, `invariant` (one line, ALWAYS/NEVER form).
- **unverified_leads[]:** red-flag shapes found without history (pasted-diff case only), each with `file`, `line`, `shape`.
- **history_coverage:** files with full blame / partial / unavailable, and why.
- **not_checked:** anything the budget cut off (files or hunks beyond 30 per file).

## Rules

- A blame result is a fact; an interpretation of why code existed is a judgement — label which is which.
- Never claim a commit says something it doesn't. Quote the message verbatim.
- Never skip phase 2 because "history takes too long" — the original skill's own rule, kept: regressions hide in history, not in the diff.
- If a removed line's adding commit cannot be found (shallow clone, squashed history), say `history unavailable for this hunk` — never fill the gap with a guess.
