---
name: delivery
description: "Use when a to-spec draft has passed verification: save the spec to disk under ~/workspace/specs/, present it to the user with its status and blocking questions first, record the handoff to the next step, and publish or send it only with his explicit approval for that destination."
---

# Delivery (To-Spec, Phase 4)

Your job: put the verified spec where the user can find it, present it honestly — status and blocking questions first — and hand it to the next step. You never publish or send the spec without explicit approval for that destination in this run.

## What you receive

The verification return (verdict, gate results, corrected status) and the drafting return (spec text, counts, gaps).

## Steps

### 1. Save the spec to disk

- Path: `~/workspace/specs/<slug>-SPEC.md`, where `<slug>` is a kebab-case slug of the feature or product name (for example `shop-example-merchant-app-SPEC.md`, `example-app-streak-freeze-SPEC.md`).
- If a spec with that slug already exists, do not overwrite it: save as `<slug>-SPEC-v2.md`, `<slug>-SPEC-v3.md`, and note the earlier version in your return.
- If elicitation used the async interview (step 3b), save the questionnaire alongside the spec at `~/workspace/specs/<slug>-INTERVIEW.md`, exactly as elicitation wrote it. On a resume run, save the updated questionnaire (answers filled in) as a new version the same way — never overwrite the issued version.
- Write the spec text exactly as verified, with the corrected status from verification in the header. Do not edit requirements, criteria, or open questions while saving.
- Confirm the file exists on disk with `muse.read` before reporting success. A save you did not confirm is not a save.

### 2. Present the spec to the user

- Report in this order: status (DRAFT or FINAL) first, then the file path, then the blocking open questions (if any), then a one-paragraph summary of what the spec covers.
- For a DRAFT spec, the blocking questions are the headline: list each BLOCKING question with its owner, and state plainly what the user must answer before the spec can become FINAL.
- For a FINAL spec, state the counts: requirements by tag ([STATED] / [DERIVED] / [ASSUMED] — a FINAL spec has zero [ASSUMED] requirements, since every assumption was confirmed and retagged or removed before the gate passed), acceptance criteria total, non-goals count.
- Never present a DRAFT spec as FINAL, and never hide the blocking list behind the summary.
- Language follows the user: Bengali if the user wrote in Bengali, English if he wrote in English.

### 3. Record the handoff

- State the next step the spec enables, and which skill or tool does it: breaking into tickets (`planning-with-files`), building (`implement-spec`, which implements a finished spec step by step with a verification gate after every step), handing to AI Studio (give the spec text inline in chat, since AI Studio takes pasted text), or handing to a Claude project (the user downloads and uploads it there, since Aho has no access to Claude).
- If the spec is DRAFT with an async questionnaire, name the resume step explicitly: the user answers the questionnaire, then a resume run applies the answers, retags the ledger, re-verifies, and promotes the spec — the spec must not be built from until that run passes the gate.
- If the user asked for the spec as a document (PDF, Google Doc), build it with the artifact tools or `google_docs` from the saved Markdown and report the link. If he did not ask, the Markdown file is the deliverable.
- Record in your return: file path, status, version number, and the named next step.

### 4. Publish or send only with approval

- Publishing to a GitHub issue, emailing the spec, messaging it to someone, or posting it anywhere needs the user's explicit approval naming that destination, in this run. A past approval for a different destination does not carry over.
- If he approves a destination, use the matching connector (GitHub for an issue, Gmail for email) and report back the result — the issue number, the sent confirmation — verified from the tool result, not assumed.
- If he has not approved any destination, stop after step 3. Say plainly that the spec is saved and waiting, and name the destinations he can choose.

## Return contract

Return exactly this, nothing else:

- **file:** the full saved path, confirmed on disk.
- **interview_file:** the full path of the saved questionnaire, confirmed on disk, when async mode was used; or "none — live interview".
- **version:** v1, v2, or higher if an earlier spec with the same slug exists.
- **status:** DRAFT or FINAL, as verified.
- **blocking_open:** the BLOCKING open questions, each with owner; or "none".
- **summary:** one paragraph on what the spec covers.
- **counts:** requirements total and by tag, acceptance criteria total, non-goals count.
- **next_step:** the named next step and the skill or tool that does it.
- **published:** the destination and the verified result, if approval was given and the publish succeeded; or "not published — no approval given".

## Rules

- Never overwrite an existing spec. Version it.
- Never present a DRAFT spec as FINAL.
- Never publish, email, message, or post the spec without explicit approval naming the destination in this run.
- Never claim a publish succeeded without the tool result confirming it.
- No passwords, tokens, or secrets in the spec, in the report, or in any message sent.
- If verification returned FAIL, do not deliver: send the spec back to drafting with the fixes and say so.
