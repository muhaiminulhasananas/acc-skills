---
name: team-builder
description: "Discover the agent personas available in this environment, group them by domain, let the user pick a small team (up to five), run them in parallel on one task, and synthesize where they agree and disagree. Use when composing a team of specialist agents or browsing what personas exist."
---

# Team Builder

Sometimes one perspective isn't enough: a launch review wants a security eye, a marketing eye, and an engineering eye on the same artifact. This skill assembles that panel from the personas actually installed, rather than inventing roles on the spot.

## Discover, don't assume

Find the real roster first:

- If the harness exposes an agents command (e.g. `claude agents`), run it and parse the names/descriptions.
- Also glob the conventional locations for persona files: `agents/*.md`, `.claude/agents/*.md`, and domain subdirectories (`agents/security/*.md` etc.). Read each file's frontmatter (`name`, `description`) — not the whole body — to build the catalog.
- Deduplicate by name; if the same persona exists in two places, prefer the project-local one and note the shadow.

If discovery finds nothing, say so and offer to proceed with generic roles the user names. Never present a fabricated roster as if it were installed.

## Present by domain

Group personas into domains inferred from their descriptions (engineering, security, design, marketing, data, writing, operations…). Show a compact menu: domain, persona name, one-line specialty. Keep it scannable — the user is choosing, not reading documentation.

Ask the user to pick up to five. Five is a ceiling, not a target: three well-chosen specialists beat five overlapping ones. If the user describes the task instead of picking, propose a team with a one-line rationale per member and let them adjust before dispatching.

## Dispatch in parallel, same brief

Give every selected agent the *same* core brief — the task, the artifact or paths to examine, constraints, and the output shape you want back (findings, severity, recommendations). Add one persona-specific line: the lens to apply. Identical briefs make the outputs comparable; divergent briefs make synthesis guesswork.

Run them concurrently where the harness allows. Each agent works read-only unless the user explicitly asked for edits — a review panel that silently modifies the thing under review destroys trust in the exercise.

## Synthesize, don't concatenate

The deliverable is one report, structured as:

1. **Consensus** — points multiple personas raised independently. These carry the most weight; say how many raised each.
2. **Conflicts** — where personas disagree, stated fairly with each side's reasoning, plus your assessment of which argument is stronger and why. Never average a disagreement into mush.
3. **Unique findings** — important points only one persona caught, attributed by name.
4. **Recommended actions** — ordered by impact, each traceable to the findings above.

Attribute claims to personas throughout so the user can drill into the one they trust most. If an agent failed or returned nothing useful, say so in the report rather than padding its section.

## Example

User: "Review this landing page before launch." Roster includes a security engineer, an SEO specialist, and a conversion copywriter. Brief each with the page URL/files and ask for findings with severity. Synthesis might surface consensus ("no social proof above the fold" from copy + SEO), a conflict (security wants the signup form behind a CAPTCHA; copy warns it will cut conversions — recommend a passive challenge as the compromise), and a unique catch (SEO: missing canonical tag).

## Verification gate

- Every persona named in the report was actually discovered and actually ran.
- The synthesis distinguishes consensus, conflict, and single-source findings.
- No files were modified unless the user asked for edits.
- Team size ≤ 5, or the user explicitly overrode the cap.

## Pitfalls

- Picking five near-identical personas; diversity of lens is the whole value.
- Letting one agent see another's output before writing its own — independence is what makes consensus meaningful. Share only at synthesis.
- Reporting raw agent transcripts instead of a synthesis; the user asked for a team, not five essays.
- Treating persona descriptions as capabilities they don't have (e.g. a "researcher" persona with no browsing tools). Check tool access before promising evidence.

## Deep reference

### Discovery in detail

