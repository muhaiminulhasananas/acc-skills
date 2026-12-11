---
name: verification-before-completion
description: "Use when about to claim work is complete, fixed, or passing — re-run the checks and confirm the output before reporting completion, committing, deploying, delivering a file, or reporting a subagent's work. Do NOT skip it because a previous run passed, because the code 'should' work, or because an agent reported success. Never use it to support claiming something that was not run or seen."
---

# Verification Before Completion (Muse)

Verify before claiming done — evidence before claims, always. This is the
standalone Muse-native version of obra/superpowers'
`verification-before-completion`, rebuilt on Muse's real tools and on the
user's real work: the ExampleApp habit of delivering an APK only after
verifying it byte-for-byte, the SME grant form checked page by page before it
was emailed, a skill delivered only when `quick_validate.py` says
"Skill is valid!". The original is a single flat list of rules for Claude
Code; this version adds what it lacks: a deterministic per-work-type
checklist, a fixed 3-phase run with structured returns, a completion report
that separates verified claims from unverified ones, and Muse-specific
proof commands.

**Violating the letter of this rule is violating the spirit of this rule.**

## The iron law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification in this session, you cannot claim it
passes. A previous run, a subagent's report, and your confidence are not
evidence. Fresh means: run again now, in this session, on the current state
of the work — not earlier today, not on the previous version.

## When to use

- About to claim any work is complete, fixed, or passing.
- About to commit, push, create a PR, deploy, or deliver a file.
- About to report a subagent's work as done.
- About to express satisfaction ("Done!", "Perfect!", "All good!") about work.
- About to move to the next task on the strength of this one being finished.

## When NOT to use

- A one-line question answered directly from knowledge — there is no work
  state to verify. (Still never present a guess as a checked fact.)
- A quick web lookup — that is a single fact, not a completion claim.
  State the source and when it was checked instead.

## The gate — 5 steps, no skipping

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What claim am I about to make, and what proof would settle it?
2. RUN:      Execute the FULL verification, fresh and complete.
3. READ:     The FULL output — exit code, failure count, every line that matters.
4. VERIFY:   Does the output confirm the claim?
             - If NO: state the actual status, with evidence.
             - If YES: state the claim WITH the evidence.
5. ONLY THEN: Make the claim.
```

Skip any step = lying, not verifying.

## Verification checklist per work type

Pick the row for the work you did. Every item in the row is mandatory; a
row with one unchecked item is unverified. "Not sufficient" is never a
substitute for the "Requires" column.

| Work type | Claim | Requires (fresh, this session) | Not sufficient |
|---|---|---|---|
| Code — tests | Tests pass | Test command run to completion; output shows 0 failures; quote the pass count and exit code | Previous run, "should pass", partial suite |
| Code — build | Build succeeds | Build command exit 0, full output read | Linter passing, logs "look good" |
| Code — lint | Linter clean | Linter output: 0 errors, 0 warnings that matter | Partial check, extrapolation |
| Code — bug fix | Bug fixed | Original symptom reproduced first, then the same reproduction now passes | Code changed, assumed fixed |
| Code — regression test | Regression test works | Red–green cycle: test fails with the fix reverted, passes with it restored | Test passes once |
| File / document | File ready to deliver | Read the delivered file back with `muse.read` (or rendered pages for a PDF); check every page/section the task touched | Build succeeded, file exists, size looks right |
| Deploy / live site | Site is live | Fetch the live URL (`browser.open` or `curl` via `muse.exec`); confirm the expected content/status is actually served | Deploy command exited 0, local preview worked |
| Research claim | Finding is true | 2+ independent sources read in full; primary source preferred; quote or cite each | One source, a search snippet, "widely known" |
| Live fact (price, stock, availability, schedule) | It is current | Live source checked for it, with the check time stated | Search snippet, yesterday's check |
| Subagent work | Agent completed the task | The files/diff on disk inspected yourself; the agent's own checks re-run where they matter | Agent reports "success" |
| Skill built | Skill valid | `quick_validate.py` output: "Skill is valid!" | Files exist, frontmatter looks right |
| Requirements | Requirements met | Line-by-line checklist against the spec, each item checked | Tests passing |
| Outward action (email/message/post/send) | It was sent correctly | Approval obtained first; then the sent record / confirmation read back | Drafted, "ready to send" |

## Never claim what wasn't run or seen

- Never write "tests pass" without the test output in front of you.
- Never write "the file is correct" without reading the file back.
- Never write "the site is live" without fetching the live URL.
- Never write "the agent finished it" without inspecting the diff.
- Never write "verified" for a claim whose proof command you did not run.
- If a check cannot run (tool down, access missing, rate-limited), the claim
  is UNVERIFIED — say so and say what is blocking it. A blocked check is
  never a passed check.

## Red flags — stop

- Using "should", "probably", "seems to", "looks like", "I think it's done".
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!").
- About to commit, push, deploy, deliver, or report completion without
  verification.
- Trusting an agent's success report.
- Relying on partial verification ("the main part passed").
- Thinking "this once is fine".
- Tired and wanting the work over.
- **ANY wording implying success without having run verification.**

## Rationalization prevention

| Excuse | Reality |
|---|---|
| "Should work now" | RUN the verification |
| "I'm confident" | Confidence ≠ evidence |
| "This once is fine" | No exceptions |
| "Linter passed" | Linter ≠ compiler, linter ≠ tests |
| "Agent said success" | Verify independently — read the diff |
| "I'm tired" | Exhaustion ≠ excuse |
| "Partial check is enough" | Partial proves nothing |
| "Different words, so the rule doesn't apply" | Spirit over letter |
| "It passed yesterday" | Yesterday ≠ now; re-run it |
| "The file exists" | Existence ≠ correctness; read it back |

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Phases run in order;
a phase's "success" report is never evidence on its own — verify the files
and claims on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Identify | `skills/identify/SKILL.md` | List every completion claim about to be made; for each, name the proof command and the work-type row; flag claims with no proof |
| 2. Run + verify | `skills/run-verify/SKILL.md` | Run every proof command fresh and complete; read full output; adjudicate each claim VERIFIED / FAILED / UNVERIFIED |
| 3. Report | `skills/report/SKILL.md` | Write the completion report: verified claims with evidence, failed/unverified claims with actual status, red-flag language scan, what was not checked |

Do not run the phases in one agent — the identify agent's job is to catch
claims the worker forgot, and the report agent's job is to catch language
the worker used that implies success without evidence. Separation is the
check.

## Completion report format

Every completion report uses this exact shape. Nothing else is a
verification-backed completion claim.

```
## Completion report — <task>

