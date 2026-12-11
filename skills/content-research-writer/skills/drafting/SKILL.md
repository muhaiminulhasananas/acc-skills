---
name: content-research-writer-drafting
description: Phase 3 of content-research-writer — draft the piece section by section from the outline and the evidence ledger only, inserting inline citations as claim, source, and quote, with hook options and the writer's voice preserved.
---

# Drafting (Content Research Writer, Phase 3)

Write the draft from the outline and the evidence ledger — and from nothing else. Every factual sentence in the draft must come from a ledger claim; every ledger claim used must carry its citation inline. If a sentence has no ledger claim behind it, it is either opinion, story, or it does not belong in the draft yet.

## Inputs

- `~/workspace/writing/<slug>/brief.md` — outline, tier, voice notes, language, length.
- `~/workspace/writing/<slug>/evidence.md` — the evidence ledger; the only source of facts.
- Citation formats in `references/citation-format.md` — read it before writing.

## Steps

1. **Map the outline to the ledger.** For each outline section, list the ledger claim IDs that support it. A section with a `[research: ...]` flag and no verified claim behind it is drafted with a `[NEEDS SOURCE — see unverified.md]` placeholder in place of the factual sentence, never with an invented fact. A section whose claims are all UNVERIFIED is drafted around what is verified, and the unverified claim is left out.
2. **Draft the hook first, as 3 options.** One bold statement, one personal story, one surprising data point — each grounded in the ledger (the data option must cite a verified claim; the story option must be the user's own story from the brief, never an invented anecdote). For each option write one line on why it works for this audience. The user picks; the draft uses the pick. On a quick tier, draft 1 hook option instead of 3.
3. **Draft section by section, in outline order.** One section at a time, following the outline. Keep the writer's voice notes from the brief in front of every section: same sentence length, same openers, same tone. Suggest, don't replace — the draft enhances the writer's voice, it does not swap in a different one.
4. **Insert citations inline as you write.** Every factual claim gets its citation in the same sentence, in the format the user chose (inline author-date, numbered references, or footnotes — see `references/citation-format.md`). A paragraph with three factual claims carries three citations. The citation format is fixed for the whole piece; do not mix formats.
5. **Keep opinion and fact visibly apart.** Opinion, analysis, and the writer's own experience need no citation — but write them so they cannot be mistaken for sourced facts. Never write "studies show" without a citation. Never write a number without a citation. Never attribute a quote to a person the ledger does not name.
6. **Close with the conclusion from the outline:** summary of main points, call to action, final thought. The conclusion introduces no new factual claim — if it needs one, that claim belongs in a body section with its citation.
7. **Write `draft-v1.md`** to `~/workspace/writing/<slug>/draft-v1.md` (template below). If a revision pass runs, write `draft-v2.md` the same way and note what changed.
8. **Return the handoff** using the return contract below.

## Draft file template (`draft-v1.md`)

```markdown
# [Title]

[Hook — the picked option, with its citation if it carries a fact]

## Introduction
[Context, problem, what this piece covers — citations inline]

## [Section 1 Title]
[Body — every factual claim cited inline]

## [Section 2 Title]
[Body]

## Conclusion
[Summary, call to action, final thought — no new factual claims]

## References
1. Author. (Year). "Title". Publisher. URL. Accessed <date>.
2. ...

---
Draft notes (not part of the published piece):
- Hook options not picked: <the other 2, one line each>
- Placeholders: <list of [NEEDS SOURCE] markers, or "none">
- Claims left out: <verified claims not used, or "none">
```

## Return contract

Return to the orchestrator:

- `draft_path:` the path to `draft-v1.md` (or `draft-v2.md` on a revision pass).
- `hook_picked:` which hook option was used, and why in one line.
- `claims_used:` the ledger claim IDs cited in the draft, with the count.
- `placeholders:` the list of `[NEEDS SOURCE]` markers, or "none".
- `claims_left_out:` verified claims not used, or "none".
- `voice_check:` one line — does the draft read in the writer's voice from the brief, and what was done to keep it there.

## Rules

- Write only from the ledger. A fact that is not in the ledger is not in the draft.
- Never invent a statistic, a quote, an expert, or an anecdote. Never write a citation for a source that was not read in full.
- Never cite an UNVERIFIED or CONTESTED claim as if it were settled. A contested claim, if used at all, is presented with both sides and its status named.
- Keep the draft inside the brief's length (within 20%). If the ledger cannot fill the length, say so — do not pad with uncited filler.
- Deliver in the brief's language. For ShopExample launch copy, default to English with a Bengali version offered, unless the brief says otherwise.
- Do not publish, post, email, or send the draft. Drafting is the end of this phase's job.
