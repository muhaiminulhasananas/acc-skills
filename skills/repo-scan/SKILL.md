---
name: repo-scan
description: Audit a source repository's assets across stacks — inventory code, dependencies, configuration, and risk signals — by installing the external repo-scan skill from a pinned, reviewed commit, or by performing an equivalent read-only audit directly. Use when asked to scan, inventory, or assess a codebase's assets and exposure.
---

# Repo Scan

## What this is
A cross-stack audit of what a repository contains and exposes: languages and frameworks, dependency surface, entry points, configuration and secrets hygiene, build/deploy wiring, and dead or duplicated assets. It is read-only: scanning never modifies, executes, or installs the target repo's code.

## Safety before any external tool
Installing a third-party skill or scanner means running someone else's instructions/code. Therefore:
1. Pin an exact commit (not a moving branch) and record it.
2. Clone into a scratch directory and read what will be installed — scripts, hooks, network calls — before approving installation.
3. If anything reaches for credentials, uploads code, or runs opaque binaries, stop and report instead of installing.
4. Prefer performing the audit directly with read-only commands when the external tool adds no clear value.

## Audit workflow (direct or via the tool)
1. **Inventory.** File counts and sizes by language/type; top-level structure; generated/vendored directories identified and excluded from judgment (but noted).
2. **Stack detection.** Manifests and lockfiles (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, Dockerfiles, CI configs) — record versions actually pinned, not ranges wished for.
3. **Dependency surface.** Direct vs transitive counts, unpinned or git/URL dependencies, dependencies with no lockfile entry, obviously abandoned or duplicated libraries.
4. **Entry points and exposure.** Servers, CLIs, workers, cron/CI jobs, public routes, and anything that listens on a network or runs on a schedule.
5. **Configuration and secrets hygiene.** `.env` files committed, credential-shaped strings (report location and type only — never reproduce secret values), overly broad CI permissions, `curl | sh` in build steps.
6. **Health signals.** Test presence and how to run them, lint/typecheck wiring, TODO/FIXME density in critical paths, large binaries in history, license file presence.

## Depth levels
- **Quick:** inventory + stack + exposure summary (minutes).
- **Standard:** plus dependency and config review with file-level evidence.
- **Deep:** plus history-aware checks (secrets in past commits, churn hotspots) and per-module asset tables.
State which depth was run; do not imply deep coverage from a quick pass.

## Report shape
Summary verdict first; then tables for stack, dependencies, entry points; findings ranked by risk with `path:line` evidence; explicit "not checked" list. Counts must come from commands actually run — show the command or method for headline numbers so they can be reproduced.

## Pitfalls
- Executing repo code (install scripts, tests, Makefiles) as part of a "scan" without explicit approval.
- Quoting a discovered secret into the report; redact and recommend rotation.
- Counting vendored/generated code as the project's own assets.
- Treating absence of findings in scanned areas as proof about unscanned ones.

## Verification gate
- Every finding cites a real path (and line where applicable) verified by opening it.
- The target repo is byte-identical after the scan (`git status` clean, if it was clean before).
- Depth, exclusions, and any external tool + pinned commit are stated in the report.

## Deep-dive references

- `references/install-and-audit-detail.md`
