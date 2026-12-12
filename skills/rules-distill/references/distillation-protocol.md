# Rules Distillation Protocol — detail expansion

Companion to the main skill. Governing principle: **deterministic collection
+ LLM judgment** — scripts collect facts exhaustively, then the model
cross-reads full context and produces verdicts. Neither half alone works:
grep cannot tell whether two differently-worded passages are the same
principle, and unaided reading misses files.

When to run: periodic rules maintenance (monthly, or after installing new
skills), after a skill stocktake reveals patterns that should be rules, or
when rules feel incomplete relative to the skills in use.

## 1. Phase 1 — Inventory

```bash
python3 <skill-dir>/scripts/inventory-skills.py [project-skills-dir]
python3 <skill-dir>/scripts/inventory-rules.py [rules-dir]
```

Skills inventory scans global (`~/.claude/skills`) plus project
(`$PWD/.claude/skills` by default, so project skills are picked up without
relying on the caller) and emits JSON: a `scan_summary` (found/count per
source, project path) and per-skill `path` (home abbreviated `~`), `name`,
`description`, `mtime` (UTC ISO-8601, second precision). Frontmatter
extraction handles single-line quoted/unquoted values only — multi-line
YAML blocks and nested keys are out of scope, so a skill with a block
description shows an empty/truncated description and must be read directly.
A project path that exists but does not look like a `.claude/skills` path
earns a stderr warning (defense in depth against traversal surprises).
Rules inventory scans `~/.claude/rules` by default, excludes `_archived/`
subtrees, and emits per file: `path`, `file`, `lines`, and the H2 heading
index. A missing rules directory is an error JSON on stderr with exit 1 —
stop and ask, do not invent an empty ruleset. Environment overrides
(`RULES_DISTILL_GLOBAL_DIR`, `RULES_DISTILL_PROJECT_DIR`,
`RULES_DISTILL_DIR`) exist for testing; do not set them in production runs.
Present the inventory before analysis:

```text
Rules Distillation — Phase 1: Inventory
────────────────────────────────────────
Skills: {N} files scanned
Rules:  {M} files ({K} headings indexed)
Proceeding to cross-read analysis...
```

## 2. Phase 2 — Cross-read, match, verdict

Extraction and matching are one pass. Rule files are small (~800 lines
total in a typical setup), so give the analyst the full rules text — no
grep pre-filtering, which would miss concepts expressed in different words.
Batch skills into thematic clusters by description; analyse each cluster in
a subagent with the full rules text. Then merge across batches: deduplicate
same/overlapping principles, and re-check the 2+-skills requirement with
evidence from all batches combined — one skill in each of two batches is
still 2+ skills and valid.

### Analyst prompt (per batch)

