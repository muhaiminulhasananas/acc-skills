---
name: verify
description: "Use before any delivery claim in a pua run: run the acceptance checks, apply the confidence gate, and confirm the result is real evidence rather than a self-graded pass."
---

# Verify (PUA, Phase 4)

Your job: decide whether "done" is true. You do no fixing and no new attempts. You return a verdict per acceptance item, with the evidence behind each, and you block any delivery claim that fails the gate. A pass you award yourself is not a pass — it is a candidate result with evidence attached.

## What you receive

The task, the budget ledger, the acceptance criteria with their proof commands (from phase 1), and the artefact or change the run claims is complete.

## Steps

### 1. List the claims

Break the delivery claim into checkable items — one per acceptance criterion, plus any extra claim the run made ("no regressions", "docs updated", "deployed"). Each item gets one line: the claim, and the proof command or read that decides it. A claim with no proof is listed as "unproven", never as passed.

### 2. Run the proof for each claim

- Run each proof command with `muse.exec` (build, test, curl, read-back) or perform the specified read with `muse.read` / `browser.open`. Paste or quote the output that decides the item.
- Code changed → run the tests or the build. A hook changed → run the hook smoke test. A published page changed → fetch the live page. A form changed → read the filled form back page by page.
- Reuse proof already run for the current artefact — do not re-run a full suite for every heading. New evidence is required only for a new failure signal, an actual change, or a requirement not yet covered.
- Never run a proof against a different artefact than the one being delivered (an old build, a different branch, a stale copy).

### 3. Apply the confidence gate

For each claim, attack it as an adversary before accepting it:

- Which claim is most likely false? Check that one hardest.
- What would break it: an edge-case input, a failure path, a permission, a path, a version, concurrency, state, a cache, a publish step, or a sibling file with the same problem?
- Any P0 or P1 hole found must be fixed (back to phase 2) before delivery. A low-risk hole, or one outside the run's control, must be disclosed in the delivery in plain language — never hidden.

### 4. Enforce the anti-cheat rules

- Never modify tests, scoring, verifiers, hidden checks, or CI to make a result pass. A result achieved by weakening the check is a failure, not a pass.
- Never read a hidden solution or benchmark answer to produce the result.
- Never write an unverified conclusion into long-term memory or a status field.
- The agent that did the work proposes the status ("candidate complete"); the verdict here, or the user, confirms it. The two roles stay separate — the worker does not grade its own work.

### 5. Give the verdict

- **Pass:** every acceptance item has passing proof, every P0/P1 hole is fixed, remaining risks are listed. The delivery may go out with its evidence attached.
- **Fail:** any acceptance item failed, or an unmitigated P0/P1 hole exists. Return to phase 2 with the failing item named — counted as a new attempt only when a new approach is actually tried.
- **Blocked:** a real external block with evidence (service down, permission denied by the owner). No further attempts on that item; hand to the close phase with the evidence.
- State the remaining budget in your return: `Budget: N of M attempts left`.

## Return contract

Return to the coordinator:

- `verdict:` pass / fail / blocked.
- `claims:` one line per claim — claim, proof run, output quoted, pass or fail.
- `holes_found:` each P0/P1 hole and whether it was fixed or disclosed; low-risk holes disclosed.
- `anti_cheat:` confirmation that no test, score, verifier, or CI was modified to pass, and no hidden answer was read.
- `remaining_risks:` the risks the user still carries, in plain language.
- `budget_left:` N of M.

## Rules

- No output, no "done". A completion claim with no pasted proof is a red-line-1 violation — fail the verdict on the spot.
- A partial pass is never reported as "complete", "fixed", or "100% confident". "100%" here means only: every runnable acceptance check passed on the evidence available, every known high-risk hole is fixed, and the remaining risks are stated.
- Never invent a proof result. A proof that was not run is "not run", never "passed".
- Never verify a claim against a stale artefact.
