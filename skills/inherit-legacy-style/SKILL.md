---
name: inherit-legacy-style
description: Extract a legacy codebase's implicit conventions into enforceable style rules — scanning for real patterns, resolving conflicts with the owner one at a time, and producing golden-file exemplars plus explicit don'ts. Use when onboarding an AI agent (or new developer) onto a hand-written codebase that must not drift.
---

# Inherit Legacy Style

Legacy codebases run on unwritten rules: where state lives, how errors propagate, what a file looks like top to bottom. An AI agent (or a new hire) that ignores them produces code that works but does not belong — and review becomes a style argument on every diff. This skill prevents that drift by scanning the codebase for implicit conventions across four meta-architecture dimensions, resolving conflicts with the operator one at a time, and crystallising the consensus into an enforceable `.ai-style-rules.md` (Golden Files, naming rules, DONTs) plus an optional `CLAUDE.md` hook. It is fully language- and framework-agnostic, and it measures the conventions that actually exist without relitigating the codebase's technology choices.

Activate when the user invokes `/inherit-legacy-style`, mentions onboarding AI onto a hand-written legacy project, worries about AI-generated code "drifting" from existing conventions, or wants to extract and codify the project's implicit coding rules.

**Prerequisites:** Git (recommended; non-Git projects fall back to file timestamps for incremental mode) and read/write access to the project root, where `.ai-style-rules.md` and optionally `CLAUDE.md` are generated.

## Step 0 — Auto-detect mode

Silently check for `.ai-style-rules.md` at the project root:

| File exists? | Mode |
|---|---|
| No | **Branch A — First-time Full-Scan** |
| Yes | **Branch B — Incremental Sniff** |

Announce the mode (and, in Branch A, the scale tier) in one line and proceed — never ask the user to pick the mode.

## Branch A — First-time full scan

### 1. Measure scale, pick a scanning tier

```bash
git ls-files | grep -cE '\.(js|ts|jsx|tsx|vue|py|go|rs|java|kt|rb|php|cs|swift|c|cpp|h)$'
```

| Tier | Source files | Strategy |
|---|---|---|
| Small | ≲ 50 | Full close-read of every source file |
| Medium | 50–500 | Infrastructure layer = full read; business layer = sample 2–3 files per dimension |
| Large | ≳ 500 | Strict sampling + budget cap; `--stat` summary first, then targeted reads |

Do not skip the measurement: sampling a 30-file project "starves" it of signal, and full-scanning a 5,000-file repo blows the budget. For large projects, stratify the sample by directory, age, and churn (`git log --stat` summaries first, then targeted reads of suspect files).

### 2. Scan along four dimensions

Conventions hide in structure more than syntax:

1. **File Anatomy** — in-file declaration order (imports → types → main logic → helpers → export), file-size norms, one-component-per-file or grouped.
2. **State & Control Flow** — naming conventions for async state, pagination, and flags; where state lives (local, store, URL, server cache).
3. **Infrastructure** — where cross-cutting utils live (interceptors, formatters, middleware, shared utilities) and how new code is expected to plug into them.
4. **Error Handling** — try/catch vs global interceptor vs Result return; null-check habits; logging conventions; user-facing error shape.

Count what you find. Evidence ("312 of 340 components fetch via the shared hook; 28 call the API directly") beats impressions, and every eventual rule must be traceable to a count or an owner decision.

### 3. Apply signal-threshold noise reduction

Before interrupting the user, evaluate signal strength:

- **Weak signal → auto-suppress:** minority <5% AND count <10 → majority wins, minority pattern goes to the DONTs so it stops spreading. An 843-vs-8 naming split should auto-resolve without user interruption.
- **Strong signal → grill:** near-even split, or a semantic fork on a core dimension (two error-handling philosophies, two state homes).
- **Small-project exception:** with ≲50 sources, "3 vs 2" is NOT a majority → grill it.

When in doubt about signal strength, lean toward asking. Also watch for the age trap: codifying only the newest files when the bulk of the codebase — and its maintainers' habits — follow the older pattern. Surface that tension to the owner instead of picking silently; that is exactly what option 3 in the grilling protocol is for.

### 4. Resolve conflicts one at a time (Grilling Protocol)

For each strong-signal conflict, present exactly ONE question with four options:

> Evidence: `pathA` uses style X, `pathB` uses style Y
> WARNING: Risk: mixing both fractures the project style
> Choose: `1` follow X  `2` follow Y  `3` this is evolution, update rules  `4` I have a new rule

Include a recommendation with the evidence. Suspend until the user answers, then proceed to the next conflict. Never stack questions — stacked questionnaires get skimmed; single decisions get made.

### 5. Generate `.ai-style-rules.md`

Header carries the date, commit fingerprint, and scale tier. Three mandatory sections:

