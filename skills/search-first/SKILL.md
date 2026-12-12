---
name: search-first
description: Research before coding — search package registries, MCP servers, existing skills, and GitHub for tools that already solve the need, then adopt, extend, or build with eyes open. Use when starting a feature, adding a dependency or integration, or about to write a utility that may already exist.
---

# Search First, Then Build

## The habit
Custom code is a liability you maintain forever. Before writing a utility, integration, or feature, spend a bounded search (minutes, scaled to the stakes) checking whether a maintained solution exists — then choose adopt / extend / build deliberately, with reasons recorded.

## Workflow
1. **State the need precisely.** Inputs, outputs, constraints (license, runtime, offline, size, security), and what "done" means. Vague needs produce vague search results.
2. **Check what you already have.** Existing dependencies, internal utilities, installed skills/MCP servers — the best library is often already in the tree.
3. **Search the registries and ecosystem.** npm/PyPI/crates.io/etc. for packages; MCP server catalogs for integrations; skill libraries for agent workflows; GitHub for reference implementations. Use several query phrasings (the problem, the domain term, the file format).
4. **Evaluate candidates** on: maintenance (recent releases, issue responsiveness), adoption (downloads, dependents), license compatibility, API fit vs adapter cost, size/performance, security posture (install scripts, dependency tree depth, known CVEs), and exit cost if abandoned.
5. **Decide and record.** Adopt (pin version, note why), extend (fork/wrap with the gap stated), or build (state why candidates fail — this note prevents re-searching next quarter).
6. **Prototype the riskiest integration point first** before committing the design around a candidate.

## Decision matrix
| Situation | Lean |
|---|---|
| Mature library, exact fit, permissive license | Adopt |
| Good core, missing edge features | Adopt + thin wrapper; contribute upstream if sensible |
| Candidates unmaintained, wrong license, or huge for a tiny need | Build small, well-tested |
| Need is the product's core differentiator | Build — own the advantage |
| Security-critical (auth, crypto, parsing untrusted input) | Adopt audited library; never hand-roll |

## Examples
- "Add dead-link checking": search finds maintained checkers with CI reporters → adopt, configure, done in an hour vs a weekend of edge cases.
- "Add an HTTP client wrapper": platform fetch/httpx likely suffices → build a 30-line wrapper, no dependency.
- "Add a config linter": candidates exist but target another format → extend via plugin API rather than forking.

## Pitfalls
- Adopting on download count alone without checking maintenance and license.
- Dependency bloat: a package for a five-line function, with 40 transitive deps.
- Building first and searching to justify it afterward.
- Skipping the search for "small" utilities that turn out to have deep edge cases (dates, CSV, Unicode, retries).
- Installing from an unverified source or unpinned version; pin and lock.

## Verification gate
- Search recorded: queries, candidates considered, decision and reason.
- Adopted dependency pinned, license checked, and its riskiest integration point prototyped.
- If building: the note explains why existing options fail, and the build is scoped to the gap.

## Reference

See [references/evaluation-rubric.md](references/evaluation-rubric.md) — channel preflight, quick/full mode, scoring rubric, decision matrix, category shortcuts, worked examples. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
