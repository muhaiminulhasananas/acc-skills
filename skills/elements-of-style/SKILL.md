---
name: elements-of-style
description: "Write clear, strong, concise prose for docs, messages, and content — Strunk & White's Elements of Style rules (active voice, omit needless words, concrete language) adapted for agent-written English, with a copyedit pass that tightens and rewrites without changing meaning. Use whenever writing or editing sentences a human will read: documentation, README files, reports, messages, commit text, UI copy, or study material. Do NOT use for code itself, or for Bengali grammar rules (apply only the clarity principles there)."
---

# Elements of Style (Muse)

Clear, strong writing for docs, messages, and content — William Strunk Jr.'s *The Elements of Style* (1918, public domain), adapted for prose written by an agent. The original is a 12,000-token reference; this skill distils it into 18 rules you can apply from memory, plus a copyedit pipeline that checks its own work.

## When to use

- Writing or editing any prose a human will read: documentation, README files, reports, summaries, messages, emails, commit messages, PR descriptions, error messages, UI copy, help text, study notes.
- A draft feels wordy, vague, passive, or hedged and needs tightening.
- The user asks for clearer, shorter, stronger, or more professional wording.

## When NOT to use

- Code, config, or data — style rules govern sentences, not syntax.
- Bengali text: apply only the *principles* (clarity, concision, concrete language, one topic per paragraph). English punctuation and usage rules (possessives, commas, *who/whom*) do not transfer to Bengali. HSC Chemistry material stays in Bengali; tighten it in Bengali, never translate it to apply a rule.
- When the ask is voice, not clarity — "make this sound like me / less AI-written / more natural" — use **humanizer**, not this skill. Elements-of-style fixes clarity, force, and correctness; humanizer fixes voice and AI tells. If both are needed, run elements-of-style first, humanizer second.
- When the user asked for a specific voice that breaks a rule on purpose (e.g. a deliberately loose, chatty message) — say which rule you are setting aside and why, then leave it alone.

## The 18 rules — condensed

Full wording, examples, and the misused-words list live in `~/.claude/skills/elements-of-style/references/rules.md`. Read it when a rule is unclear; do not paste it into chat.

**Usage (grammar and punctuation)**
1. Possessive singular adds **'s** (*Charles's friend*). Pronominal possessives (*hers, its, theirs*) take no apostrophe.
2. Oxford comma in a series of three or more (*red, white, and blue*).
3. Enclose parenthetic expressions between commas — never one comma alone.
4. Comma before a conjunction introducing a co-ordinate clause.
5. Never join independent clauses with a comma — use a semicolon or a period.
6. Do not break sentences in two (no period where a comma belongs).
7. A participial phrase at the start of a sentence must refer to the grammatical subject.

**Composition (clarity and force)**
8. One paragraph per topic.
9. Begin each paragraph with a topic sentence; end it in conformity with the beginning.
10. **Use the active voice.** (*Dead leaves covered the ground*, not *There were a great number of dead leaves lying on the ground*.)
11. **Put statements in positive form.** (*He usually came late*, not *He was not very often on time*.)
12. **Use definite, specific, concrete language.** (*It rained every day for a week*, not *A period of unfavorable weather set in*.)
13. **Omit needless words.** (*whether*, not *the question as to whether*; *since*, not *owing to the fact that*.)
14. Avoid a succession of loose sentences (clause after clause joined by *and/but/so*).
15. Express co-ordinate ideas in similar form (parallel construction).
16. Keep related words together — subject near its verb, modifier next to what it modifies.
17. In summaries, keep to one tense.
18. Place the emphatic words of a sentence at the end.

**The three rules that fix most agent prose:** 10 (active voice), 12 (concrete language), 13 (omit needless words). Apply those first; the rest polish.

## Agent-prose pitfalls — the habits this skill exists to catch

Agents overproduce these; check for them before anything else:

