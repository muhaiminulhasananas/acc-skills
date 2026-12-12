# Git Team Playbook — detail expansion

Companion to the main skill: the concrete conventions, commands, and
recovery moves behind the summary rules.

## 1. Choosing a branching strategy

| Strategy | Team | Release cadence | Fits |
|---|---|---|---|
| GitHub Flow | Any size | Continuous | SaaS, web apps, startups |
| Trunk-based | 5+ experienced, strong CI | Multiple deploys/day | High-velocity teams using feature flags |
| GitFlow | 10+, parallel supported versions | Scheduled | Enterprise, regulated, shrink-wrapped |

GitHub Flow rules: `main` protected and always deployable; branch from
`main` (`feature/user-auth`, `fix/login-bug`); open a PR when ready; merge
after approval + green CI; deploy immediately after merge.
Trunk-based rules: commits land on trunk or branches living 1–2 days maximum;
feature flags hide incomplete work so deploy ≠ release; CI gates every merge.
GitFlow rules: `main` holds production releases only; `develop` is the
integration branch; features branch from and return to `develop`; `release/x.y.z`
branches from `develop` and merges to both `main` and `develop`;
`hotfix/...` branches from `main` and merges to both. Adopt GitFlow only when
you truly support multiple released versions — otherwise its merge-back
ceremony is pure cost.
Decision test: if you can deploy `main` at any moment and never patch an old
version, GitHub Flow/trunk wins. If customers run version N-1 while you build
N+1, you need release branches whatever you call them.

## 2. Conventional Commits in full

Format: `<type>(<scope>): <subject>`, blank line, body explaining *why*,
blank line, footers (`Closes #123`, `BREAKING CHANGE: ...`).

| Type | For | Example subject |
|---|---|---|
| `feat` | New feature | `feat(auth): add OAuth2 login` |
| `fix` | Bug fix | `fix(api): handle null response in user endpoint` |
| `docs` | Documentation | `docs(readme): update installation instructions` |
| `style` | Formatting only | `style: fix indentation in login component` |
| `refactor` | Behaviour-preserving restructure | `refactor(db): extract connection pool to module` |
| `test` | Tests | `test(auth): add unit tests for token validation` |
| `chore` | Maintenance/deps | `chore(deps): update dependencies` |
| `perf` | Performance | `perf(query): add index to users table` |
| `ci` | CI/CD | `ci: add PostgreSQL service to test workflow` |
| `revert` | Undo a commit | `revert: revert "feat(auth): add OAuth2 login"` |

Subject: imperative mood, ≤ ~50 chars, no trailing period, specific enough
that `git log --oneline` reads as a changelog. Bad: `fixed stuff`, `updates`,
`WIP` in shared history. Good body: motivation, trade-off, migration note —
the diff already shows what changed.
Template: commit a `.gitmessage` with the type list and subject rules as
comments; enable per repo with `git config commit.template .gitmessage`.
Breaking changes: `!` after type/scope and/or a `BREAKING CHANGE:` footer —
this drives semantic-version majors when releases are automated.

## 3. Merge vs rebase, decided

Merge preserves exact history and the integration point; use it integrating
into shared branches, when several people worked on the branch, or when
others may have based work on it. Rebase replays your commits onto the target
for linear, bisectable history; use it updating your own feature branch with
latest `main`, when the branch is local or solely yours.
Standard pre-PR rebase:

```bash
git checkout feature/user-auth
git fetch origin
git rebase origin/main        # resolve conflicts commit by commit
# run tests
git push --force-with-lease origin feature/user-auth
```

Never rebase: branches others have pulled/based work on, protected branches
(`main`, `develop`), or already-merged history — rewriting shared history
breaks everyone's clones. `--force-with-lease` (never bare `--force` on a
shared remote) refuses to clobber pushes you have not seen.
Squash-merge is the third option: one commit on `main` per PR when the
branch's internal steps add no information; keep merge commits when the
steps themselves are the reviewable story. Pick one integration style per
repo and enforce it in hosting settings.

