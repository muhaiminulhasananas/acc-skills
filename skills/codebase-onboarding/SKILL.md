---
name: codebase-onboarding
description: Analyse an unfamiliar repository and produce a scannable onboarding guide plus a starter agent-instructions file — architecture map, entry points, request lifecycle, conventions, and verified run/test commands. Use when joining a project, setting up an AI coding tool in a repo, or asked to explain how a codebase is organised.
---

# Codebase Onboarding

Goal: a new engineer (or agent) can find things, run things, and not break conventions — after a two-minute read. That means reconnaissance with evidence, not reading every file and not copying the README.

## Phase 1 — Recon (parallel, shallow)

- **Manifests**: package.json, go.mod, Cargo.toml, pyproject.toml, pom.xml/build.gradle, Gemfile, composer.json, pubspec.yaml — languages, versions, dependencies that shape architecture.
- **Framework fingerprints**: next/nuxt/angular/vite configs, Django settings, Rails config, FastAPI/Flask entry.
- **Entry points**: main/index/app/server, cmd/, src/main/, route registration.
- **Tree snapshot**: top two levels, ignoring vendored/generated dirs (node_modules, dist, .next, __pycache__).
- **Tooling**: lint/format/type configs, Makefile, Docker/compose, CI workflows, .env.example (names only — never read real secrets).
- **Tests**: layout, naming pattern, runner config.

Trust code over config when they disagree, and say so.

## Phase 2 — Architecture map

Identify stack per layer, architecture pattern (monolith/monorepo/services/serverless; API style), and map top-level directories to purpose — only where the name doesn't already say it. Then **trace one real request end to end**: entry → validation → business logic → data access → response. One traced path teaches more than ten directory descriptions.

## Phase 3 — Conventions actually in force

Sample representative files for: naming (files, components/classes, tests), error-handling style, dependency injection vs direct imports, state management, async patterns. Check git history for branch/commit/PR conventions — and if history is shallow or absent, state that instead of inventing a convention. Distinguish "the codebase does X" from "the linter enforces X"; only the second is guaranteed.

## Phase 4 — Deliverables

**Onboarding guide** (chat or file, as requested): overview in 2–3 sentences; stack table with versions; architecture summary; key entry points with paths; directory map; request lifecycle; conventions; common tasks with **verified** commands (run dev, test, lint, migrate, build — taken from manifests/CI, and ideally executed once); a "where do I look to…" table for common changes.

**Starter instructions file** (CLAUDE.md/AGENTS.md style, ≤ ~100 lines): stack summary, code-style rules detected, test/build/lint commands, structure map, git conventions. If one already exists, enhance it — preserve project-specific instructions, clearly mark additions, never silently replace.

Flag unknowns explicitly ("could not determine the test runner") rather than guessing; a wrong command in an onboarding doc costs every future reader.

## Verification gate

- [ ] Every path named in the guide exists
- [ ] Commands come from manifest/CI and, where safe, were run
- [ ] Request lifecycle traced through real files, not inferred from folder names
- [ ] Existing instructions file preserved and diff explained
- [ ] Guide scannable in ~2 minutes; dependency list limited to architecture-shaping ones

## Example

*"Onboard me"* → full recon → guide + starter instructions file. *"Just generate CLAUDE.md"* → phases 1–3, instructions only. *"Update our CLAUDE.md"* → read existing, recon, merge with additions marked.

## Pitfalls

Reading everything (slow, and detail crowds out structure); listing every dependency; explaining `src/`; copying README marketing; presenting detected patterns as enforced rules; onboarding docs longer than the patience of their reader.

## Reference

Detailed patterns, worked examples, and edge cases: [references/recon-and-artifacts.md](references/recon-and-artifacts.md).
