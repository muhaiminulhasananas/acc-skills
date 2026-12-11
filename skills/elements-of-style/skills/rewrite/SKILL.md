---
name: rewrite
description: "Use after diagnose, when the rule-hits are known: rewrite the draft applying Strunk's composition rules 8–18 (active voice, positive form, concrete language, omit needless words, parallel form, emphatic ending), with every change citing its rule. Never changes meaning, facts, numbers, or dates."
---

# Rewrite (Elements of Style, Phase 2)

Your job: take the diagnose phase's rule-hits and produce the revised text. Every change cites its rule. Meaning, facts, numbers, dates, names, code identifiers, file paths, and quoted text stay exactly as written.

## What you receive

The draft plus the diagnose return (classification + ranked rule-hits). If no diagnose return exists, do a quick diagnose in your head first — never rewrite blind.

## Steps

### 1. Work in order of impact

Apply the diagnose ranking top-first: Rules 10, 12, 13 usually come first, then 11, 15, 16, 18, then 8, 9, 14, 17. Work paragraph by paragraph so the text stays coherent.

### 2. Apply the composition rules

- **Rule 13 — omit needless words:** cut padding phrases first; a cut word needs no other fix. (*the fact that* → the clause itself; *in order to* → *to*; *it is important to note that* → delete.)
- **Rule 10 — active voice:** name the actor; replace *there is/are* and *it was found that* with a real verb. Keep the passive only where diagnose showed the sentence is about the thing acted on.
- **Rule 12 — concrete language:** replace vague generalities with the specific fact, number, or example the draft already contains — never invent a new fact to make a sentence concrete. If the concrete detail is missing, flag it for the user instead of guessing it.
- **Rule 11 — positive form:** turn hedged negatives into direct assertions (*did not pay any attention to* → *ignored*).
- **Rule 15 — parallel form:** make co-ordinate ideas match in shape.
- **Rule 16 — related words together:** move modifiers next to what they modify; move frontable time/place phrases to the front.
- **Rule 18 — emphatic ending:** move the new, important element to the end of the sentence; move the emphatic sentence to the end of the paragraph.
- **Rules 8, 9 — paragraph shape:** split a paragraph that covers two topics; give each paragraph a topic sentence and an ending that conforms to its beginning.
- **Rule 14 — loose sentences:** recast enough of a run of *and/but/so* sentences into simple, semicolon, or periodic forms to break the monotony.
- **Rule 17 — tense:** pick one tense for a summary and hold it throughout.

### 3. Agent-tic sweep

Check the draft against the modern appendix in `~/.claude/skills/elements-of-style/references/rules.md` (section IV): *utilize/leverage, delve, crucial/pivotal, Moreover/Furthermore chains, not only…but also, This section will discuss…*. One plain word replaces each. Sweep only tics that are also Rule 13 violations (needless words); voice and AI-tell work belongs to the humanizer skill, not this phase.

### 4. Preserve voice and language

- Bengali stays Bengali: tighten in Bengali using the principles (clarity, concision, concreteness, one topic per paragraph). Never translate to English to apply a rule.
- A casual message stays casual; a formal report stays formal. Tighten inside the voice — don't replace it.
- Keep the user's own phrasing wherever it is already clear. Rewrite only what a rule actually hits.

## Budgets

Max 2 revision passes per section. If a sentence still resists after 2 passes, recast it from scratch or leave it and flag it in the return — never polish the same sentence a third time.

## Rules that never bend

- **Never change meaning.** A tighter sentence that says something different is a failure, not an edit.
- **Never invent facts.** No new numbers, dates, claims, or examples. Missing concrete detail is flagged, not fabricated.
- **Never touch** quoted text, code, identifiers, file paths, numbers, dates, or names — style never rewrites those.
- Every change cites its rule number in the return. An uncited change is an unjustified change.
- Do not fix punctuation/usage (Rules 1–7, misused words) here — that is phase 3's job. If you spot one, flag it and move on.

## Return contract

```yaml
revised_text: "<the full revised text>"
changes:
  - rule: 13
    before: "<exact original sentence>"
    after: "<exact revised sentence>"
    why: "<one line>"
left_alone:
  - text: "<span left unchanged>"
    reason: "<why no rule applies, or why a rewrite would change meaning>"
flagged_for_user:
  - "<missing concrete detail or sentence that resisted 2 passes>"
```
