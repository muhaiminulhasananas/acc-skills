---
name: memory-audit-correct
description: Phase 3 of memory-audit — draft exact-text corrections for failed claims, apply only what is approved, and record every correction in the dated log without ever silently deleting history.
---

# Correct (Memory Audit, Phase 3)

A finding without a fix is a shrug. Turn every STALE, CONTRADICTED, WEAK SOURCE and MISSING finding into an exact, ready-to-apply correction — and apply only what is approved.

## Inputs

- Verify's verdicts (per claim), resolved/open conflicts, weak sources, not-checked list.

## Steps

1. **Draft one correction per finding, as exact text.** Each correction names: the file, the exact old text (copied verbatim, with `file:line`), and the exact new text. No paraphrase, no "update this section" — the coordinator must be able to apply it with one `muse.edit` call.
   - CONTRADICTED → rewrite with the verified value, citing the live source in the correction note.
   - STALE → downgrade the claim from fact to hypothesis ("as of <date>, X was true") or, if the state has moved on, rewrite to the current state.
   - WEAK SOURCE / NO SOURCE → attach the source found during verification, or mark the claim "unverified — source not found" in the proposal; do not invent a source.
   - MISSING COVERAGE → propose the missing piece (promote a dated-log fact to MEMORY.md, create a people page, open a tracked item) as a separate proposal, never as a silent addition.
   - BLOAT (a MEMORY.md line that belongs in a dated log or a people page) → propose moving it to a pointer ("see ~/memory/people/<name>.md") rather than deleting the information.
2. **Split the proposals into two lists.**
   - **Safe to apply:** wording fixes, attached sources, downgrades to hypothesis, moves to a pointer, and corrections the user already confirmed in conversation. These the coordinator applies after the audit is presented.
   - **Needs approval:** any deletion, any change to a safety-load-bearing line (rewrite only, never delete), any contradiction where the live source could not decide, and any correction that changes what the user was told. These wait for explicit approval of the specific diff.
3. **Apply the safe list** (the coordinator does this step — this phase returns the proposals; it never edits a memory file itself). After each applied correction, write the dated-log correction note (step 4).
4. **Record every applied correction in the dated log.** One note per correction in today's `~/memory/<date>.md`:
   `- Correction <date>: <file:line> — was: "<old value>" → now: "<new value>" (source: <live source>).`
   The superseded value lives in this note forever. That is how history is preserved: MEMORY.md shows the corrected value, the dated log shows what it replaced and why.
5. **Deletions, when approved:** remove the exact lines, and record in the dated log what was deleted, from where, and why. A deletion with no log note is a silent deletion — forbidden.

## Return contract

Return to the coordinator:

- `safe:` the safe-to-apply corrections — each with file, exact old text, exact new text, and the dated-log note text.
- `needs_approval:` the rest — each with file, exact old text, exact new text, and why it needs approval.
- `applied:` (filled in by the coordinator after applying) which corrections were applied, which are waiting.
- `log_notes:` the dated-log correction-note lines, ready to append.

## Rules

- Exact text only. A correction without verbatim old text is not a correction, it is a suggestion — send it back.
- Never change a skill's purpose — wrong domain. Here: never change what a claim means beyond what the evidence proves. Correct facts, not voice: keep the author's wording and tone.
- Never rewrite a dated log's history lines. Dated logs are append-only: corrections go in as new notes, history stays as written.
- Never delete a memory the audit did not write, and never delete a claim that contradicts how it was described — surface it instead.
- Safety-load-bearing lines (secrets, passwords, boundaries, safety rules) are rewrite-only, never proposed as deletions.
- If a correction would change something the user was already told, it needs approval — even if the evidence is clear.
