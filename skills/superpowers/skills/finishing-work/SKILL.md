---
name: finishing-work
description: "Decide what happens to finished work - merge it, push it as a pull request, or keep it as-is - after the tests are green. Use when implementation is complete and all tests pass and the work needs integrating. Do NOT use before the tests pass, and never offer to discard work unprompted."
---

# Finishing Work (Muse)

Implementation is complete and the tests are green. Now decide what happens to the work — that decision belongs to your human partner, not to you.

**Core principle:** Verify tests → present options → execute the choice → clean up.

## Step 1 — Verify first

Run verification-before-completion (`skills/verification-before-completion/SKILL.md`): the FULL test suite fresh on the tree you are about to integrate, or open the artifact and read it for non-code work. If anything fails, report the failures and stop — the menu comes after a green result. A green run earlier in the session proves only the tree it ran on.

## Step 2 — Detect the context

- **In a git repo** (`git rev-parse --git-dir` succeeds): note the current branch and the base branch (usually named in the plan or the conversation; if unknown, ask — merging into the wrong base is expensive to undo).
- **Workspace-only work** (artifacts, documents, files under `~/workspace/`): there is nothing to merge — the deliverable is the file or artifact itself. Skip to Step 3 with the "keep" outcome in mind.

## Step 3 — Present the options

Use `muse.create_options` when the choices are bounded. Present exactly these:

```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep as-is (I'll handle it later)
```

Wait for the answer. The integration decision is theirs. Discarding the work is never on this menu — it happens only if they explicitly ask for it (Step 5).

## Step 4 — Execute the choice

**Merge locally:** switch to the base branch, pull, merge the feature branch, then re-run the full test suite on the merged result. If the merged result fails, stop — leave branch and work in place and investigate. Nothing has been pushed, so the merge is local and recoverable. Only when the merged result is green: delete the feature branch (`git branch -d`).

**Push and create a PR:** push the branch, then create the pull request against the base branch with the repo's conventions (PR template if one exists) and report the URL. Keep the workspace — PR feedback gets fixed there.

**Keep as-is:** report the branch name and the file/artifact paths. Done.

## Step 5 — Discard (explicit request only)

Only when your human partner asks in so many words to throw the work away. Confirm first, listing exactly what will be deleted, and wait for them to type `discard`:

```
This will permanently delete:
- Branch <name>
- All commits: <commit-list>
- Files: <paths>

Type 'discard' to confirm.
```

"Yeah, get rid of it" does not count. For files, prefer recoverable deletion (`trash.put`) over permanent deletion. Never force-delete on your own initiative.

## Step 6 — Clean up

Remove scratch files and empty worktree directories you created (only ones under `.worktrees/` or `worktrees/` — anything else belongs to the host, leave it). If cleanup is refused because files exist only there (uncommitted plans, notes), show your human partner what is at stake and ask: commit them, move them, or delete them.

## Return

Report back: which option was chosen, what was merged/pushed/kept (with the PR URL when there is one), what was cleaned up, and the final verification output.