- **[Golden Files]** — real exemplar paths, each annotated with what it demonstrates ("`src/orders/OrderList.tsx` — canonical list page: hook usage, loading/error states, pagination naming"). Golden files must be real and current.
- **[Naming & State-Control Rules]** — concrete, checkable conventions ("async flags are `isLoading`/`isError`, never `loading`"), each traceable to counted evidence or an owner decision. Fewer, sharper rules win; rules so numerous or vague that none are checkable enforce nothing. Never write aspirational rules ("we use clean architecture") the codebase does not follow — agents then produce code alien to the project.
- **[DONTs]** — anti-patterns present in the codebase that must not propagate, each with the preferred alternative. Weak-signal minorities land here.

Never copy defects from exemplar files: reuse structure, flag bugs. And never judge syntax or tech-stack quality — this skill aligns meta-architecture only; the goal is alignment with this codebase, not migration to a better one.

### 6. Install the persistent hook

Ask the user for enforcement strength (via `AskUserQuestion` where available) — enforcement strength is the user's call; never default to the hard hook unasked:

| Option | Mechanism |
|---|---|
| **1** Soft hook (recommended) | Write `@.ai-style-rules.md` reference into project `CLAUDE.md` |
| **2** Hard hook | Soft hook + `PreToolUse[Write\|Edit\|MultiEdit]` hook in `settings.json` |
| **3** No hook | Keep the rules file; user references it manually |

The soft hook is usually sufficient; mechanical enforcement (hard hook, lint rules, CI checks) only where a rule is unambiguous and the owner wants it.

## Branch B — Incremental sniff

1. Read the existing `.ai-style-rules.md`; if it has a commit fingerprint, run `git diff <last_hash> HEAD --stat` to pinpoint the delta. (No Git: fall back to file timestamps since the rules file's date.)
2. Read recent Git changes (`git log -3 --stat`, then inspect suspect files on demand).
3. For oversized diffs (hundreds of files): `--stat` summary only, plus sample the largest changes.
4. Compare new code against recorded rules; conflicts go through the same one-at-a-time Grilling Protocol. New patterns that look like deliberate evolution are option 3, not violations.
5. Append an evolution log at the end of `.ai-style-rules.md` — never overwrite old rules. Entries are headed `### [YYYY-MM-DD] Style Evolution Log`. The file is not write-once; the evolution log is how it stays trustworthy as conventions change.

## Per-turn enforcement

When `.ai-style-rules.md` is in context (loaded via `CLAUDE.md`), every code-writing task opens with a **compliance declaration** in the reasoning chain, naming the golden file being followed and the DONTs being avoided. It costs a sentence and catches drift before the diff exists. Reviewers, human or agent, check diffs against the rules file, citing rule and exemplar rather than personal taste.

## Output specification

- `.ai-style-rules.md` at project root, with commit fingerprint and scale tier in the header
- Optionally `CLAUDE.md` with an `@.ai-style-rules.md` reference (soft hook), plus a `settings.json` `PreToolUse` hook if the hard hook was chosen
- Evolution logs appended as `### [YYYY-MM-DD] Style Evolution Log` entries

## Examples

1. **First-time onboarding.** User: "Help me onboard AI to this older codebase without changing its style." → Branch A: measure scale → scan four dimensions → grill strong-signal conflicts one at a time → generate `.ai-style-rules.md` → offer hook strength (soft/hard/none).
2. **Incremental update after team changes.** User: "We added a new module; keep existing style rules intact." → Branch B: compare Git deltas to recorded rules → grill any new conflicts → append evolution log without overwriting.
3. **Enforcing DONTs via CLAUDE.md.** User: "Make sure all new code stays consistent with the project's rules." → Soft hook installed, rules auto-loaded every session, every code-writing task opens with a compliance declaration reusing exemplar patterns and avoiding DONTs.

## Anti-patterns

- Skipping the scale measurement — sampling a 30-file project starves it; full-scanning 5,000 files blows up.
- Stacking multiple conflict questions at once — grilling is strictly one-at-a-time.
- Overwriting old rules in incremental mode — always append evolution logs.
- Defaulting to the hard hook without asking — enforcement strength is the user's call.
- Judging syntax or tech-stack quality — meta-architecture alignment only.
- Copying bugs from exemplar files — reuse structure, flag defects.
- Aspirational rules the codebase does not follow.

## Verification gate

- [ ] Mode and scale tier announced in one line before scanning; sampling proportional to size
- [ ] Every rule backed by counted evidence or an owner decision
- [ ] Weak minorities (<5% and <10) auto-suppressed into DONTs; strong splits grilled one at a time
- [ ] Golden files real, current, annotated; DONTs carry preferred alternatives
- [ ] Rules file carries commit fingerprint; incremental runs append, never overwrite
- [ ] Enforcement strength chosen by the owner, not assumed

## Related skills

- `init` — initialize a new CLAUDE.md with codebase documentation
- `code-review` — review diffs for correctness and style issues
- `simplify` — review code for reuse and simplification opportunities