Sources, in precedence order: (1) harness agents command output (`claude agents` or equivalent) — authoritative for what's spawnable; (2) project persona dirs: `.claude/agents/*.md`, `agents/*.md`, domain subdirs `agents/<domain>/*.md`; (3) user-level dirs: `~/.claude/agents/*.md` and equivalents. Parse frontmatter only for the catalog (`name`, `description`, optionally `tools`/`model`); bodies are read by the spawned agent itself. Handle malformed frontmatter gracefully: list the file as "unparseable, skipped" rather than crashing discovery or inventing a description. Shadowed names (project vs user): project wins, note the shadow. Cache the catalog for the session; rediscover if the user says they added personas.

Catalog entry: name, domain, one-line specialty (from description, trimmed), source path, tool restrictions if declared. A persona whose description promises capabilities its tool list lacks (researcher without browsing) gets flagged in the menu — choosing it for evidence-gathering would disappoint.

### Domain grouping heuristics

Infer domain from description keywords + directory name: security (audit, threat, vuln), engineering (code, architecture, refactor), design/UX, marketing/growth/SEO, data/analytics, writing/content, operations/devops, product/strategy, QA/testing. Personas spanning domains go in their primary; don't duplicate entries across groups (selection ambiguity). "General" group for true generalists. Menu format: grouped, numbered continuously so the user can reply "2, 5, 9" — numbers beat retyping names.

### Selection guidance

Team composition patterns by task:

| Task | Suggested lenses |
|---|---|
| Pre-launch review | security, SEO/growth, UX/copy, performance/engineering |
| Architecture decision | systems engineering, security, data, cost/operations |
| Content strategy | SEO, copywriting, brand, analytics |
| Incident postmortem | SRE/operations, security, engineering, support/comms |
| Pricing change | product, marketing, data, finance-minded analyst |

Diversity check before dispatch: if two selected personas would produce near-identical reports, suggest swapping one. Cap five; if user insists on more, warn about synthesis dilution and proceed on their instruction. If user picks one, that's not a team — just run that persona directly and say so.

### Brief construction

Shared core: task statement, artifact/paths/URLs, constraints (read-only unless edits requested, time/scope limits), output format (findings with severity + evidence + recommendation), and "work independently; do not assume other reviewers' conclusions." Persona line: the lens and what to prioritize/ignore. Context budget: give each agent the artifact itself, not your summary of it — summaries smuggle in your framing and destroy independence. Sensitive material: only share what the task needs; personas may run on different models/providers — flag if the artifact is confidential.

### Synthesis method in detail

1. Normalize findings: extract each agent's claims into a list with attribution, severity, evidence.
2. Cluster duplicates: same underlying issue from multiple agents = consensus (count it).
3. Identify conflicts: directly opposing recommendations, or severity disagreements of 2+ levels. Present both reasonings; adjudicate with evidence from the artifact where possible; where judgment calls remain, say what additional info would decide.
4. Unique findings: single-source, kept if evidence-backed; flag unverified single-source claims as such.
5. Actions: ordered, owner-suggested, each traceable to finding IDs.
6. Gaps: what no persona covered (e.g. nobody checked accessibility) — recommend follow-up rather than implying completeness.

Report length scales with task; the structure (consensus/conflicts/unique/actions/gaps) doesn't change.

### Worked example (security + SEO on a landing page)

Consensus: missing security headers also hurt trust signals (both flag). Conflict: security wants form CAPTCHA + rate limiting; SEO/growth warns friction kills conversion — synthesis recommends invisible/passive challenge + server-side rate limit as compromise, with conversion monitoring. Unique: SEO finds duplicate H1 and missing canonical; security finds mixed-content script. Actions ordered: fix mixed content (critical, trivial), canonical/H1, headers, passive challenge. Gap: no accessibility review — offer to add that persona next round.

### Failure handling

Agent errors/timeouts: report which persona failed and proceed with the rest; offer re-run. Agent returns generic filler: mark its section as low-evidence rather than laundering it into consensus. Agent edits files despite read-only brief: revert/flag immediately, note in report. All agents agree suspiciously: check they actually got the artifact (shared misreading of a summary produces fake consensus).
