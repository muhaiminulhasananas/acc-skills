---
name: documentation-lookup
description: Answer library/framework questions from current documentation (via Context7 MCP or the official docs) instead of training memory — resolve the exact library and version, fetch the relevant sections, and cite what the docs say. Use for setup, configuration, API reference, or code depending on a named framework.
---

# Documentation Lookup

Library APIs change faster than model memory. When a request depends on how a specific library/framework behaves *now* — setup, config, API signatures, migration paths — fetch the docs first, then answer.

## Workflow

1. **Identify the target precisely.** Library name, version if stated or detectable from the project (lockfile/package manifest beats guessing), and the exact question.
2. **Resolve the library ID** (Context7: `resolve-library-id` with the name and full question). Choose by exact name match, official source over community fork, documentation quality/reputation signals, and version-specific ID when a version is in play. Never invent an ID.
3. **Query the docs** (`query-docs`) with the specific task, not a keyword salad: "configure middleware matcher for API routes" beats "middleware". Two or three focused queries maximum per question; if still unclear, say so and fall back to official docs pages directly.
4. **Answer from what you fetched.** Include the minimal code example adapted to the user's context, name the version the answer applies to, and flag anything the docs mark deprecated/experimental. If docs and the project's installed version disagree, surface that explicitly.
5. **Verify when code is involved.** If you write code from the docs, run/typecheck it where feasible; docs examples occasionally lag the release they describe.

## Choosing sources

Official docs and the project's own repository outrank blog posts and Q&A. For version-sensitive behaviour, versioned docs for the installed version outrank "latest". Release notes/changelogs settle "when did this change" questions better than current docs alone.

## Privacy

Strip secrets, tokens, internal hostnames, and proprietary code from queries sent to external documentation services. The question "how do I configure X" never needs your API key in it.

## When not to fetch

Pure language questions, stable fundamentals, or logic help that doesn't depend on a library's current surface — answer directly. Fetching docs for everything is slow and can inject irrelevant version noise.

## Pitfalls

Answering from memory with confident, outdated signatures · querying without resolving the right library/version · pasting doc examples that don't match the user's version · exceeding query budget instead of stating uncertainty · leaking secrets into search queries.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
