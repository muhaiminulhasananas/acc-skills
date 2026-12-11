---
name: stop-slop
description: Clean up AI-sounding prose in a draft — cut filler, formulaic structures and vague claims, and score the result. Use whenever the user asks to clean up, tighten, polish or review a draft, message, report, essay, post or document, or when a text you wrote for them reads like generic AI output. Do NOT use on legal or formal text where the user's exact wording matters (contracts, the SME grant form, quoted material), on code or maths, or when the user asked for a specific style or wants the text verbatim.
---

# Stop Slop (Muse)

Remove AI writing patterns from prose — in English and in Bengali. A clean-up pass that scores a draft, cuts what adds nothing, and keeps everything that carries meaning.

Built from the GitHub original (hardikpandya/stop-slop, 18,962 stars): its richer phrase and structure lists live in the cutting agent, its Quick Checks became the verification agent. Better than the original: a scored rubric with a pass/fail line, a Bengali tell-list, a meaning-preservation rule, and a delivery workflow for documents, messages and reports.

## When to use

- The user asks to clean up, tighten, polish, de-AI or review a draft, message, report, essay, post or document.
- A text you wrote for them reads like generic AI output — flat, padded, or full of stock phrases.
- Before sending or publishing anything long that the user will be judged on.

## When NOT to use

- Legal or formal text where the exact wording matters: contracts, the SME grant form, official applications, quoted material. Never "clean" those.
- Code, maths, or tables — this skill is for prose.
- When the user asked for a specific style, tone or phrasing, or wants the text verbatim. Their voice beats the checklist.
- A one-line message or a text that is already tight. Don't manufacture work.

## The loop — one agent per phase

| Phase | Agent | Does |
|---|---|---|
| 1. Score | `skills/scoring/SKILL.md` | Score the draft 0–2 × 5 dimensions, total /10 |
| 2. Cut | `skills/cutting/SKILL.md` | Cut filler, jargon, formulaic structures |
| 2b. Bengali | `skills/bengali-cleanup/SKILL.md` | Bengali tells and structures — Bengali drafts only |
| 3. Verify | `skills/verifying/SKILL.md` | Quick Checks, meaning check, deliver |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the draft + full task context (subagents don't inherit context). Phase 1 first. Phases 2 and 2b run in parallel (2b only when the draft is Bengali; English drafts skip it). Phase 3 last. A subagent's "success" report is never evidence — read the cleaned draft yourself before delivering it.

## Rules that never bend

- **Cut words, not substance.** Never change the meaning, never drop a fact the user stated, never invent a fact while cleaning.
- **Never soften a claim the user made deliberately.** Clean the padding around it, not the claim.
- **Score before you cut, and show the score.** The user should see what was wrong, not just a silently rewritten text.
- **7/10 is done.** A draft that scores 7+ after the pass is finished — do not keep polishing.
- **Keep the user's language.** A Bengali draft stays Bengali; an English draft stays English. Never translate as part of a clean-up.
- **Don't clean text the user didn't ask to clean.** A draft they pasted for a check is fair game; a message they wrote to someone else is not.

## How to deliver

- **Short text:** show the score, then the cleaned version in chat. For anything the user will copy, give the cleaned text inline — never only as a file.
- **Long text:** revise the document through the documents skill / artifact tools — edit the artifact, keep it as the working copy, and report the score and the biggest cuts. Never edit a Google Doc, Sheet or Slides file in place without reading it first; the google-workspace skill governs that.
- **Before/after:** when the changes are large, show 2–3 before/after sentence pairs so the user learns the pattern, then give the full cleaned text.
