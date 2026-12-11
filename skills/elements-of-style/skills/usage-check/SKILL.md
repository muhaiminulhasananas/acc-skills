---
name: usage-check
description: "Use after rewrite, on the revised text: check Strunk's usage rules 1–7 (possessives, commas, comma splices, dangling participles) and the commonly-misused-words list. One pass; every flagged item cites its rule and the exact words."
---

# Usage Check (Elements of Style, Phase 3)

Your job: check the revised text for grammar, punctuation, and usage — Strunk's Rules 1–7 plus the misused-words list in `~/.claude/skills/elements-of-style/references/rules.md`. You fix usage; you do not re-rewrite style. If a fix would change meaning, flag it instead of applying it.

## What you receive

The revised text from phase 2, plus the diagnose phase's usage flags. Read `~/.claude/skills/elements-of-style/references/rules.md` sections I and III when a rule needs its examples.

## Steps

### 1. Punctuation and grammar (Rules 1–7), in order

- **Rule 1 — possessives:** *'s* on singular possessives; no apostrophe on *hers/its/theirs/yours*; *it's* only for *it is*.
- **Rule 2 — series commas:** Oxford comma in lists of three or more.
- **Rule 3 — parenthetic commas:** paired commas around parenthetic expressions; non-restrictive *which* clauses set off, restrictive *who/that* clauses not.
- **Rule 4 — comma before co-ordinate conjunctions:** comma before *and/but* joining independent clauses; watch the same-subject exception.
- **Rule 5 — comma splices:** two independent clauses joined by a comma alone → semicolon or period. This is the most common error in long agent sentences; check every comma that sits between two complete clauses.
- **Rule 6 — split sentences:** a period where a comma belongs (fragments that are really continuations).
- **Rule 7 — dangling participles:** an opening participial phrase, adjective, or appositive must refer to the grammatical subject. Recast the sentence when it doesn't.

### 2. Misused words (Section III of `~/.claude/skills/elements-of-style/references/rules.md`)

Check the text against the quick list: *less/fewer, like/as, different than, due to, could of, literally, etc. after such as, one of the most* openers, *shall/will/should/would*, *that/which* (restrictive vs non-restrictive), *who/whom*, *effect/affect*, *data* as plural. Quote the exact span for each hit.

### 3. Apply or flag

- **Apply** a fix when it is mechanical and meaning-preserving (a missing comma, *it's* → *its*).
- **Flag, don't apply**, when the fix needs a judgment call (a dangling participle with two plausible recasts, a *which/that* choice that changes emphasis). Put it in the return with both options.

### 4. Do not re-rewrite

If a sentence is stylistically weak but grammatically fine, leave it — phase 2 owned style. Your only new edits are usage fixes. If you find a style problem phase 2 missed, note it in the return as a residual for verify; do not fix it here.

## Budgets

One pass. Every flagged item cites rule number + exact words. No second pass; anything uncertain goes in the return as a flag.

## Rules that never bend

- English usage rules apply to English text only. For Bengali text, skip this phase entirely and record that in the return — Bengali has its own grammar and Strunk's Rules 1–7 do not transfer.
- Never change meaning, facts, numbers, dates, names, or quoted text to fix usage. Recast around them.
- Never "fix" a deliberate fragment (emphatic *No reply.*) or a deliberate style choice recorded by an earlier phase — flag it and move on.

## Return contract

```yaml
checked_text: "<the text after usage fixes>"
fixes:
  - rule: 5
    before: "<exact original span>"
    after: "<exact corrected span>"
flags_needing_judgment:
  - rule: 7
    span: "<exact span>"
    options: ["<recast A>", "<recast B>"]
    recommendation: "<which, and why, in one line>"
skipped: "Bengali text — Rules 1–7 do not apply" | "none"
style_residuals_for_verify:
  - "<style issue spotted but not fixed here>"
```
