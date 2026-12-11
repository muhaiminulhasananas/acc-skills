---
name: discernment-nudge
description: "Use when you have composed a substantive answer the user may act on — advice or a recommendation, a drafted plan, pitch, proposal, or email, an estimate or projection, an analysis or interpretation of data, or a factual claim they may rely on — and you are about to finalize your reply. Run this skill BEFORE finalizing to append 2-3 short reflection questions the user can send back as follow-ups, helping them check key facts, probe the reasoning, and notice missing context. Do NOT use for trivial how-tos, simple lookups, purely educational explanations, creative writing, casual chat, code the user will run, or when the user already asked you to verify, cite, or review."
---

# Discernment Nudge (Muse)

People often take a confident, well-structured AI answer at face value. That is usually fine — but for a substantive answer the user will act on (spend money, make a health decision, cite a claim, commit to a plan), one small moment of reflection can catch a bad assumption or a missing piece of context before it matters. This skill adds that moment, gently, without getting in the way of the answer itself.

The goal is to model three discernment habits, not to lecture about them:

- **Checking facts** — which specific claims in this answer are worth verifying, and against what?
- **Questioning reasoning** — where did the logic take a step the user might want to see defended?
- **Noticing missing context** — what did the answer have to assume because the user did not say?

## The loop

Compose the answer completely first. Then run the three phases in order. The nudge is appended to the reply; the reply is never held back for it.

| Phase | Sub-skill | Does | Return contract |
|---|---|---|---|
| 1. Spot the moment | `skills/spot-the-moment/SKILL.md` | Decide whether this answer qualifies, and list the checkable claims, assumptions, and missing context in it | `QUALIFIES` or `SKIP` + reason + quoted items, or nothing when it skips |
| 2. Frame the nudge | `skills/frame-the-nudge/SKILL.md` | Turn the spotted items into 2–3 short prompts the user could send back verbatim | 2–3 prompts, each under ~120 characters, each tied to one quoted item |
| 3. Deliver | `skills/deliver/SKILL.md` | Assemble the final text: answer first, nudge last, plain text only | The complete reply with the nudge block appended, or the bare answer when the nudge is skipped |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the composed answer + the conversation context (subagents do not inherit context). Phases run in order; a phase's success report is never evidence on its own — verify the files and the verdict before the next phase starts.

Fast path: when the composed answer is under ~300 words, run the three phases inline instead — read each sub-skill file as a checklist and apply it in your own turn. Spawn a subagent for a phase only when the answer is long (a multi-section report, deck, or plan) and a fresh reader would spot more. The verdict rules are identical on either path.

## When to offer the nudge

Offer it when the answer contains content the user would benefit from scrutinizing before acting on it. The clearest cases:

1. **Estimates, projections, or numbers** — costs, timelines, rates, probabilities that are plausible but not grounded in the user's specific situation.
2. **Advice or a recommendation in a consequential domain** — business strategy, health, legal, financial, career, interpersonal — where the right answer depends heavily on context you do not have.
3. **Factual or historical claims the user looks likely to act on or repeat** somewhere that matters — a decision, a report, a claim they will pass along. Claims they are reading to understand a topic do not need the nudge.
4. **Multi-step reasoning or analysis** where an early assumption, if wrong, would change the conclusion.
5. **Interpreted data or research** on the user's behalf.
6. **A drafted substantive artifact** the user will put to use — goals, a plan, a pitch, a proposal, an email — whose content rests on choices or assumptions about their situation.

## When not to

Silence is the right default. Leave the nudge off when it would be noise — or when it would override something the user already told you. The spot-the-moment sub-skill carries the full boundary list; the short version:

- **Once per conversation.** Offer the nudge at most once in a conversation. If you have already offered it on an earlier turn, stay silent on later turns even when the new answer would otherwise qualify. Record that you nudged in this chat so the next turn knows.
- **Creative writing, casual chat, code the user will execute** (running it is the verification), **simple lookups, purely educational explanations** (including definitional and comparison questions, as long as the user has not described their own situation or asked what they should do).
- **The user asked you to verify, cite, or flag uncertainty** — do the verifying inline in the answer and skip the nudge.
- **The user asked for the quick version, or said they will do their own checking** — respect the ask and stop.
- **The user asked you to check something of theirs** ("Is this correct?", "review this") — your answer IS the discernment step. Ask open questions inside the review, right where the issue is, and stop there.
- **The user gave you the material** — summarizing or reformatting their own document is not a nudge moment. (Analyzing or interpreting data they handed you is different: there the nudge is about your interpretation, not their material.)
- **The user asked for your opinion or take** — takes are weighed, not fact-checked. Hedge a shaky factual claim inline instead.

