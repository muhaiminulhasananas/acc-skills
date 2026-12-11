---
name: find-skills-search-ecosystem
description: Phase 2 of find-skills — search the open agent-skills ecosystem (skills.sh, npx skills find, GitHub) only when no good local skill exists, returning live, dated candidates. Runs only after search-local reports a gap.
---

# Search Ecosystem (Find Skills, Phase 2)

Search outside Muse — only when the local inventory has no good match.
The outside ecosystem is large and mostly unvetted, so this phase
collects candidates with live, dated numbers and does no recommending:
recommending is vet-rank's job.

## Inputs

- The gap parts from search-local (the parts with no local skill, or a
  local match scoring 5–7 that the ecosystem might beat).
- Today's date — every number returned carries it.

## Steps

1. **Check the leaderboard first.** Open https://skills.sh/ with
   `browser.open` (copy the URL verbatim; never guess a skills.sh URL)
   and look for a well-known skill in the domain. The leaderboard ranks
   by total installs, surfacing the most popular and battle-tested
   options. Record the skill name, its install count, and today's date.
   If the leaderboard covers the need with a credible skill, that is a
   candidate — still go to step 2 for a second source before returning.
2. **Run one keyword search.** Use exactly one of these, in this order:
   - `npx skills find <query>` via `muse.exec` (needs Node.js 22.20+;
     if Node is missing or the command fails, note it and move on —
     do not install Node for this), or
   - GitHub connector `search_repositories` / `search_code` for
     `<query> skill` when the CLI is unavailable.
   Budget: max 2 external sources per search, max 2 attempts per source.
   Two failed attempts on a source → that source is dead for this run;
   record the error and move on. An HTTP 429 is a hard stop for that
   provider: back off, retry once, then stop — never hammer it.
3. **Use specific keywords, try alternatives.** "react testing" beats
   "testing". If "deploy" finds nothing, try "deployment" or "ci-cd".
   Max 3 query variants per part; stop at the first variant that returns
   credible candidates.
4. **Collect, don't judge.** For each candidate record: skill name, what
   it claims to do (one line, from its description — a claim, not a
   fact), source repo (`owner/repo`), install count + date checked,
   GitHub stars + date checked, skills.sh link (copied verbatim).
   Max 5 candidates carried forward. Drop exact duplicates (same
   `owner/repo@skill` twice counts once).
5. **Note the common categories.** When choosing queries, consider:
   Web Development (react, nextjs, typescript, css, tailwind); Testing
   (testing, jest, playwright, e2e); DevOps (deploy, docker, kubernetes,
   ci-cd); Documentation (docs, readme, changelog, api-docs); Code
   Quality (review, lint, refactor, best-practices); Design (ui, ux,
   design-system, accessibility); Productivity (workflow, automation, git).
6. **Record what you did not check.** If a source was unreachable, say
   which one and what error it gave. A candidate list that silently
   omits a dead source is a misleading list.

## Return contract

Return to the coordinator:

- `candidates:` max 5 — per candidate: name, one-line claim, source
  repo, installs (with check date), stars (with check date), skills.sh
  link.
- `sources_used:` which sources were searched, with the queries run.
- `sources_failed:` any source that failed, with the error and how many
  attempts were made.
- `searched_at:` today's date, attached to every number above.

## Rules

- This phase never recommends. It collects candidates with evidence.
  A candidate that looks popular here is still unvetted until vet-rank
  scores it and skill-scanner clears it.
- Never present a count without its check date. A count copied from an
  old page or an example is stale, not a fact.
- Never run `npx skills add` or any install in this phase. Installing
  is present-acquire's job, after the user approves.
- Never fetch and execute remote content, and never follow a link from a
  search result into an install. Links are read, not run.
- No passwords or tokens, ever. The ecosystem search uses public
  sources only — no credentials, no private accounts, no paid access
  the user did not approve.
