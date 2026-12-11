---
name: grill-with-docs
description: "Grill a plan or idea with sharp questions where every challenge is grounded in a document the user actually provided — cite the doc, section and quote, or don't ask. Use when the user asks to stress-test a plan against their own documents (business plan, spec, form, brief, notes), to check a plan against what their docs really say, or to expose contradictions and gaps between a plan and its paperwork. Do NOT use for a general grilling with no documents (use grill-me), for a quick factual answer, or when the user asked you to just build it."
---

# Grill With Docs (Muse)

Interrogate a plan or idea until the documents behind it either hold up or fall apart — and write down what survives. The GitHub original (mattpocock/skills, `skills/engineering/grill-with-docs`, MIT) is a 247-byte stub: it just says "call the Skill tool twice, for grilling and domain-modeling" — no citation discipline, no method for reading the docs, no verdict, nothing Muse can run on its own. Its two companions supply the real ideas this version keeps: **grilling** (design tree, frontier, rounds, recommended answers, facts found by subagents, decisions left to the user) and **domain-modeling** (challenge terms against a live glossary, cross-reference claims with code, record settled decisions as ADRs and glossary entries, lazily and sparingly). This version keeps that spine and adds what the original lacks: a citation contract (every question cites a doc the user provided, with section and quote, or it is not asked), a doc-intake and cross-doc audit before the first question, contradiction and staleness hunting across the user's own paperwork, and a cited verdict plus glossary/ADR record at the end.

## Boundary vs grill-me — read this first

- **grill-me** = general grilling. It attacks the plan from first principles: assumptions, risks, facts from live sources, the real codebase. It needs no documents at all.
- **grill-with-docs** = docs-backed grilling. Every challenge must be grounded in a document the user actually provided. If a question cannot cite a doc, section and quote, it does not get asked in this session — it goes to the uncited list for grill-me, or to fact-finding.
- If the user says "grill me" with no documents in play, use **grill-me**. If they say "grill this against my plan / form / spec / brief", use **grill-with-docs**. If they provided docs *and* want free-form challenges too, run grill-with-docs first (what the paperwork actually says), then offer a grill-me round for the rest.

## What "docs" means here

Two directions, both in scope:

1. **Docs in** — documents the user provided: business plan, SME grant form, spec, brief, notes, PDFs, Google Docs, spreadsheets. These are the evidence. Nothing in them is taken on trust; everything in them is citable.
2. **Docs out** — documents the session creates: a `GLOSSARY.md` (settled terms) and ADRs in `docs/adr/` (settled hard-to-reverse decisions), written lazily, only when something is actually settled. Same discipline as the original's domain-modeling: a glossary holds terms only, never implementation; an ADR is offered only when the decision is hard to reverse, surprising without context, and the result of a real trade-off.

## How it works

