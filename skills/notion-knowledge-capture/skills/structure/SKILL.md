---
name: structure
description: "Structure a classified Notion capture into its template (decision / how-to / FAQ / wiki / learning), preserving exact facts and leaving unknown fields empty. Use as Phase 3 of notion-knowledge-capture, after classification and before writing."
---

# Structure — Phase 3: Shape the Capture

Take the classified raw material and shape it into the template for its type. Structure adds headings and order — it never adds facts.

## Input

- The classification return from Phase 2: type(s), collection, existing page (if any), split plan.
- The raw material (verbatim) from Phase 1.
- Templates in `references/templates.md`.

## Method

### 1. Pick the template by type

| Type | Template sections |
|---|---|
| **Decision** | Context → Decision → Rationale → Options Considered (pros/cons each) → Consequences (+/−) → Implementation → Success metrics |
| **How-to** | Overview (time, complexity) → Prerequisites (checklist) → Steps (numbered) → Verification checklist → Troubleshooting → Related docs |
| **FAQ** | Short Answer (1–2 sentences first) → Detailed Explanation → Steps / Solutions (numbered options) → Prevention → Related Questions |
| **Wiki / concept** | Definition → Key points → Example → Common mistakes → Related pages |
| **Learning** | What Happened → What Went Well → What Didn't Go Well → Root Causes → Learnings → Action Items |
| **Note** | Summary (2–3 lines) → Key points → Source → Open questions |

### 2. Fill only from the source

- Copy commands, numbers, dates, names, and Bengali wording **verbatim** from the source material. A copied command with a typo is still more useful than a "fixed" one that was never run — but flag it: `⚠️ as stated in source — not verified`.
- Every template field with no source material stays empty or reads `Not stated`. Never invent a rationale, a consequence, or a step to complete the template.
- For decisions: every option the source mentions gets pros/cons, including the rejected ones. A decision record without the rejected options is useless later.
- For how-tos: steps stay in the source's order. If the order is unclear, say so in the draft instead of guessing.
- For HSC Chemistry notes: write the whole page in Bengali script, including the title and headings. Keep chemical symbols and formulas as-is (e.g. Na, H₂SO₄). Add a worked problem and a 2–3 question self-test when the source material supports them; otherwise omit them.

### 3. Draft the page body

Write the full page body as Markdown (Notion-flavoured: `##` headings, `-` bullets, numbered steps, fenced code blocks for commands). Put the title in the page properties, not in the body. Keep it tight: a decision record is ≤ 600 words, an FAQ entry ≤ 500 words, a how-to ≤ 800 words unless the procedure genuinely needs more.

### 4. Set the properties

From `references/database-schemas.md`, list the exact property values for the target database (title, select values, tags, date, status). If the database schema was fetched in Phase 2, use its exact property names; if not, list the intended properties and let Phase 4 fetch the schema first.

## Budgets and stop conditions

- ≤ 5 pages drafted per capture. More → report the first 5 and ask.
- If the source material contradicts itself (two different numbers, two different decisions), do not resolve it silently: draft both, flag the contradiction in the return, and let the user decide.

## Return schema

```markdown
## Structured draft(s)
### 1. <title>
- Type: <...>
- Collection / database: <...>
- Properties: <Title: ..., Status: ..., Tags: ..., Date: ...>
- Body: <full markdown draft>
- Gaps: <template fields left empty, and why>
- Contradictions flagged: <none | ...>
- Source fidelity check: <commands/numbers/dates copied verbatim: yes>
```

## Rules that never bend

- Structure never adds facts. An empty field is honest; an invented field is a lie.
- Verbatim facts, always. Paraphrase only the connective prose.
- Bengali for HSC material, the user's language otherwise.
- A draft is not a saved page — Phase 4 writes it, and only a fetch-back proves it is saved.