- **Hedged negatives:** *not very often, did not have much confidence in, it is not unlikely that* → say what IS (*usually late, distrusted, likely*).
- **Padding phrases:** *the fact that, in order to, due to the fact that, it is important to note that, in terms of, a number of, utilize, leverage, facilitate* → cut or replace with one plain word.
- **Empty intensifiers:** *very, really, extremely, interesting, importantly* → use a stronger word or none.
- **Passive fog:** *was done by, it was found that, there is/are* → name the actor.
- **Throat-clearing openers:** *In today's fast-paced world…, As an AI…, It should be noted that…* → delete; start with the point.
- **Vague nouns:** *factor, feature, aspect, nature, character, system, situation* standing in for a concrete thing → name the thing.
- **Needless words about the writing itself:** *This section will discuss…, As mentioned above…* → just write it.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + the draft + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and the revised text before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Diagnose | `skills/diagnose/SKILL.md` | Classify the prose (type, audience, language), flag which rules apply, quote each problem — no rewriting yet |
| 2. Rewrite | `skills/rewrite/SKILL.md` | Apply rules 8–18: active voice, concrete language, omit needless words, parallel form, emphatic ending — every change cites its rule |
| 3. Usage check | `skills/usage-check/SKILL.md` | Apply rules 1–7 and the misused-words list: punctuation, possessives, dangling participles, *less/fewer*, *like/as*, *that/which* |
| 4. Verify | `skills/verify/SKILL.md` | Verification gate: every claimed fix is real, meaning/facts/numbers/dates unchanged, language preserved — pass/fail with residuals |

**Short text (under ~300 words):** run all four phases inline in one pass — diagnose in your head, rewrite, usage-check, then verify against the checklist below. **Long text (docs, reports, study packs):** dispatch the phases; rewrite and usage-check may run in parallel on different sections only if the sections do not overlap, and verify always runs last on the whole text.

## Budgets — fixed, never open-ended

- Diagnose: max 1 pass over the draft; a rule-hit list, not an essay.
- Rewrite: max 2 revision passes per section. If a sentence still resists after 2 passes, recast it from scratch or leave it and flag it — never polish the same sentence a third time.
- Usage check: 1 pass; every flagged item cites rule number + the exact words.
- Verify: 1 pass; any failure sends the text back to the phase that owns it, once. A second failure is reported to the user with the residual issues listed, not polished in secret.

## Rules that never bend

- **Never change meaning.** A tighter sentence that says something different is a failure, not an edit. Facts, numbers, dates, names, code identifiers, file paths, and quoted text stay exactly as written — style never rewrites them.
- **Never claim what wasn't checked.** If verify did not run, say so. If a section was skipped (e.g. a code block), say which.
- **Preserve the user's voice and language.** Bengali stays Bengali; a casual message stays casual. Tighten inside the voice, don't replace it.
- **Show the work on request, hide it by default.** Deliver the revised text; keep the before/after pairs and rule citations in the phase returns (or a short "what changed" list if the user asks). Never dump a rule lecture alongside a two-line message.
- **Approval before any outward action.** This skill writes and edits text. It never sends, posts, emails, or publishes anything — that needs the user's explicit approval for that message and that destination, every time.
- **No passwords, tokens, or secrets** in skill files, drafts, or chat, ever. If a draft contains one, stop and tell the user; do not copyedit around it.
- **Token discipline.** The condensed rules above are the working set. The full reference (`~/.claude/skills/elements-of-style/references/rules.md`) is read only when a rule needs its examples or the misused-words list — never loaded "just in case".

## Worked example

User: "Tighten this ShopExample update for the investor note."

Draft: *"It is important to note that the fact that ShopExample was able to achieve a situation in which there were a number of orders that were delivered in a timely manner is a factor that is indicative of the fact that the model is working."*

- Diagnose: rules 10, 12, 13 hit; passive fog, *the fact that* ×2, vague *factor/situation*, *a number of*.
- Rewrite (rule 13, 12, 10): *"ShopExample delivered its early orders on time — the model works."*
- Usage check: no punctuation or usage errors; nothing to change.
- Verify: meaning preserved (early orders, on time, model works); no numbers invented; pass.

## Return contract

Every phase returns: what it did, the exact text it changed or flagged (with rule numbers), and what it deliberately left alone. The final delivery is the revised text plus, only if asked, a short list of the biggest changes with their rules.
