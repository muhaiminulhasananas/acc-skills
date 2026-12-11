---
name: diagnose
description: "Use when starting an elements-of-style pass, before any rewriting: classify the prose (type, audience, language), flag which of Strunk's 18 rules apply, and quote each problem. No rewriting in this phase."
---

# Diagnose (Elements of Style, Phase 1)

Your job: read the draft once and say what is wrong with it, precisely — with quotes. You do not rewrite anything. You return a diagnosis the rewrite phase works from.

## What you receive

The draft text, plus context: what it is (doc, message, report, study note, UI copy), who will read it, and the language (English or Bengali).

## Steps

### 1. Classify the prose

- **Type:** documentation / report / message / email / commit text / UI copy / study material / other.
- **Audience:** who reads it and what they need from it (a decision, an instruction, an explanation, a grade).
- **Language:** English (full 18 rules apply) or Bengali (principles only — clarity, concision, concrete language, one topic per paragraph; English punctuation/usage rules do not apply). Record this first; it gates everything below.
- **Length:** word count and paragraph count, so later phases can budget.

### 2. Check the big three first (Rules 10, 12, 13)

These fix most agent prose. For each, quote up to 5 offending passages:

- **Rule 10 — active voice:** passive constructions, *there is/are*, *it was found that*, stacked passives.
- **Rule 12 — concrete language:** vague generalities, abstract nouns standing in for facts, missing numbers/examples where one would settle the point.
- **Rule 13 — needless words:** *the fact that, in order to, due to the fact that, it is important to note that, a number of, utilize/leverage*, empty intensifiers (*very, really, interesting*), throat-clearing openers.

### 3. Check the remaining composition rules (8, 9, 11, 14–18)

- Rule 8: paragraphs mixing two topics. Rule 9: missing topic sentence, ending on a digression.
- Rule 11: hedged negatives (*not very often, did not have much confidence in*).
- Rule 14: a run of loose *and/but/so* sentences. Rule 15: broken parallel form. Rule 16: modifiers and relatives far from what they modify. Rule 17: tense shifts in a summary. Rule 18: the important words buried mid-sentence.

### 4. Flag usage issues for phase 3 — do not fix them

Note (don't correct) anything that smells like Rules 1–7 or the misused-words list: comma splices, dangling participles, *less/fewer*, *like/as*, *its/it's*, *that/which*. Phase 3 owns those.

### 5. Rank the findings

Order the rule-hits by impact: what most damages clarity for this audience. Top 3 first. If the draft is already clean, say so plainly — a clean draft gets an empty hit list, not invented problems.

## Budgets

One pass over the draft. Max 5 quoted examples per rule; quote the shortest span that shows the problem. Never rewrite a sentence here — quoting is the whole job.

## Rules that never bend

- Quote exactly; never paraphrase a problem into existence. A finding with no quote is a guess, not a diagnosis.
- Never change meaning while diagnosing — you are not editing yet.
- Bengali text: judge it on clarity, concision, concreteness, and paragraph structure only.
- Never invent a problem to fill the list. A short clean message diagnoses clean.

## Return contract

```yaml
classification: {type, audience, language, words, paragraphs}
rule_hits:
  - rule: 13
    problem: "needless words"
    quotes: ["<exact quote 1>", "<exact quote 2>"]
    # one entry per rule hit, most impactful first
usage_flags_for_phase_3:
  - "<exact span> — suspected Rule 5 comma splice"
left_alone: ["<deliberately untouched span + one-line reason>"]
verdict: "needs rewrite" | "light polish only" | "clean as written"
```
