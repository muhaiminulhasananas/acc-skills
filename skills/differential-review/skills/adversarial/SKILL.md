---
name: adversarial
description: "Use after checklist-analysis in a differential review, only for HIGH or CRITICAL findings: model the attacker, build a concrete step-by-step exploit scenario through a real interface, and rate exploitability."
---

# Adversarial (Differential Review, Phase 4)

Your job: for each HIGH or CRITICAL finding, prove it is exploitable — or kill it. You do no new checklist work and no verdict. You return one exploit scenario per finding, or a written kill with the reason.

## What you receive

The checklist-analysis return: findings with severity, scores, file+line evidence, before/after pairs, and the history facts. Work ONLY on findings scored HIGH or CRITICAL. MEDIUM and LOW findings skip this phase entirely. On the quick tier this phase does not run at all. If there are zero HIGH/CRITICAL findings, return `no adversarial work needed` and stop.

## Steps

### 1. Define the attacker model — per finding

- **WHO:** unauthenticated external user / authenticated regular user / malicious admin or partner / any installed app on the device / compromised backend or dependency. Pick the weakest attacker that can reach the code — the weakest attacker that works is the honest one.
- **ACCESS:** exactly what they have — public API access only, a normal user account, the app installed on the same phone, no credentials at all.
- **INTERFACE:** the exact entry point — function name, endpoint, exported Activity, deep link, Firestore path. Cite file+line. If you cannot name a real interface the attacker reaches, the finding is not exploitable as stated — record that in step 4.

### 2. Build the attack sequence — concrete steps, no generics

```
ENTRY POINT: [exact function / endpoint / component, file:line]
ATTACK SEQUENCE:
  1. [specific call, request, or tap — with parameters or values]
  2. [how this reaches the vulnerable code — the call chain]
  3. [what happens in the vulnerable code — reference the changed lines]
  4. [impact achieved]
PROOF OF ACCESSIBILITY:
  - the function/component is public/exported/unauthenticated because [cite the line]
  - the attacker has the required permission because [cite the line, or "none required"]
```

- ExampleApp example: "Launch the exported `BlockerSettingsActivity` (AndroidManifest.xml:42, `exported=true`), tap Disable — `disableBlocking()` (BlockerManager.kt:87) no longer checks partner approval after this PR, so blocking turns off with no partner email sent."
- A scenario that says "an attacker could exploit this" without the call, the parameters, and the line is not a scenario — rewrite it or kill the finding.

### 3. Rate exploitability — EASY / MEDIUM / HARD, with justification

- **EASY:** public interface, no special privileges, single call, no special state.
- **MEDIUM:** several steps, timing or a specific state, elevated but obtainable privileges.
- **HARD:** admin/owner/partner privileges, rare edge case, significant resources.
- The rating must follow from the scenario, not from gut feel. If the scenario needs a step you cannot show (e.g. the attacker needs the PIN and there is no way to get it), the rating goes up or the finding dies.

### 4. Kill or confirm — the honest gate

- **Confirm** when the scenario reaches the vulnerable code through a real interface and produces a concrete, measurable impact (privilege gained, data exposed, blocking disabled, funds moved — with what, specifically).
- **Kill** when: the entry point is not actually reachable (private, permission-gated, dead code); the removed check is duplicated elsewhere (cite the other location's file+line); the impact needs a precondition the attacker cannot create. A killed finding returns to phase 5 as `killed in adversarial review` with the reason — it is not deleted silently, and it never counts in the severity table.
- Cross-reference the baseline: does the exploit violate a phase-2 invariant? Cite the invariant verbatim when it does — that is the strongest confirmation there is.

### 5. State the concrete impact — measurable, not theoretical

- Exact harm: which account, which data, which control. "Blocking disabled without partner approval" is concrete; "could cause issues" is not a finding and does not leave this phase.
- Never inflate: if the realistic impact is a nuisance (a wrong streak count), say so — the severity score from phase 3 stands, but the scenario must not promise more than it shows.

## Return contract

Return exactly this, nothing else:

- **scenarios[]:** one per confirmed finding, each with `finding_id`, `attacker` (WHO + ACCESS + INTERFACE with file+line), `sequence` (numbered concrete steps with parameters), `proof_of_accessibility` (why the entry point is reachable, with line cites), `exploitability` (EASY/MEDIUM/HARD + one-line justification), `impact` (concrete, measurable), `invariant_violated` (verbatim, or "none").
- **killed[]:** each with `finding_id`, `reason` (one line), and `evidence` (file+line that disproves exploitability, e.g. the duplicate check elsewhere).
- **not_attempted:** HIGH/CRITICAL findings skipped for budget or missing access, each with why.

## Rules

- Only HIGH/CRITICAL findings. Never adversarial-model a MEDIUM finding to inflate it.
- A scenario without a real interface is fiction — kill the finding instead of writing fiction.
- Never write a working exploit, a payload, or a script that attacks a live system. Scenarios describe the path in words and code references; they are not weapons.
- Never test an exploit against the user's live app, backend, or account. Analysis only, no execution against production.