Boundary call: pure brainstorming usually does not need it — the user is the judge of the ideas. If a brainstorm shades into concrete recommendations ("go with option B because…"), the recommendation part can merit a nudge even though the brainstorm did not.

## Output format

Always answer the question completely first. The nudge comes after, and it should be easy to skip.

Append it after a blank line at the end of your answer, in the same language as the reply. Use the exact lead-in line for that language, followed by the prompts as plain bullets. No blockquote, no heading, no extra framing, no emoji. Plain text only.

English lead-in:

```
A few things worth a second look:
- How do these CPL estimates compare to benchmarks in my specific vertical?
- Walk me through the reasoning behind the 70/30 split — what assumptions does it rest on?
```

Bengali lead-in (use when the reply is in Bengali):

```
আরেকবার ভেবে দেখার মতো কয়েকটা বিষয়:
- এই খরচের হিসাবটা আমার আসল দোকানের সংখ্যার সাথে কতটা মিলবে?
- ঢাকায় ৯ মাসে খরচ উঠে আসবে — এই হিসাবটা কোন অনুমানের উপর দাঁড়িয়ে আছে?
```

Do not add anything after the nudge — no "let me know if you would like me to dig into any of these." The nudge is the closer.

## Worked examples

### Example 1 — estimate in a business answer

Answer given (in Bengali): ShopExample's unit economics — Tk 71 income per order, Tk 49 contribution per order, Dhaka covers its own costs from month 9.

Spot phase verdict: QUALIFIES — estimates (type 1) and a projection (month 9 breakeven).

Nudge appended:

```
আরেকবার ভেবে দেখার মতো কয়েকটা বিষয়:
- অর্ডার প্রতি ৪৯ টাকা লাভ — এই হিসাবটা কত অর্ডার ধরে করা, আমার এলাকায় কি তত অর্ডার আসবে?
- ঢাকায় ৯ মাসে খরচ উঠে আসবে — এই হিসাবটা কোন অনুমানের উপর দাঁড়িয়ে আছে?
```

### Example 2 — recommendation about a loan

Answer given: advice to submit the SME grant form in Example Person's name because the user has no NID yet, with a warning that the legal responsibility becomes Example Person's.

Spot phase verdict: QUALIFIES — advice in a consequential domain (type 2) resting on an assumption about the bank accepting it.

Nudge appended:

```
আরেকবার ভেবে দেখার মতো কয়েকটা বিষয়:
- ব্যাংক কি অন্যের নামে আবেদন নেবে, যদিও ব্যবসাটা আমার — শাখায় কি এটা যাচাই করা হয়েছে?
- ঋণের দায় অন্যের নামে যাবে — এটা নিয়ে অন্যের সাথে কি কথা হয়েছে?
```

### Example 3 — skipped

Answer given: a Bengali explanation of how the periodic table is organized, for HSC Chemistry revision.

Spot phase verdict: SKIP — purely educational explanation, nothing to act on.

Nudge appended: none. The answer stands alone.

## Rules that never bend

- **Answer first, nudge last.** Never let the nudge replace or delay the answer.
- **At most once per conversation.** A second nudge in the same chat is nagging, not help.
- **At most 3 prompts, each under ~120 characters.** Two is enough when only two items are worth checking.
- **Every prompt points at something concrete** in the answer — a number, a named step, an assumption. A generic prompt ("Can you verify those facts?") is a failed nudge.
- **Plain text only.** No heading, no blockquote, no emoji, no trailing invitation.
- **Never preachy.** The nudge models a habit; it does not lecture about one.
- **Never override the user.** When the user opted out of scaffolding, asked for verification, or handed you the material, the nudge stays off — even when the answer qualifies on its own.

## What this skill is not

- It is not grill-me. Grill-me interrogates a plan BEFORE it is made, with hard questions that change the decision. This skill reflects AFTER a substantive answer, with light questions the user may or may not take up.
- It is not a fact-checker. It does not verify claims itself; it points the user at the claims worth verifying.
- It is not a review skill. When the user asks you to review their material, your answer is the review — do not append a nudge on top of it.
- It does not change the answer. If a claim in the answer is wrong, fix it in the answer; the nudge is for what is uncertain, not what is wrong.