### Verified
- <claim> — <proof command> → <output quoted: exit code, counts> ✓

### Failed
- <claim> — <proof command> → <actual output> ✗ — <actual status>

### Unverified (do NOT claim these)
- <claim> — <why it could not be verified / what is blocking it>

### Not checked
- <anything in scope that no proof command covered>
```

Rules for the report:
- A claim appears in **Verified** only with its proof output quoted.
- A claim that failed verification appears in **Failed** with its actual
  status — never softened, never omitted.
- A claim that could not be checked appears in **Unverified** — and is not
  claimed anywhere else in the message.
- If **Failed** or **Unverified** is non-empty, the message must not open
  with satisfaction ("Done!", "All good!"). Lead with the actual status.

## Worked examples

**Example 1 — ExampleApp APK delivery.** The build finished and the APK
exists. Identify: claims are "build succeeds" and "APK is the right file".
Proof: run the build command (exit 0) and verify the APK byte-for-byte
(hash/size against the built artifact, install or inspect it). The report
quotes the build exit code and the APK hash. "APK delivered" is claimed
only after both lines are in the Verified section. File-exists alone would
have left the claim Unverified.

**Example 2 — SME grant form before emailing.** The filled form is ready.
Identify: claim is "form is correct and ready to submit". Proof: read the
delivered PDF back page by page against the plan (applicant name, rollout
sequence, bank-use box, email). The report lists each checked page. A page
never read back stays in Unverified, and the email is not sent until it
moves to Verified.

**Example 3 — subagent built a skill.** The subagent reports "skill done,
validated 10/10". Identify: claims are "skill valid" and "audit 10/10".
Proof: run `quick_validate.py` yourself on the skill directory and read
the sub-skill files on disk. The agent's report is not evidence. Only your
own validator output puts "Skill is valid!" in the Verified section.

## Rules that never bend

- Evidence before claims, always — in exact phrases, paraphrases,
  synonyms, and implications.
- A subagent's success report is never evidence. Verify the files on disk.
- A blocked check is UNVERIFIED, never passed. Say what is blocking it.
- No passwords, tokens, or secrets in verification output, chat, or skill
  files, ever. If a proof command prints a secret, quote only the
  exit code and counts, never the secret itself.
- Approval before any outward action (email, message, post, send,
  purchase, deploy that costs money). Verification does not replace approval.
- In Bengali for study/exam work (HSC Chemistry packs, Bengali delivery);
  the completion report format stays the same, in Bengali.

## Tool map (Muse)

- `muse.exec` — run test/build/lint commands fresh; `curl` a live URL;
  compute a file hash for byte-for-byte checks.
- `muse.read` — read a delivered file back; read a diff; read validator
  output files.
- `browser.open` — fetch a live deployed URL; fetch a cited source page.
- `browser.search` — discovery only; a snippet is never verification.
- `subagent.spawn` — one agent per phase (identify, run-verify, report).
- `muse.skill_search` — confirm a skill is discoverable after building it.
- `~/.claude/skills/skill-creator/scripts/quick_validate.py` —
  the proof command for "skill valid".