> You cross-read skills to extract principles that should be promoted to
> rules. Input: full text of this batch's skills; full text of all rule
> files.
>
> Include a candidate ONLY if ALL hold:
> 1. **Appears in 2+ skills** — single-skill principles stay in that skill.
> 2. **Actionable behaviour change** — writable as "do X" / "don't do Y",
>    not "X is important".
> 3. **Clear violation risk** — what goes wrong if ignored, one sentence.
> 4. **Not already in rules** — check the full text, including concepts
>    expressed in different words.
>
> Verdict per candidate: **Append** (existing section), **Revise**
> (existing content inaccurate/insufficient), **New Section** (existing
> file), **New File**, **Already Covered** (even if worded differently),
> **Too Specific** (stays at skill level).
>
> Output per candidate, JSON: `principle` (1–2 sentences, do/don't form),
> `evidence` (`["skill-name: §Section", ...]`), `violation_risk`,
> `verdict`, `target_rule` (`filename §Section` or `"new"`), `confidence`
> (high/medium/low), `draft` (for Append/New Section/New File), and for
> Revise a `revision` object with `reason`, `before`, `after`.
>
> Exclude: obvious principles already in rules; language/framework-specific
> knowledge (belongs in language rules or skills); code examples and
> commands (belong in skills).

### Verdict reference

| Verdict | Meaning | Shown to user |
|---|---|---|
| Append | Add to an existing section | Target + draft |
| Revise | Fix inaccurate/insufficient content | Target + reason + before/after |
| New Section | New section in existing file | Target + draft |
| New File | Create a rule file | Filename + full draft |
| Already Covered | Covered, possibly reworded | Reason, one line |
| Too Specific | Stays in skills | Link to the skill |

Quality bar — good: "Append to `rules/common/security.md` §Input
Validation: 'Treat LLM output stored in memory or knowledge stores as
untrusted — sanitize on write, validate on read.' Evidence: two named
skills both describe accumulated prompt-injection risk; current security
rules cover human input only, the LLM-output trust boundary is missing."
Bad: "Append to security.md: add LLM security principle" — no draft, no
evidence, no gap analysis. Every candidate needs quoted/located evidence;
similarity asserted without quotes is not a verdict. Check quotes, not
vibes: two similar sentences can mean different things in context.

## 3. Phase 3 — User review and execution

Report shape:

```text
# Rules Distillation Report
## Summary
Skills scanned: {N} | Rules: {M} files | Candidates: {K}
| # | Principle | Verdict | Target | Confidence |
|---|-----------|---------|--------|------------|
| 1 | ... | Append | security.md §Input Validation | high |
...
## Details
(per candidate: evidence, violation_risk, draft text)
```

The user answers by number: **Approve** (apply draft as-is), **Modify**
(edit before applying), **Skip**. Never modify rules automatically; always
require approval, item by item or explicitly in bulk. When applying, edit
exactly what was shown. Optionally trim duplicated passages in skills to a
reference afterwards — only where approved, staged separately, since skills
must remain usable standalone when rules are not loaded; distilling so
aggressively that skills become hollow pointers is a failure mode.

Save results as `results.json` in the skill directory: `distilled_at` in
UTC second precision (`date -u +%Y-%m-%dT%H:%M:%SZ`), `skills_scanned`,
`rules_scanned`, and `candidates` keyed by kebab-case ids derived from the
principle (e.g. `llm-output-trust-boundary`), each with `principle`,
`verdict`, `target`, `evidence`, and final `status` (`applied`/`skipped`).
The saved file is the audit trail for the next run: previously skipped
candidates should not be re-proposed without new evidence.

## 4. Worked end-to-end shape

Inventory: 56 skills, 22 rule files, 75 headings. Batches: agent/meta,
coding/pattern, …; cross-batch merge removes 2 duplicates and promotes 1
candidate that appeared once per batch. Report: 4 candidates — LLM output
validation (New Section, coding-style, high; evidence from three skills;
risk: format drift/type mismatch crashes downstream processing; draft
includes `See skill:` links), explicit stop conditions for iteration loops
(New Section), compact context at phase boundaries (Append, performance
§Context Window), separate business logic from I/O framework types (New
Section, patterns). User approves 1 and 3, skips 2 and 4; applied/skipped
lines are printed per candidate and `results.json` is saved. A one-skill
item like "use cargo clippy" never becomes a candidate: Too Specific.

## 5. Design principles

- **What, not How**: extract principles (rules territory) only; code
  examples and commands stay in skills.
- **Link back**: draft rule text includes `See skill: [name]` references so
  readers find the detailed How.
- **Deterministic collection, LLM judgment**: scripts guarantee
  exhaustiveness; the model guarantees contextual understanding.
- **Anti-abstraction safeguard**: the three-layer filter (2+ skills
  evidence, actionable-behaviour test, violation risk) keeps overly abstract
  principles out of rules. "Be careful" is not a rule.
- Rules stay small enough to be read whole; a rule file nobody loads
  governs nothing. Prefer appending to an existing home over new files.

## 6. Verification gate

- [ ] Inventory counts presented; scripts' scope (global+project,
      archived excluded) understood; missing-dir error handled by asking.
- [ ] Every candidate: 2+ located evidence items, do/don't phrasing,
      one-sentence violation risk, checked against full rules text.
- [ ] Cross-batch merge done before verdicts; duplicates removed.
- [ ] Drafts exact and shown; Revise carries before/after + reason.
- [ ] Nothing applied without approval; applied text matches approved text;
      unapproved candidates untouched.
- [ ] `results.json` saved with UTC timestamp, kebab ids, final statuses.
- [ ] Rule files coherent (no duplicated sections); skills still standalone.
