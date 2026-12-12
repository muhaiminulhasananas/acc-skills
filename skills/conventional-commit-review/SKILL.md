---
name: conventional-commit-review
description: Review staged changes and draft or fix a Conventional Commits message (type, scope, subject, body, footers) that matches the repository's own history norms. Use before committing or when asked to write, check, or repair a commit message.
---

# Conventional Commit Review

Turn a diff into a commit message that follows Conventional Commits — and, just as importantly, matches how *this* repository actually writes them. A spec-perfect message in a repo with different norms is still the wrong message.

## Format refresher

```
type(scope): subject

body — what changed and why, wrapped ~72 cols

footer: value
BREAKING CHANGE: description
```

- **type**: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- **scope**: the area touched, in the repo's vocabulary (`auth`, `parser`, `api`) — optional, but consistent.
- **subject**: imperative mood ("add", not "added"/"adds"), no trailing period, ideally ≤ 50 chars, hard cap ~72.
- **body**: why, not a restatement of the diff. Note trade-offs, migrations, and anything a reviewer would ask about.
- **footers**: `BREAKING CHANGE:`, issue refs (`Refs: #123`, `Closes: #123`), co-authors.
- A `!` after type/scope (`feat(api)!: ...`) also marks breaking changes.

## Workflow

1. **Read the staged diff** (`git diff --cached`), not just filenames. If nothing is staged, say so and ask what to include — don't silently commit the whole working tree.
2. **Check the repo's norms**: last ~20 commit subjects. Note scope vocabulary, capitalization, subject length, whether bodies are customary, how breaking changes are marked. Match the house style where it deviates from spec defaults.
3. **Classify honestly.** New user-visible capability = `feat`; bug fix = `fix`; behavior-preserving restructure = `refactor`; tests only = `test`. If the diff mixes unrelated changes, say so and propose splitting into multiple commits with a message each — one commit, one logical change.
4. **Draft**: subject first, body only if the why isn't obvious from the subject. Every claim in the message must be true of the diff.
5. **Present for approval** before committing, unless the user already authorized committing. Show the exact message.

## Reviewing an existing message

Check, in order: correct type for the actual change; scope matches repo vocabulary; imperative subject; length; breaking changes declared; body explains why rather than narrating the diff; no leftover template text. Return the corrected message plus a one-line note per change made — not a lecture.

## Examples

Good:

```
fix(auth): reject expired refresh tokens

The expiry check compared against issue time instead of the
token's exp claim, so rotated tokens stayed valid indefinitely.

Closes: #482
```

Weak → fixed: `updated stuff` → `refactor(parser): extract token stream into its own module`. `feat: fix bug` → type must match the change: `fix(cart): prevent duplicate line items on retry`.

Breaking:

```
feat(api)!: rename /users/me to /account

BREAKING CHANGE: clients must call /account; /users/me returns 410.
```

## Pitfalls

- **Type inflation**: labeling fixes as `feat` to look productive corrupts changelogs and semver automation that reads these messages.
- **Scope invention**: a scope used once ever is noise; reuse the repo's set or omit.
- **Subject as file list**: "update auth.ts, login.tsx" describes files, not intent.
- **Body repeating the diff**: reviewers can read the diff; they can't read your mind. Write the why.
- **Committing unstaged surprises**: always confirm what's staged matches what the message describes.
- **Forgetting the breaking marker**: if consumers must change anything, it is breaking, however small.

## Reference files

- `references/decision-tables-and-verification.md` — measuring repo norms, type table, worked splits, verification.
