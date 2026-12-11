---
name: identify
description: "Phase 1 of verification-before-completion: list every completion claim about to be made, name the proof command for each, and flag claims with no proof. Use when starting a verification run, before any claim is made."
---

# Identify — Phase 1 of Verification Before Completion

List every completion claim before any of them is made, and name the proof
that would settle each one. A claim with no proof command is not a claim you
get to make — it is an unverified claim, and it must be named as one now,
not discovered later.

## Input

- The task as given, the work done so far, and the exact wording of the
  completion message the worker is about to send (or the claims it implies).
- The main skill's verification checklist per work type.

## Steps

1. **Extract the claims.** Read the work and the draft completion message.
   List every claim of completion, fixing, passing, readiness, or success —
   exact phrases, paraphrases, synonyms, and implications. "Done",
   "fixed", "all tests pass", "ready to submit", "the site is live",
   "the agent finished it", "looks good" all count. So does opening a
   message with satisfaction ("Great!", "Perfect!") — that implies success.
2. **Classify each claim** by work type from the main skill's checklist
   (code–tests, code–build, code–lint, bug fix, regression test, file /
   document, deploy / live site, research claim, live fact, subagent work,
   skill built, requirements, outward action). If a claim fits no row, say
   so — it still needs a proof, and you must invent a concrete one.
3. **Name the proof command for each claim.** A proof command is concrete
   and runnable in this session: the exact test/build/lint command, the
   exact file path to read back, the exact live URL to fetch, the exact
   diff to inspect, the exact validator invocation. "Check it" is not a
   proof command. "Look at the code" is not a proof command.
4. **Flag claims with no proof.** Any claim with no runnable proof command
   goes on the no-proof list. Do not invent a weak proof to save it — a
   weak proof is a failed proof. Also flag claims whose proof cannot run
   right now (tool down, access missing, rate-limited) and name the blocker.
5. **Flag partial proofs.** A proof that covers only part of a claim
   ("the main tests passed", "I checked the first pages") is partial. Note
   exactly which part is uncovered — the uncovered part stays unverified.

## Return schema

```markdown
## Identify — <task>

### Claims (n)
| # | Claim (exact wording) | Work type | Proof command | Status |
|---|---|---|---|---|
| 1 | ... | code–tests | `...` | provable |
| 2 | ... | file / document | `muse.read <path>` | provable |
| 3 | ... | deploy / live site | `browser.open <url>` | blocked: <reason> |

### No proof
- <claim> — no runnable proof exists / proof is <why it fails>

### Partial proofs
- <claim> — proof covers <part>; uncovered: <part>

### Red-flag language in the draft message
- "<quoted wording>" — implies success without evidence
```

## Rules

- Never accept "should", "probably", "seems to" as a claim's proof.
- Never accept a subagent's success report as a proof command — the proof
  is inspecting the diff/files yourself.
- Never accept a previous run as proof — the proof command must be runnable
  fresh, now.
- If the draft message contains no claims at all, say so explicitly and
  return an empty claim list — do not invent claims to fill the table.
- Do not run any proof command in this phase. Identification only.
