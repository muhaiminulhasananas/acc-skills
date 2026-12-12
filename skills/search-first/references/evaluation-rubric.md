# Search First — Evaluation Rubric and Channel Playbook

Depth reference: how to search each channel well, how to score what you find,
and how to decide adopt / extend / compose / build without either reinventing
the wheel or importing a liability.

## 1. The pipeline, end to end

0. **Preflight** — confirm which search channels actually work in this
   environment; report skipped channels honestly instead of implying coverage.
1. **Need analysis** — functionality, language/framework constraints, license,
   runtime, size, offline/security requirements, definition of done.
2. **Parallel search** — registries, MCP servers, skills, GitHub/web, and the
   repo itself, concurrently where possible.
3. **Evaluate** — score candidates on the rubric in §4.
4. **Decide** — adopt, extend/wrap, compose, or build (§5).
5. **Implement** — install/configure, or write the minimal custom code the
   research justified.

## 2. Preflight: channel availability

Check only channels relevant to the task. A channel you could not check is a
gap to declare, never silently a "nothing found".

| Channel | Quick check | If unavailable |
|---|---|---|
| Repo search | `rg --files`, targeted `rg <term>` | Say only visible files were inspected |
| Package registry | `npm --version`, `python -m pip --version`, or the project's manager | Use web/docs search; don't claim registry coverage |
| GitHub CLI | `gh auth status` | Public web + local git history only |
| MCP / docs tools | Tool list, local MCP config (e.g. `~/.claude/settings.json`) | Fall back to official docs / web |
| Skills catalog | `ls ~/.claude/skills ~/.codex/skills` where applicable | State no local catalog was available |

## 3. Quick mode vs full mode

**Quick mode (inline, minutes)** — before writing any utility, walk the list:
(0) does it already exist in this repo? `rg` the relevant modules and tests
first — internal reuse beats external adoption; (1) is it a common problem?
search npm/PyPI; (2) is there an MCP server for it? check settings + search;
(3) is there an existing skill? check the skills directory; (4) is there a
maintained GitHub implementation or template? code-search before writing
net-new code.

**Full mode (researcher subagent)** — for non-trivial functionality, delegate
with a structured brief: description of the need, language/framework,
constraints, channels to search (npm/PyPI, MCP servers, skills, GitHub), and
the required return shape: structured comparison plus a recommendation. Use
whatever the harness calls its subagent tool today (older docs may say
`Task(...)`); the brief matters, not the name.

Scale effort to stakes: a 20-line string helper gets quick mode; an auth
integration gets full mode plus a security read of the top candidate.

## 4. Scoring rubric (score each 0–2, note evidence)

| Dimension | 2 (strong) | 0 (weak) |
|---|---|---|
| Functionality fit | Covers need + edge cases as-is | Core case needs forking |
| Maintenance | Release/commit within ~6 months, issues answered | Dormant >1 year, unanswered criticals |
| Community | Widely depended-on, multiple maintainers | Single author, no dependents |
| Docs | Examples for your exact use, typed API | README-only, stale examples |
| License | MIT/Apache/BSD, compatible with project | Copyleft conflict, unclear, none |
| Dependency weight | Zero/few deps, tree-shakeable | Pulls a framework for one function |
| Security posture | Advisories handled, no known unpatched CVEs | Known vulns, install scripts, typosquat-adjacent name |
| Exit cost | Thin surface; swapping is an afternoon | Deep coupling into your architecture |

Record the evidence behind each score (dates, versions, counts) — a bare
number cannot be re-checked later. A candidate scoring 0 on license or
security is disqualified regardless of total.

## 5. Decision matrix

| Signal | Decision |
|---|---|
| Exact match, well maintained, permissive license | **Adopt** — install and use directly |
| Partial match, good foundation | **Extend** — install + thin wrapper for the gap |
| Several weak/partial matches | **Compose** — combine 2–3 small packages behind your own interface |
| Nothing suitable | **Build** — custom, but informed by what the research showed (APIs, pitfalls, test cases to steal conceptually) |

Wrapper discipline: wrap at your boundary with your own types so the library
can be swapped; a wrapper that merely renames every library call adds cost
without insulation, and over-customising until the library's benefits vanish
means you should have built.

## 6. Category shortcuts (starting points, verify currency)

- **Dev tooling**: linting `eslint` / `ruff` / `textlint` / `markdownlint`;
  formatting `prettier` / `black` / `gofmt`; testing `jest` / `pytest` /
  `go test`; pre-commit `husky` + `lint-staged` / `pre-commit`.
- **AI/LLM**: vendor SDK docs via a docs MCP (e.g. Context7) rather than
  memory; prompt management — check MCP servers; document processing
  `unstructured` / `pdfplumber` / `mammoth`.
- **Data & APIs**: HTTP `httpx` (Python), `ky`/`undici`/`got` (Node);
  validation `zod` (TS), `pydantic` (Python); databases — check for an MCP
  server before hand-rolling access code.
- **Content**: markdown `remark`/`unified`/`markdown-it`; images `sharp` /
  `imagemin`.

Treat these as search seeds, not endorsements: re-verify maintenance and
license at decision time, because ecosystems move.

## 7. Integration points

- **Planner**: run research before the architecture phase so the plan builds
  on existing tools instead of reinventing them inside the plan.
- **Architect**: consult research for stack decisions, integration patterns,
  and reference architectures before committing.
- **Iterative retrieval**: cycle 1 broad search across channels, cycle 2
  evaluate top candidates in depth, cycle 3 test compatibility against
  project constraints (versions, runtime, license).

## 8. Worked examples

**Dead-link checking for markdown.** Need stated precisely (CI, offline cache
acceptable, fail on 404). Registry search finds a textlint dead-link rule
scoring ~9/10 on fit/maintenance. Decision: adopt, zero custom code,
battle-tested. Verification: run against a fixture with one known-broken and
one known-good link before wiring into CI.

**Resilient HTTP client.** Need: retries + timeouts. Search finds `got`
(Node, retry built in) and `httpx` (Python, transport retries). Decision:
adopt with configuration, not a hand-rolled wrapper. Edge case the research
surfaces: retry only idempotent methods by default; non-idempotent POSTs need
idempotency keys — a pitfall a custom implementation often misses.

**Config-file linting.** Need: schema validation in CI. `ajv-cli` scores ~8/10;
gap is project-specific rules. Decision: adopt + extend — one package plus a
schema file, no custom validation logic. Exit cost stays low because the
schema is standard JSON Schema.

**Build decision (counter-example).** Need: pricing rules encoding the
company's private discount logic. Search finds generic rules engines, all
heavier than the problem and none encoding the domain. Decision: build small,
but borrow the engines' test-shape (table-driven cases) — research still paid
for itself.

## 9. Anti-patterns

Jumping to code without checking; ignoring MCP servers that already expose
the capability; silent skipping (claiming "nothing exists" when a channel was
down); over-customising a library into pointlessness; dependency bloat —
installing a massive package for one small feature; adopting on download
counts alone without reading maintenance/license; searching only in English
product terms when the ecosystem uses different vocabulary (retry with
synonyms before concluding "build").

## 10. Verification gate

Need stated with constraints · every relevant channel checked or its absence
declared · top candidates scored with evidence, license/security disqualifiers
applied · decision (adopt/extend/compose/build) recorded with reasons ·
adopted package smoke-tested on the real use case (including one failure
case) before integration · wrapper, if any, sits at your boundary with your
types.
