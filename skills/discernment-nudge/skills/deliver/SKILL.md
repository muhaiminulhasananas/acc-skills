---
name: discernment-nudge-deliver
description: Use when the frame phase handed you 2-3 prompts and you hold the composed answer — assemble the final reply with the nudge block appended in plain text, and verify the format before it goes out. Do NOT use when the spot phase returned SKIP, and never add anything after the nudge.
---

# Deliver (Discernment Nudge, Phase 3)

Assemble the reply and check the format. The nudge must be easy to skip and impossible to mistake for a warning.

## Inputs

- The composed answer, in full.
- The frame phase's prompts (2–3, in the reply language).
- The language of the reply (for the lead-in line).

## Steps

1. Take the composed answer unchanged.
2. Add one blank line after the answer.
3. Add the exact lead-in line for the reply language.
4. Add the prompts as plain bullets, one per line.
5. Run the format checks below.
6. Fix any failure before returning.
7. Return the complete reply.

## Lead-in lines

English:

```
A few things worth a second look:
```

Bengali (use when the reply is in Bengali):

```
আরেকবার ভেবে দেখার মতো কয়েকটা বিষয়:
```

When the reply is in another language, translate the lead-in line into that language and keep the same plain form.

## Format checks

- **Answer first, nudge last.** The answer stands on its own; removing the nudge block leaves a complete reply.
- **At most 3 prompts.** Two is fine; one is fine when only one item was worth checking.
- **Plain text only.** No heading, no blockquote, no bold, no emoji, no HTML.
- **Nothing after the nudge.** No "let me know if you would like me to dig into any of these", no offer to expand, no sign-off. The nudge is the closer.
- **Each prompt under ~120 characters.** When a prompt runs longer, shorten it or drop it — never let a long prompt through.
- **Lead-in line is exact.** No rewording, no extra words before it.

## Return contract

Return to the coordinator:

- `reply:` the complete reply — answer plus nudge block — ready to send.
- `checks:` pass or fail for each format check above.

## Rules

- Never add content after the nudge. A trailing sentence turns a light suggestion into a request for work.
- Never reformat the nudge as a card, widget, or artifact. Plain text is the format; a heavier format makes a light suggestion feel like a warning.
- When the spot phase returned SKIP, this phase does not run — the coordinator sends the bare answer.
- When a format check fails and cannot be fixed (for example, every prompt is over the character limit), drop the failing prompt and deliver the rest. When no prompt survives, deliver the bare answer.
