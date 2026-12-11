---
name: slicing-code-context
description: "Slice code context down to exactly what an agent task needs — select the relevant files and symbols, drop the rest. Use when a coding task starts on a codebase too big to paste whole (fix a bug, add a feature, review a change, refactor, explain a flow), when a subagent brief must carry only the code it needs, or when the user says slice, trim, or minimise the context. Do NOT use for compressing finished session text or decisions (use context-compression), for live token-budget engineering such as caching or routing (use context-optimization), or for a one-file task where the whole file already fits."
---

# Slicing Code Context (Muse)

Turn a codebase into a **slice**: the smallest set of files and symbols that lets an agent do one task correctly — nothing more, nothing less. The optimisation target is **tokens per task**, including the cost of re-fetching anything the slice wrongly dropped. A slice that saves tokens but forces the agent to re-read files, re-derive call chains, or ask the user costs more than it saved.

This skill is built from two GitHub originals, read in full 2026-11-16 (see `improvements.md` for the research log):

- **genpark-agent-codebase-ast-dependency-slicer-skill** (Alpha-Park, 0 stars) — the closest job match: an AST import-graph parser and "minimum context slicer". It has no SKILL.md at all, its symbol slicer only matches top-level definitions in a single snippet (no transitive call-tree despite the claim), it is Python-only, and its "benchmark" is a hardcoded toy sample.
- **sliceagent** (TT-Wang, 28 stars) — the best-starred slicing work: a coding agent that reconstructs a history-bounded, task-elastic working context ("the Slice") every turn instead of accumulating a transcript. Its lesson is borrowed here: **carry what stays active; archive the rest** — applied to code, not to chat history.

What this Muse version adds that neither original has: a deterministic four-phase method with fixed budgets, a token budget per tier, language-agnostic mapping (Python AST where available, regex + grep elsewhere), transitive caller/callee expansion with a hard hop cap, explicit drop rules with a dropped-list, a verification gate that re-checks every included symbol against the files on disk, and a slice manifest as the durable, re-readable output.

## When to use

- A coding task starts on a codebase too big to paste whole: fix a bug, add a feature, review a change, refactor a module, explain a flow.
- A subagent brief must carry only the code that agent needs — the slice is the brief's context.
- The user says slice, trim, minimise, or "only what I need" about code context.
- A previous attempt pasted too much code and the agent lost the thread (lost-in-the-middle, attention drift).

## When NOT to use

- The whole relevant file already fits comfortably — slicing a 200-line file costs more than it saves. Rule of thumb: slice only when the candidate context is over ~8,000 estimated tokens (roughly 30 KB of code).
- Compressing finished session text, decisions, or a long job's history — that is context-compression.
- Live token-budget engineering (masking, prefix caching, partitioning, routing, prompt pruning) — that is context-optimization.
- Finding a fact about the user's own data, messages, or calendar — use the app's own search, not code slicing.

## Effort tiers — scale to the task

| Tier | When | Budget (est. tokens) | Hop cap | Phases |
|---|---|---|---|---|
| quick | One narrow task, one or two obvious anchor files (a named function, a single error) | ≤ 4,000 | 1 hop | Scope → Map (anchors only) → Verify-package (light: manifest only) |
| standard | The default: a real bug fix, feature, or review touching several files | ≤ 12,000 | 2 hops | All 4 phases, in order |
| deep | A refactor, an unfamiliar codebase, a cross-cutting change (auth, payments, migrations) | ≤ 25,000 | 3 hops | All 4 phases + a second expand-trim pass if verify fails |

Never run a deep tier on a quick task. Never present a quick-tier slice as a verified slice — the manifest says which tier ran.

Token estimates are estimates: `wc -c / 4` per file, labelled as such. Never claim an exact token count — Muse has no token-counting tool.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the slice manifest and the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Turn the task into anchors (files/symbols/error text), pick the tier and budget, set stop conditions |
| 2. Map | `skills/map/SKILL.md` | Build the repo map: import graph + symbol index for the anchor neighbourhood only |
| 3. Expand–Trim | `skills/expand-trim/SKILL.md` | Expand transitively (callers + callees, hop cap), then trim to budget with the drop rules |
| 4. Verify–Package | `skills/verify-package/SKILL.md` | Verification gate (every symbol re-checked on disk, `scripts/slice_check.py`), then the slice manifest |

## The slice manifest — the durable output

Every run writes `~/workspace/slices/<task-slug>/SLICE.md` (template: `references/slice-manifest-template.md`). It carries: the task in one line, tier + budget + estimated tokens, the included files with exact symbol ranges (`file:line-line`), the reason each file is included, the dropped list (files considered and cut, with one-line reasons), what was not checked, and the verification result. The manifest is the durable copy — the coding agent reads the manifest and the listed ranges, never a re-pasted dump of the whole repo. If the task is a one-off in chat, the manifest still goes to disk and chat gets the summary (files included, estimated tokens, what was dropped).

## Keep / drop rules — the core of the skill

### KEEP (in the slice)

