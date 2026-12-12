---
name: council-multi-model
description: Add one external-model critique after a council deliberation draft exists — consent-gated, minimum-context, honestly labeled cross- vs same-provider, and reported as absent if unavailable. Use for high-consequence decisions where an independent model should try to break the synthesis.
---

# Council + External Model Critique

An extension to `council`, not a replacement: the council deliberates first and produces a synthesis draft with its disagreements intact. Then — optionally, with consent — one external model is invited to attack that draft. The value is a genuinely different failure profile trying to break the reasoning, not another vote.

## Preconditions (all must hold)

- A council draft exists: raw positions plus synthesis, dissent included.
- The decision is consequential enough to justify the extra step (irreversible, expensive, or reputationally loaded).
- The user consents to sending the review packet to the external provider (see below).
- An external model/CLI/API is actually available and authenticated.

If any fails, present the council result alone and note the external critique was skipped and why. Never fabricate or simulate the external voice and label it external.

## Workflow

### 1. Finish the council draft first

No peeking: the external model reviews a completed synthesis, it doesn't join deliberation. This keeps the council honest (it can't defer hard calls to the outsider) and gives the critic a concrete artifact to attack.

### 2. Build the minimum review packet

Include only what critique requires:

- The decision question and options.
- The synthesis draft and the strongest dissent.
- Key facts/constraints the reasoning depends on.

Exclude: credentials, personal data, unrelated project detail, full transcripts, proprietary material the decision doesn't hinge on. Redact identifiers that don't affect the logic. If the packet can't be made safe without gutting it, don't send it — say so.

### 3. Ask for transfer consent

Tell the user exactly what will be sent, to which provider/model, and why. Consent covers this packet and this decision, not a standing permission to ship future drafts. A previous yes doesn't carry over.

### 4. Run the bounded critique

Invoke the external model in a constrained way:

- **Prompt for attack, not agreement:** "Try to break this synthesis. Identify the weakest assumption, the strongest case for the rejected option, and any factual or logical error. If it survives, say what convinced you."
- **Tool-less and read-only** where the adapter allows: the critic needs the packet, not filesystem or network access.
- **Bounded:** timeout, output size cap, single pass. No multi-round debate — one critique, presented whole.
- **Honest labeling:** if the external model is from the same provider family as the council's, label it "same-provider external critique" — still useful, but not independent in the way cross-provider is.

### 5. Present without hiding disagreement

```
## Council with external critique: [decision]
**Council synthesis:** ...
**Dissent within council:** ...
**External critique ([cross-provider | same-provider | absent — reason]):** ...
**Where the critique lands / doesn't:** [your assessment, briefly]
**Over to you:** [the actual choice and its trade-off]
```

Assess the critique rather than merely relaying it: which points are valid, which rest on missing context, whether the verdict changes. If it changes your recommendation, say so plainly.

## Persistence

Save the packet, critique, and final decision only where the user keeps decision records, and only with their agreement — the packet may contain sensitive reasoning even after redaction.

## Pitfalls

- **Consent by assumption.** Sending internal deliberation to a third-party provider without explicit, per-instance consent is a data-governance failure, however good the critique.
- **Packet bloat.** Whole transcripts and codebases leak context and dilute the critique. Minimum viable packet, always.
- **Authority laundering.** "The other model agrees" is not evidence; agreement from a model given your framing is weak signal. Disagreement with reasons is the valuable output.
- **Simulated externality.** Role-playing an external critic in-context and presenting it as independent review is dishonest. Absent means absent.
- **Endless escalation.** One external pass. If two models disagree, the user decides — a third model is not a tiebreaker oracle.

## References and adapter
- `references/protocol.md` — activation, labelling, packet, consent, adapter bounds, presentation, persistence.
- `scripts/review-with-codex.js` — bounded adapter: consent flag, host-provider label, 64 KiB cap, pinned CLI version, temp-dir isolation, absent-on-failure.