## 4. Pull requests

Title mirrors commit format: `feat(auth): add SSO support for enterprise
users`. Description template sections: **What** (brief), **Why**
(motivation/context), **How** (key implementation choices), **Testing**
(unit/integration/manual checkboxes), **Screenshots** for UI before/after,
**Checklist** (style, self-review, comments for complex logic, docs updated,
no new warnings, tests pass, issues linked), `Closes #123`.
Reviewer checklist: solves the stated problem? Edge cases handled? Readable?
Tests sufficient and meaningful? Security concerns? History clean?
Author checklist: self-review done before requesting review; CI green (tests,
lint, typecheck); size reasonable (< ~500 changed lines ideal — split larger
work into stacked PRs); single feature/fix; description explains the change.
Draft PRs get early direction feedback; "ready" means CI green + self-review.

## 5. Conflicts

Preview: `git merge --no-commit --no-ff <branch>` on the target, or check
hosting UI mergeability. On conflict, `git status` lists files; markers show
`<<<<<<< HEAD` (current branch), `=======`, `>>>>>>> feature/...` (incoming).
Resolve by intent: read both changes and their commit messages, produce the
combined correct code, delete markers, `git add`, continue/commit. Tools:
`git mergetool`; wholesale `git checkout --ours <file>` / `--theirs <file>`
only when one side is entirely right (generated files, lockfiles you will
regenerate). During rebase: `git rebase --continue` after each fix,
`--abort` to bail out safely, `--skip` only if the commit is truly obsolete.
After resolving, run tests for the touched area — a clean textual merge can
still be semantically wrong (both sides renamed different callers).
Prevention: small short-lived branches, rebase onto `main` frequently,
communicate about shared files, feature flags instead of long branches,
merge PRs promptly. `git rerere` remembers resolutions across repeated
rebases of the same branch.

## 6. Branch naming and cleanup

`feature/<slug>` or `feature/JIRA-123-<slug>`; `fix/<slug>` or
`fix/456-<slug>`; `hotfix/<slug>` for production; `release/1.2.0`;
`experiment/<slug>` / `poc/<slug>` for throwaways. Lowercase, hyphens, no
personal names.
Cleanup: `git fetch -p` prunes remote-tracking refs of deleted branches;
delete merged locals with `git branch --merged main` reviewed before piping
to `git branch -d` (safe: refuses unmerged); `-D` forces — know why first.
Delete remote branch: `git push origin --delete feature/user-auth` (or let
the host auto-delete on merge). Stash: `git stash push -m "WIP: ..."`,
`list`, `pop` (apply + drop), `apply stash@{2}` (keep), `drop stash@{0}`.
Stashes are invisible to teammates and easy to forget — prefer a WIP commit
on a scratch branch for anything older than an hour.

## 7. Releases and versioning

Semantic versioning `MAJOR.MINOR.PATCH`: major = breaking, minor =
backward-compatible feature, patch = backward-compatible fix
(1.0.0 → 1.0.1 → 1.1.0 → 2.0.0). Annotated tags carry the release message:
`git tag -a v1.2.0 -m "Release v1.2.0 ..."` with Features/Fixes/Breaking
sections; `git push origin v1.2.0`; list with `git tag -l`; delete local
`git tag -d v1.2.0` and remote `git push origin --delete v1.2.0` (deleting a
published tag is a coordination event, not a tidy-up). Changelog from
history: `git log v1.1.0..v1.2.0 --oneline --no-merges`, or
`npx conventional-changelog -i CHANGELOG.md -s` when commits are
conventional. Tags are immutable once others may have fetched them.

## 8. Configuration worth setting

```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
git config --global init.defaultBranch main
git config --global pull.rebase true        # rebase, don't merge-commit, on pull
git config --global push.default current    # push current branch only
git config --global help.autocorrect 1
git config --global diff.algorithm histogram
git config --global color.ui auto
git config --global rerere.enabled true
```