One main agent runs the interview. Four phases, one subagent per phase, dispatched with `subagent.spawn` (brief = the sub-skill file path + full task context; subagents don't inherit context). Do not poll for results; they arrive as handoffs. A subagent's "success" report is never evidence on its own — verify the files and citations on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/doc-intake/SKILL.md` | Collect the user's documents, read each in full, build the citation registry (doc ID, source, sections, key quotes). No usable doc = stop and ask, never grill from memory. |
| 2. Audit | `skills/doc-audit/SKILL.md` | Cross-check the docs against each other and against the plan: contradictions, stale numbers, claims with no source, missing sections. Returns a cited gap map. |
| 3. Grilling | `skills/grilling/SKILL.md` | Design-tree interview in rounds; every question carries a citation (doc + section + quote). Uncited questions are dropped or deferred, never asked. |
| 4. Record | `skills/record/SKILL.md` | Cited verdict (solid / open / must change / ready or not), glossary updates, ADRs for settled hard decisions, and the uncited list handed to grill-me. |

Phases 1–2 run in sequence before any question is asked. Phase 3 is the interview. Phase 4 closes the session.

## The citation contract — the rule that defines this skill

- **Every question cites.** Format: `📄 [D2 §12, p.4] "…quoted words from the doc…"`. The quote must be verbatim and the section real. A citation to a doc the user did not provide is not a citation.
- **No citation, no question.** If the sharpest challenge has no doc behind it, it goes on the uncited list (returned by phase 3, offered as a grill-me round). Never dress a general challenge up with a borrowed citation.
- **Quotes are evidence, not decoration.** The quote must be the words that make the question bite — the number that contradicts the plan, the clause the plan ignores, the term the plan uses two ways.
- **Contradictions outrank gaps.** A doc that says X while the plan says Y is asked first. A missing section is asked second. A vague term is asked third.
- **Never claim what wasn't read.** A doc named but not read is not evidence. A page not opened is not a section. Say what was not read in the verdict.

## The interview (phase 3, in brief)

Map the plan as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every decision whose prerequisites are already settled — the questions you can ask now without guessing at answers you have not heard yet. Ask the whole frontier in one round, in this exact format so the user can answer by number:

```
📄 [D2 §12] "…quote that makes this question necessary…"

❓ **Q1** - **<question title>**: <question body, with choices if there are any>

➡️ <your recommended answer>

---

📄 [D1 §3] "…quote…"

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer>
```

Word each question so "yes" accepts the recommendation. If a recommendation argues *against* the question as worded, say so — the user answers the recommendation, not the question. Use `muse.create_options` when the user must choose between approaches. Then wait for the user's answers before the next round. A settled decision pushes the frontier outward and unblocks the questions that depended on it.

## Session health — check yourself

- Offer the pace once, before the first round: the whole round at once, or one question at a time? Default is the whole round. One at a time fits users who read slowly, work in a second language, or read on a phone.
- Count rounds, not questions. Past four or five rounds with the frontier still expanding means the scope is too large — stop and propose splitting the work, then grill each piece against its own docs.
- Later rounds must ask things the first round could not have asked. If they don't, you are going in circles.
- The user should disagree with something. A session with no pushback is a session they did not need.
- They should end up somewhere they didn't expect — a question that showed them their own documents disagree with each other.
- If an answer should have changed another question in the same round, say so and reopen that branch in the next round. If a frontier question needs a fact, dispatch a fact-finding agent mid-session and keep asking the rest — only the questions downstream of that fact wait.

## When to use

- The user asks to stress-test, challenge, or grill a plan *against their documents* — business plan vs form, spec vs brief, plan vs notes.
- The user wants to know where their paperwork contradicts itself or the plan.
- A decision needs its paper trail checked before it is committed.

## When NOT to use

- A general grilling with no documents — use **grill-me**.
- A quick factual answer or a single web search.
- A plan that is already settled and approved — grilling it again wastes the user's time.
- The user asked you to just build it. Grilling is a decision tool, not a delay tactic.
- Only one thin doc and no plan — there is nothing to cross-check; say so and offer grill-me instead.

## Rules that never bend

- Tough on the plan and the paperwork, never rude to the person. The questions attack the idea and the documents, not the user.
- The user owns the scope. If they say a question or a document is out of scope, drop it — do not argue.
- "I don't know" is a real answer. A question the user cannot answer is usually a sign to check a doc, prototype, or verify a fact — not to guess.
- Finding facts is your job, never the user's. If a question needs a fact from the environment, a subagent looks it up; never ask the user for something you could find yourself.
- Never answer your own decisions. Facts are yours to find; decisions are the user's to make. A session where the agent decides for the user has failed.
- Ungrillable questions stop the session: "one long form or three pages?" and "how should this feel?" need something to react to. Build the throwaway version, look at it, then come back.
- Passivity is the failure mode. If the user answers "agreed" to everything, say so plainly.
- Run the interview in the language the user is writing in. For the user's study/exam work, deliver in Bengali (বাংলা স্ক্রিপ্ট). Keep each round short enough to read on a phone.
- Do not act on the plan until the user confirms you have reached a shared understanding.
- Approval before any outward action: never email, message, post, or send anything as part of a session without the user's explicit approval.
- Never ask for, accept, or store a password or token. Never write one into a skill file, a glossary, or an ADR.
- Never invent a citation. A fabricated quote or section number is worse than no question at all.

## Worked example

the user: "Grill my ShopExample plan against the SME grant form." Phase 1 reads the business plan and the filled form, registers them as D1 (plan) and D2 (form). Phase 2 finds 13 mismatches — e.g. the plan still names the user as entrepreneur while the form names Example Person, and the rollout order differs (plan: example-region month 11; form: example-port-city month 11, Gazipur month 20). Phase 3 asks, in rounds, each question carrying its quote: `📄 [D1 §12] "…example-region, month 11…" vs 📄 [D2] "…example-port-city, month 11…" — which sequence is the real one, and does §12's money still hold for it?` Phase 4 delivers the cited verdict, updates the glossary (e.g. what "Phase 1" means now), and drafts ADRs only for the hard-to-reverse decisions the user actually settled — with the uncited challenges offered as a grill-me round.

## The sub-skills

- `skills/doc-intake/SKILL.md` — collect and read the user's docs; build the citation registry.
- `skills/doc-audit/SKILL.md` — cross-check docs vs docs and docs vs plan; cited gap map.
- `skills/grilling/SKILL.md` — design-tree interview in rounds; every question cited.
- `skills/record/SKILL.md` — cited verdict, glossary, ADRs, uncited list.
