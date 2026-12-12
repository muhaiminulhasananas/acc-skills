# Documentation Lookup — Deep Reference

Context7 tool mechanics, selection criteria, worked examples, and
failure handling behind the main skill.

## 1. Why fetch instead of remembering

Library and framework APIs change faster than model training data.
Setup steps, configuration keys, method signatures, and migration
paths are exactly the details that drift — and exactly the details a
confident wrong answer damages most, because the user pastes it into a
project. The Context7 MCP server exposes live documentation through
two tools; use it instead of training data whenever a request depends
on current library behaviour. The same discipline applies with any
docs-fetching tooling, and across harnesses that have Context7
configured (Claude Code, Cursor, Codex, etc.).

## 2. The two tools

- **`resolve-library-id`** — takes a library name plus the user's
  question, returns Context7-compatible library IDs (format
  `/org/project`, or `/org/project/version` for version-specific docs,
  e.g. `/vercel/next.js`) ranked by relevance.
- **`query-docs`** — takes a resolved library ID plus a specific
  question, returns documentation text and code snippets.

Ordering is mandatory: always resolve first, never call `query-docs`
without a valid ID from the resolve step, and never invent an ID from
memory — an ID that looks plausible but was not returned will either
fail or, worse, fetch a different project's docs.

## 3. Activation triggers

Activate when the user: asks setup/configuration questions ("How do I
configure Next.js middleware?"); requests code depending on a library
("Write a Prisma query for…"); needs API/reference information ("What
are the Supabase auth methods?"); or names specific frameworks or
libraries (React, Vue, Svelte, Express, Tailwind, Prisma, Supabase…).
Generalize: whenever correctness depends on a library's current
surface. Do not activate for pure language questions, stable
fundamentals, or logic help independent of any library — fetching
there is slow and injects irrelevant version noise.

## 4. Procedure in detail

**Step 1 — resolve.** Call `resolve-library-id` with `libraryName`
taken from the user's question (e.g. `Next.js`, `Prisma`, `Supabase`)
and `query` set to the user's full question — the full question
improves relevance ranking versus a bare name. Before this, pin the
version context: stated by the user, or detectable from the project
(lockfile/package manifest beats guessing). "Latest" is a version
choice too; make it consciously.

**Step 2 — select the best match.** Criteria, in rough priority:
exact/closest name match to what was asked; benchmark score (higher =
better documentation quality, 100 highest); source reputation (prefer
High, then Medium); version — if the user specified one ("React 19",
"Next.js 15"), prefer the version-specific ID (`/org/project/v1.2.0`
shape) when listed. Prefer official/primary packages over community
forks when multiple matches exist. If two candidates are genuinely
ambiguous (same name, different ecosystems), ask or state the choice
and why — silently picking the wrong library poisons everything after.

**Step 3 — query.** Call `query-docs` with the selected `libraryId`
and the user's specific question or task. Specificity drives snippet
relevance: "configure middleware matcher for API routes" beats
"middleware". Budget: no more than 3 calls per question across both
tools. If the answer is still unclear after that, state the
uncertainty and use the best information available rather than
guessing or looping — then fall back to official docs pages directly
if needed.

**Step 4 — use.** Answer from the fetched, current information;
include relevant code examples adapted to the user's context; cite the
library/version when it matters ("In Next.js 15…"). Flag anything the
docs mark deprecated or experimental. If docs and the project's
installed version disagree, surface that explicitly instead of
quietly answering for the wrong version. When you write code from the
docs, run or typecheck it where feasible — doc examples occasionally
lag the release they describe.

## 5. Worked examples

**Next.js middleware.** Resolve `libraryName: "Next.js"`, query "How
do I set up Next.js middleware?"; pick the best match (e.g.
`/vercel/next.js`) by name and benchmark score; query docs with that
ID and the same question; answer from returned snippets, including a
minimal `middleware.ts` example if relevant, adapted to the user's
routes.

**Prisma relations.** Resolve `libraryName: "Prisma"`, query "How do I
query with relations?"; select the official ID (e.g. `/prisma/prisma`);
query; return the Prisma Client pattern (`include` vs `select`, and
when each fits) with a short snippet matching the user's schema shape
rather than a generic one.

**Supabase auth.** Resolve `libraryName: "Supabase"`, query "What are
the auth methods?"; pick the Supabase docs ID; query; summarize the
methods with minimal examples from the fetched docs, noting which fit
the user's runtime (browser vs server) if known.

## 6. Best practices and edge cases

- Be specific: the user's full question as query beats keywords.
- Version awareness: version-specific IDs whenever a version is in
  play; versioned docs for the installed version outrank "latest" for
  version-sensitive behaviour. Changelogs/release notes settle "when
  did this change" better than current docs alone.
- Prefer official sources over forks, blogs, and Q&A; project repo
  docs outrank third-party tutorials.
- **No sensitive data**: redact API keys, passwords, tokens, internal
  hostnames, and proprietary code from any query sent to Context7 or
  any external docs service. Treat the user's question as potentially
  containing secrets before passing it to either tool — "how do I
  configure X" never needs the key itself.
- **Conflicting docs**: if fetched snippets contradict each other
  (often a version seam), report the conflict with versions attached
  rather than merging them into a hybrid that exists in neither.
- **Empty/irrelevant results**: re-resolve with a more precise name or
  re-query once with a sharper question, within the 3-call budget;
  then declare uncertainty.
- **Answer shape**: lead with the answer, then the minimal example,
  then version/caveats. Do not dump raw doc text; synthesis is the
  value added.

## 7. Verification gate

- [ ] Library ID came from `resolve-library-id`, not memory.
- [ ] Selected match justified by name/reputation/score/version.
- [ ] Answer traces to fetched snippets; version named.
- [ ] Deprecated/experimental flags carried through.
- [ ] No secret or proprietary detail left in any query.
- [ ] Call budget respected; residual uncertainty stated, not hidden.
