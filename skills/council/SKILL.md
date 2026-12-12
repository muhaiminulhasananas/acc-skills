---
name: council
description: Convene structured multi-voice deliberation for ambiguous, high-stakes decisions — independent Skeptic, Pragmatist, and Critic perspectives synthesized into a verdict with dissent preserved. Use for go/no-go calls and trade-offs with no obvious winner.
---

# Council

Some decisions don't need more analysis; they need *disagreement*, structured so it surfaces what one viewpoint — especially the one already anchored in the conversation — would miss. Council convenes independent voices with opposing mandates, then synthesizes without flattening the dissent.

## When to convene

- Multiple credible paths, no obvious winner (monorepo vs. polyrepo, ship vs. hold, build vs. buy).
- Go/no-go calls where optimism is cheap and consequences are real.
- The user asks for second opinions or explicitly wants pushback.
- You notice the conversation has anchored early on one option.

Not for: factual questions (look it up), code review (review the code), implementation planning (plan it), or decisions the user has already made and wants executed. Council advises; it never decides for the user.

## The voices

- **Architect (you, in-context):** frames the question, states your current leaning and why — first, in writing, so later synthesis can't pretend you were neutral.
- **Skeptic:** attacks assumptions. What must be true for this to work? What evidence is missing? What's the base rate for efforts like this?
- **Pragmatist:** attacks cost and timing. What's the cheapest reversible step? What does delay cost? What can be decided later?
- **Critic:** attacks the option itself. Steelman the strongest alternative; find the failure mode nobody wants to name.

Each voice gets the same compact brief and works **independently** — no seeing each other's output first, or anchoring just moves to the first voice. Subagents are ideal; if unavailable, simulate with genuinely separate passes and label them as such (simulated independence is weaker — say so).

## Workflow

1. **Extract the real question.** One sentence, decidable: "Ship the flag-gated rollout Friday, or hold two weeks for the full migration?" If it can't be phrased as a choice, it's not ready for council.
2. **Assemble the brief.** Facts, constraints, options, what's known/unknown, stakes and reversibility. Compact — voices reason worse on bloated briefs, and every included detail should matter.
3. **State the Architect position** before launching voices.
4. **Launch voices in parallel** with their mandates. Require each to end with: recommendation, strongest reason, and what evidence would change their mind.
5. **Synthesize with guardrails:**
   - Report where voices agree, where they genuinely conflict, and which conflicts are factual (resolvable) vs. values (user's call).
   - Don't average into mush. If two voices say ship and one identifies a fatal flaw, the flaw leads the report.
   - Check your own bias: did synthesis conveniently ratify your opening position? If so, re-read the dissent before finalizing.
6. **Present the verdict** (format below) and hand the decision back.

## Output format

```
## Council: [decision]
**Question:** ...
**Verdict:** [recommendation] — confidence [low/med/high], because [one line]
**Where voices agreed:** ...
**Dissent that matters:** [strongest objection, fairly stated]
**What would change this:** [evidence/condition]
**Next step if you agree:** [smallest concrete action]
```

## Multi-round follow-up

If the user pushes back or new facts arrive, reconvene only the voices whose position the new information touches, and show what changed. Don't rerun the full council for a clarification.

Persist the verdict only if the user wants a record (decision log, ADR via `context-and-decisions`); otherwise it lives in the conversation.

## Pitfalls

- **Fake independence:** voices that read each other, or one model role-playing four agreeing personas. Mandates must genuinely conflict.
- **Synthesis as vote-counting:** 3–1 isn't truth; weight by argument quality and evidence.
- **Burying dissent:** a verdict that hides the strongest objection is advocacy, not deliberation.
- **Council as delay:** if the decision is reversible and cheap, the Pragmatist answer — try it — usually wins. Convening council over trivia wastes the user's attention.
- **Deciding for the user:** end with a recommendation and the trade-off, not an announcement.


## Role briefs and prompt shape

| Voice | Lens |
|---|---|
| Architect (in-context) | correctness, maintainability, long-term implications |
| Skeptic | premise challenge, simplification, assumption breaking |
| Pragmatist | shipping speed, user impact, operational reality |
| Critic | edge cases, downside risk, failure modes |

External voices launch as fresh subagents with only the question and the
necessary context — never the full conversation; that isolation is the
anti-anchoring mechanism. Codebase decisions get compact files/snippets/
metrics; strategic ones skip repo material unless it changes the answer. If
the question is vague, ask one clarifying question before convening. The
Architect writes position, three strongest reasons, and the main risk of the
preferred path *before* reading other voices, so synthesis can't just mirror
them. Prompt shape per voice:

```text
You are the [ROLE] on a four-voice decision council.
Question: [decision question]
Context: [only relevant snippets/constraints]
Respond with: 1. Position (1-2 sentences) 2. Reasoning (3 concise bullets)
3. Risk (biggest risk in your recommendation)
4. Surprise (one thing the other voices may miss)
Be direct. No hedging. Under 300 words.
```

Emphases: Skeptic challenges framing and proposes the simplest credible
alternative; Pragmatist optimises speed, simplicity, real-world execution;
Critic surfaces downside risk and failure reasons.

## Synthesis guardrails and verdict shape

The synthesizer is also a participant, so: never dismiss an external view
without saying why; if a voice changed the recommendation, say so
explicitly; always include the strongest dissent even when rejecting it; two
voices aligned against the Architect's opening position is a real signal,
not noise; keep raw positions visible before the verdict. Compact,
phone-scannable output:

```markdown
## Council: [decision title]
**Architect:** [position] — [one line why]
**Skeptic:** [position] — [one line why]
**Pragmatist:** [position] — [one line why]
**Critic:** [position] — [one line why]
### Verdict
- **Consensus:** [where they align]
- **Strongest dissent:** [most important disagreement]
- **Premise check:** [did the Skeptic challenge the question itself?]
- **Recommendation:** [synthesized path]
```

## Routing, persistence, follow-up

Not council work: verifying correctness (`santa-method`), breaking a feature
into steps (`planner`), system architecture (`architect`), bug/security
review (`code-reviewer`/`santa-method`), factual questions (answer), obvious
execution (do it). Council is for ambiguity — monorepo vs polyrepo, ship vs
hold for polish, flag vs full rollout, simplify vs strategic breadth — and
for explicit requests for dissent/second opinions. Persistence: never write
ad-hoc notes to shadow paths such as `~/.claude/notes`; if the council
materially changes the recommendation, store the lesson via `knowledge-ops`,
session memory (`/save-session`), or the active GitHub/Linear issue — only
when it changes something real. Related: `search-first` to gather references
beforehand, `architecture-decision-records` when the outcome becomes
long-lived policy. Default one round; a follow-up round keeps the question
focused, includes the prior verdict only if necessary, and keeps the Skeptic
as clean as possible to preserve anti-anchoring value. Worked shape — "ship
alpha now or hold for the control-plane UI?": Architect defends structural
integrity, Skeptic asks whether UI is truly the gate, Pragmatist asks what
ships now without harming trust, Critic counts support burden and rollout
confusion. The value is legible disagreement, not unanimity.
