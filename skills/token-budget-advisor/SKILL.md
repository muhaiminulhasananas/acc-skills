---
name: token-budget-advisor
description: "Let the user choose response depth before you answer: estimate tokens, offer 25/50/75/100% depth options, then answer at the chosen level. Use when the user asks to control length or token spend ('short version', 'brief answer', 'respuesta corta', 'responde al 50%', 'ahorrar tokens'). Skip when depth is already set, or when 'token' means an auth/payment token."
---

# Token Budget Advisor

Some users pay per token, some read on a phone, some just hate walls of text. This skill turns "how much answer do you want?" into an explicit, priced choice — once — instead of guessing wrong every time.

## When it applies

Trigger on explicit length/budget language in any language the user uses: "short version", "brief", "tl;dr", "respuesta corta vs larga", "cuántos tokens", "ahorrar tokens", "responde al 50%", "dame la versión corta", "quiero controlar cuánto usas".

Do **not** trigger when: depth was already chosen this session (honor it silently), the question is trivial (a one-line answer has no depths), or "token" refers to authentication, API keys, crypto, or payment tokens.

## How it works

1. **Estimate.** Rough input size: characters ÷ 4 ≈ tokens for English; code and non-Latin scripts run denser (÷ 3 or worse). Then estimate a full (100%) answer from the question's complexity: a factual lookup might be 150 tokens; a design comparison, 1,500.
2. **Offer four depths** with concrete estimates and what each includes, e.g.:

   ```text
   How deep should I go?
   25% (~200 tokens) — bottom line + key reason
   50% (~400 tokens) — main points, brief justification
   75% (~600 tokens) — full reasoning, minor detail trimmed
   100% (~800 tokens) — everything, examples included
   ```

   The percentages are relative to *your* full answer, so define what 100% contains. Numbers are estimates — present them with `~`, never as exact counts.
3. **Answer at the chosen level.** Actually scale: 25% is not the 100% answer with smaller font. Cut examples first, then caveats, then secondary points; keep the conclusion and the single strongest reason at every level.
4. **Remember the choice** for the session. Don't re-ask per message unless the user signals a change ("ok now the full version").

## Shortcuts

If the user already stated a depth in the request ("briefly, why did the build fail?"), skip the menu and deliver at roughly 25–50%. If they say "full detail", go straight to 100%. The menu is for when they ask to *control* depth, not a toll booth on every answer.

## Example

User: "Explain database indexing, but I want to control how many tokens you use."
→ Offer depths: 25% (~150 tokens: what an index is + when it helps), 50% (~300: + B-tree intuition, write cost), 75% (~450: + composite indexes, common mistakes), 100% (~600: + worked query example). User picks 50% → answer in ~300 tokens covering exactly the promised scope, no example query smuggled in.

## Verification gate

- The delivered answer's length is in the promised band (within ~±30%; estimates are rough, but 25% must not arrive as 90%).
- Content matches what the chosen tier promised to include/exclude.
- The choice persists for subsequent answers without re-asking.

## Pitfalls

- False precision: tokenizers differ by model and language. Estimates with `~`, always.
- Padding a short tier to look substantial, or cramming the full answer into 25% by removing whitespace and structure — unreadable density defeats the purpose.
- Asking the menu when the user asked a yes/no question.
- Treating the budget as a reason to omit a critical warning. If the short answer would be misleading or unsafe without a caveat, include the caveat and note the overage.

## Deep reference

### Estimation method

Input estimate: English prose ≈ chars/4; code ≈ chars/3.5; CJK ≈ chars/1.5–2; other scripts (Arabic, Devanagari, Bengali) ≈ chars/2–3; JSON/logs denser. These are planning numbers, ±30%. Full-answer estimate by task type:

| Task | Typical 100% |
|---|---|
| Factual lookup / definition | 100–250 tokens |
| How-to with steps | 300–700 |
| Comparison / trade-off analysis | 600–1,200 |
| Code explanation (one function) | 300–600 |
| Design/architecture proposal | 1,000–2,500 |
| Long-form writing | user-specified; ask if unclear |

State the basis in one clause ("full answer ≈800 tokens") so percentages mean something. If the user cares about *cost*, convert with the model's current per-token price if known — and label it an estimate with the price basis; never invent pricing.

### What each tier keeps and cuts

- **25%:** conclusion + single strongest reason + critical caveat. No examples, no alternatives, no background.
- **50%:** main points with brief justification, one example maximum, key caveats.
- **75%:** full reasoning, examples, alternatives considered; trim tangents, repetition, exhaustive lists.
- **100%:** everything relevant: background, edge cases, examples, references to explore.

Cutting order when compressing: examples → background/history → secondary alternatives → caveats (never safety-critical ones) → supporting points. Never cut: the direct answer, safety warnings, or a caveat whose absence makes the answer wrong.

### Interaction patterns

Menu once, then remember. Mid-session changes: "shorter" / "más corto" drops a tier; "full version" jumps to 100% for that answer (ask or note whether it resets the session default — default: one-off). If the user ignores the menu and asks a new question, answer at 50% and don't re-ask. If they pick a tier and the answer genuinely can't fit (complex code, required detail), deliver the minimum viable completeness and note the overage and why — silent 3× overruns destroy trust in the estimates.

### Multilingual triggers (examples, not exhaustive)

English: "short version", "brief", "tl;dr", "token budget", "save tokens". Spanish: "respuesta corta", "versión corta", "responde al 50%", "ahorrar tokens", "cuántos tokens". Portuguese: "resposta curta", "economizar tokens". French: "réponse courte", "version courte". German: "kurze Antwort", "Token sparen". Respond in the user's language, menu included. Non-triggers: auth tokens, API tokens, crypto tokens, "token" in code questions — context decides; when ambiguous and the question is technical, assume technical.

### Worked examples

1. User: "Explain TCP vs UDP, short version." → No menu (depth stated): ~150-token answer, conclusion-first.
2. User: "I want to control how many tokens you use. Explain database indexing." → Menu with estimates (25%≈150 … 100%≈600), user picks 50%, answer ≈300 tokens with B-tree intuition + write cost, no worked query (promised only at 100%).
3. User at 25% default asks "Is this migration safe to run on prod?" → Answer short but include the blocking caveat (locks table, needs maintenance window) even if it pushes past 25%; note why.

### Precision and honesty

Tokenizers differ per model; your estimate is not a meter reading. Use `~`, round to friendly numbers (200, not 213), and never claim exact counts unless the harness reports actual usage — if it does, you may reference real numbers for past answers. Percentages are relative to your planned full answer, not to some universal scale; say what 100% includes so the choice is informed.

### Anti-patterns

Menu on trivial questions · re-asking every message · 25% answer that's 90% with whitespace removed · padding short tiers · dropping safety caveats for budget · fake precision · treating budget as license for incomplete code (code must still run; cut explanation around it, not correctness).
