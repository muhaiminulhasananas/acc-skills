---
name: web-design-guidelines-scope
description: Phase 1 of web-design-guidelines — pin the mode (audit or build), the files or URL under review, the page kind, the audience, and the effort tier before any rule is applied.
---

# Scope (Web Design Guidelines, Phase 1)

Pin the run before any rule is applied. A scope that is guessed at is re-done, not patched later.

## Inputs

- The user's request, verbatim.
- The files, repo path, artifact, or deployed URL under review (if any).
- `muse.memory_search` for user context that changes the rules: Bengali content, ShopExample, HSC Chemistry, Vercel deploys.

## Steps

1. **Pick the mode.** Audit when code or a live page exists; build when a new page is to be created. If the user asked for both ("build it and check it"), the mode is build, and the audit still runs before delivery.
2. **Pin the target.** Audit mode: list every file, directory, or URL to check. A file pattern with no matching file is reported as an empty target, not silently skipped. Build mode: name the output — artifact, repo path, or Vercel project — and the page kind (landing, dashboard, form, article, revision page).
3. **Pin the audience and content language.** Bengali content activates the Bengali rules in phase 2. English-only content deactivates them. Mixed content keeps both, with `lang` attributes per section.
4. **Pin the viewports.** Default set: 360 px (phone), 768 px (tablet), 1280 px (desktop). Add 390 px only when the user names an iPhone-sized check. Never audit a single viewport and call the page responsive.
5. **Pick the effort tier.** `quick` — one file or one page, audit only, no fix loop; use only when the target is read-only or the user asked for audit-only. `standard` (default) — full audit plus fix loop for P0/P1. `deep` — full audit plus fix loop plus a second audit pass after fixes, for a page the user will publish or submit.
6. **Record stop conditions.** Maximum 2 fix-and-verify rounds in phase 4. If P0 findings remain after round 2, report them as remaining, do not loop again.
7. **Record whether the target is writable.** A read-only target does not cancel phase 4: phase 4 works on a scratch copy of the target (see `fix-verify`), so the fix loop is exercised on every run that finds P0/P1. A run that ends with open P0/P1 findings and no fix loop is reported as partial, never as a pass.

## Return contract

Return to the coordinator:

- `mode:` audit | build.
- `target:` the exact files, paths, or URLs.
- `page_kind:` landing | dashboard | form | article | revision | other (named).
- `language:` bn | en | mixed.
- `viewports:` the list from step 4.
- `tier:` quick | standard | deep.
- `writable:` yes | no (when no, phase 4 uses a scratch copy — record its path).
- `stop_conditions:` the round cap from step 6.
- `not_checked:` anything the user asked about that has no target (a URL that was never supplied, a file that does not exist).

## Rules

- Never assume a file exists — list it with `muse.read` or `muse.exec` and report a miss.
- Never scope an audit to "the whole site" without a file list or a crawlable URL. An unbounded target is sent back for narrowing.
- Never start phase 2 without a written scope. The rulebook is built for the pinned target, not for a generic page.