Aliases (in `~/.gitconfig`): `co`, `br`, `ci`, `st`, `unstage = reset HEAD --`,
`last = log -1 HEAD`, `visual = log --oneline --graph --all`,
`amend = commit --amend --no-edit`, `undo = reset --soft HEAD~1`,
`contributors = shortlog -sn`. Keep team-mandated config in repo docs/hooks,
not in one person's global file.
`.gitignore` essentials: dependencies (`node_modules/`, `vendor/`), build
output (`dist/`, `build/`, `*.o`, `*.exe`), env files (`.env`, `.env.local`,
`.env.*.local` — commit a `.env.example` with names only), IDE (`.idea/`,
`.vscode/`, `*.swp`), OS files (`.DS_Store`, `Thumbs.db`), logs (`*.log`,
`logs/`), coverage, caches (`.cache/`, `*.tsbuildinfo`). A committed secret is
rotated first, history-cleaned second — ignore rules prevent, they don't cure.

## 9. Everyday workflows

New feature: update `main` (`git checkout main && git pull`), branch
(`git checkout -b feature/user-auth`), commit in logical steps, push with
upstream (`git push -u origin feature/user-auth`), open PR.
Updating a PR: more commits on the branch, push; or amend/rebase + force-with-
lease if the repo prefers tidy history — agree which.
Syncing a fork: `git remote add upstream <original>` once, `git fetch
upstream`, merge (or rebase onto) `upstream/main`, push to your fork.
Undoing: last commit keeping changes `git reset --soft HEAD~1`; discarding
`git reset --hard HEAD~1` (destructive — check `git status` first); pushed
commit `git revert HEAD` + push (safe on shared branches); one file
`git checkout HEAD -- path` (modern: `git restore path`); fix message or add
a forgotten file with `git commit --amend`. `git reflog` recovers moved
HEADs, deleted branches, and bad resets — check it before declaring loss.

## 10. Hooks

Pre-commit: lint, fast tests, secret scan of the staged diff
(`git diff --cached` grepped for credential patterns — a tripwire, not proof;
use a real scanner). Pre-push: full test suite, stray debug output check
(e.g. `console.log` in the diff vs `origin/main`). Hooks live in
`.git/hooks/` and are not cloned; share them via a committed hooks directory
+ `core.hooksPath`, or a hook manager. Keep pre-commit fast or people bypass
it with `--no-verify`; CI remains the real gate.

## 11. Anti-patterns

Committing straight to protected `main`; committing `.env`/secrets;
1000+-line PRs; `update`/`fix` messages; `git push --force` to shared
branches; week/month-long feature branches; committing `dist/` or
`node_modules/`; giant binary blobs without LFS; merge commits from careless
`git pull` on feature branches (set `pull.rebase`); resolving conflicts by
blindly taking one side.

## 12. Quick reference

| Task | Command |
|---|---|
| Create + switch branch | `git checkout -b feature/name` |
| Switch | `git checkout branch-name` (or `git switch`) |
| Delete branch | `git branch -d branch-name` |
| Merge / rebase | `git merge branch-name` / `git rebase main` |
| History | `git log --oneline --graph --all` |
| Diff / staged diff | `git diff` / `git diff --cached` |
| Stage selectively | `git add -p` |
| Commit / push / pull | `git commit -m "..."` / `git push` / `git pull` |
| Stash | `git stash push -m "message"` |
| Undo last (keep) | `git reset --soft HEAD~1` |
| Undo shared | `git revert HEAD` |
| Recover | `git reflog` |

## 13. Verification gate

Strategy written down and matched to release reality; `main` protected with
CI + review required; commit messages conventional and why-focused; no
rewritten shared history; PRs small, self-reviewed, template-complete;
conflicts resolved by intent with tests run; merged branches deleted;
releases tagged (annotated) with changelog; no secrets or generated files in
history; hooks fast locally, CI authoritative.