- The anchor symbols themselves: the function, class, or route the task names, with full bodies.
- Direct callers and callees within the hop cap — the one-hop neighbourhood is where most bugs live (the Outside-Diff Impact Slicing lesson: a diff hides the contracts at caller/callee boundaries).
- Type, schema, and config definitions the kept code references (models, DTOs, env keys, migration files for the touched tables).
- Tests for the kept symbols — the test file's relevant cases only, not the whole suite.
- The exact error text, stack trace lines, and the lines they point to.

### DROP

- Files that only share a name or keyword with the task but no call or import edge to an anchor.
- Unrelated modules in the same directory (a neighbour file is not a dependency).
- Vendored code, generated files, `node_modules/`, `.venv/`, build output, lockfiles.
- Whole-file dumps when only one symbol is needed — include the symbol range, not the file.
- History: git log, old comments, superseded implementations — unless the task is explicitly about history.

### CONDENSE (one line + pointer)

- Large kept files: include the needed symbol ranges verbatim; list the rest of the file as "not included — see `file` lines X–Y" instead of pasting it.
- Config: include only the keys the kept code reads; list the file path for the rest.

## Rules that never bend

- **Never claim what wasn't run or seen.** Every included symbol must be verified against the file on disk (phase 4). An entry with no verified `file:line` is marked UNVERIFIED and does not go in the slice.
- **Code is kept verbatim, never paraphrased.** A summarised function signature is a fabrication risk — include the real lines or exclude the symbol and say so.
- **Identifiers are exact.** File paths, symbol names, line numbers are copied from tool output, never typed from memory. A wrong line number sends the next agent to the wrong code.
- **The slice is a means, not the goal.** If verify fails twice, keep the fuller slice and tell the user instead of trimming harder. A too-small slice that breaks the task costs more than the tokens it saved.
- **Token discipline.** Budgets are set in phase 1 and honoured. Stop conditions: if the anchor neighbourhood alone exceeds the budget, escalate the tier (quick → standard → deep) once; if it still exceeds, tell the user and ask which part matters most instead of silently dropping anchors.
- **Read-only.** Slicing never edits code, never deletes files, never connects an app, never sends an email, message, or post. If the downstream task needs one of those, that is a separate step with its own approval.
- **No secrets in a slice.** Never include passwords, tokens, API keys, PINs, or credential values. If kept code references a secret, include the reference name only and note where the value lives.
- **Bengali delivery for study/exam work.** Slice summaries for HSC Chemistry packs and other exam work are written in Bengali, matching the user's exam language.

## Worked examples

**Example 1 — standard tier, ExampleApp bug.** Task: "the blocker toggle does nothing on first setup". Scope anchors on the Blocker screen composable, the toggle handler, and the Device Admin / Accessibility activation path. Map builds the import graph around those files only. Expand–trim adds one hop of callers/callees (the settings repository, the permission helper) and drops the unrelated prayer-tracking and streak modules. Verify re-checks every symbol on disk; the manifest lists 6 files, ~9,000 estimated tokens, and the dropped modules with reasons.

**Example 2 — quick tier, ShopExample pricing.** Task: "where is the express delivery fee computed?" One anchor symbol, one hop: the fee function plus its caller (the order summary) and the config keys it reads. Slice: 2 files, ~2,500 estimated tokens, manifest only.

**Example 3 — deep tier, refactor.** Task: "move ShopExample's order flow off the old checkout path". Three hops, second expand-trim pass after verify finds a missing caller in the notification sender. Slice: 14 files, ~21,000 estimated tokens, with the dropped list naming the payment-webhook module (out of scope — separate task).

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; sequential, brief = sub-skill file + full context.
- `muse.exec` (`grep -rn`, `rg`, `wc -c`, `git grep`) — the mapping workhorse: find definitions, callers, imports. Never paste a whole repo listing into context; grep first, read only the hits.
- `muse.read` — read only the symbol ranges the map says are needed, with `offset`/`limit`.
- `scripts/slice_check.py` — deterministic manifest checker: every listed file must exist, every listed symbol must appear in its file, estimated tokens recomputed from bytes. No network, no model calls, no secrets.
- `muse.memory_search` — before slicing, check what durable memory already holds about the codebase (ShopExample model, ExampleApp structure), so the slice doesn't re-derive what is already known and doesn't contradict it.
- `muse.write` — the manifest lives under `~/workspace/slices/<task-slug>/`; never in `/tmp` (ephemeral) and never in chat alone.

## Relation to neighbouring skills

- **context-compression:** owns compressing finished session text and decisions. This skill owns slicing live code before work starts. If the job is "the session is too long", use context-compression; if it is "the codebase is too big for this task", use this skill.
- **context-optimization:** owns token-budget engineering (caching, routing, pruning prompts). This skill owns selecting which code enters the budget in the first place.
- **find-bugs / code-review / systematic-debugging:** consume a slice — run this skill first to build the slice, then hand the manifest to the debugging or review skill. Never paste the whole repo into a review.
- **skill-improver:** owns auditing a skill. Use it to audit this skill; this skill does not audit itself.
