---
name: handoff-verify
description: "Use after the file is written, before handing it over — read the written document back and check every identifier against its source, confirm no secret leaked, and confirm it is shorter than the work it summarizes. Do NOT use to write or change the document's substance — that is write and distill."
---

# Verify (Handoff Phase 4)

Read the document back as the next session will read it: cold, trusting, and unable to ask this session anything. Anything wrong here becomes the next session's false premise.

## Steps

1. Read the written file in full from disk. Do not verify from what you remember writing — read the file.
2. Check every identifier against its source: every name, path, ID, number, date, and URL must match the source it came from character-for-character (a tool result, a file, a message). A single wrong path sends the next session to the wrong file. List each identifier you checked; flag any you could not confirm as `[UNCONFIRMED]`.
3. Check for secrets. Grep the file for password/token/PIN/OTP/code/card/ID patterns and for any pasted credential value. A hit means the file is not handed over — the value is removed and the step is recorded as "step happened" only. Report the check as PASS or FAIL, never the value.
4. Check the status claims. For every DONE item, confirm the proof exists (the file is on disk, the validation output is real, the link was returned). For every OPEN item, confirm the next action names a real next step, not a wish. Any DONE item whose proof you cannot find is demoted to OPEN.
5. Check the length. The document must be shorter than the work it summarizes. If it is longer, send it back to distill with the fattest section named. A long handoff is not thorough — it is unedited.
6. Check the boundaries. No durable fact that belongs in MEMORY.md is sitting in the file as if it were news. No tracked commitment is duplicated here instead of pointed at. No artifact is copied in full. Any violation is fixed by replacing the copy with a reference.
7. Return a verdict: HAND OVER or DO NOT HAND OVER, with the file path and the list of checks passed. If DO NOT HAND OVER, say exactly what must be fixed and by which phase.

## Rules that never bend

- Verification reads the file. Verifying from memory is not verification.
- A failed secret check blocks handover unconditionally. There is no "small" secret.
- A DONE without proof is OPEN. Never let the next session start from a false "done".
- If you cannot confirm an identifier, say so in the document as `[UNCONFIRMED]` — do not quietly leave it looking certain.
