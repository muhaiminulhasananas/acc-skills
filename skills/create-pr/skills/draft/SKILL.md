---
name: create-pr-draft
description: "Use after verify passes in a create-pr run: write the conventional PR title and the structured PR body from the prepare inventory and the verify evidence only, with every test claim quoted verbatim and the linked issue copied exactly."
---

# Draft (Create PR, Phase 3)

Your job: write the exact title and body the user will approve. You run no tests and make no create call. Every line you write traces to the prepare return or the verify return.

## What you receive

The prepare return (owner, repo, head, base, change groups, issue) and the verify return (verdict `pass`, verbatim test and build lines, waivers).

## Steps

### 1. Confirm the gate is open

- When the verify verdict is `block`, the run does not produce an openable draft — but it may still produce a **blocked draft**, a review artifact only: head it with the blocking reasons in plain words, leave every unproven checklist box unchecked, write `Tests not run: <reason from verify>` when tests did not run, and return `blocked:` with the reasons. A blocked draft is never openable — the open phase refuses any draft whose `blocked` field is non-empty until verify passes or the user waives each blocker in explicit words. Never present a blocked draft as ready to open.
- When the verify verdict is `pass`, proceed. A waiver recorded in the verify return goes into the body under `## Notes`, quoted verbatim.

### 2. Write the title

- Format: `<type>(<scope>): <imperative summary>` or `<type>: <imperative summary>`.
- `type` is one of `feat`, `fix`, `ref`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `meta`, `license`, `revert`. Take it from the head branch prefix (the part before `/`); `ref` is the type for a behaviour-preserving restructure, not `refactor`.
- Take `scope` from the main area changed, in lowercase kebab-case (for example `blocker`, `streak`, `prayer`).
- Add `!` right after the type or scope — `<type>(<scope>)!:` — only when the change breaks an external contract (API, schema, payload, config, permission, storage, CLI surface). A breaking title always gets an affected-surface and migration note in the body.
- Write the summary in the imperative mood ("Add partner approval", not "Adds" or "Added"), with no trailing period, keeping the whole title at or under 72 characters.
- Never use a vague subject: `update`, `cleanup`, `misc`, `fix stuff`, `address feedback`, or anything that does not say what changed.
- Describe the dominant full-branch change with the narrowest accurate type and scope.
- When the change covers two unrelated behaviours, stop and say so: the change needs two PRs, and one title cannot carry both.

### 3. Decide the body shape first

- Decide the change shape from the prepare inventory before writing anything: small/obvious, feature, bug fix, refactor, contract/breaking change, operational/visual/workflow change, or broad/generated/cross-cutting change.
- Small or obvious change (typo, copy, one-line config, docs): one concise paragraph, no headings, no `## Changes` list, no checklist. The test-evidence line still appears, as one quoted line.
- Feature, bug fix, or refactor: the full template in step 7. For a bug fix, add the root cause when it is known; for a refactor, add the non-obvious approach or the unchanged behaviour when relevant.
- Contract or breaking change: the full template plus an affected-surface section with compatibility and migration guidance, and a compact before/after aid when a direct comparison is the clearest explanation.
- Operational, visual, or workflow change: the full template plus the user/operator effect, measured impact, failure modes, or flow when useful.
- Broad, generated, or cross-cutting change: the full template plus the organizing principle, why the breadth is necessary, and where review should start.
- Use the smallest structure that makes the change easier to review. A section with no verified content is left out, not filled with a guess.

### 4. Write the summary

- Write 1–3 sentences: what changes and why, from the linked issue or the user's words.
- Lead with concrete changed behaviour, affected surfaces, and reviewer impact — implementation detail comes second.
- When the linked issue exists, the first sentence follows the issue's framing. When there is no issue, the summary follows the user's request verbatim.
- Explain motivation, risk, tradeoffs, migration, or review focus only when useful — a sentence when it changes how the reviewer reads the diff, nothing when it is obvious.

### 5. Write the change list

- Write one bullet per change group from prepare, each with its file paths.
- Never add a change the prepare inventory does not list. Never describe a file from `unread_files` as changed in a specific way — list it under `## Notes` as "not reviewed".
- Never narrate every file or paste the diff: one bullet per behaviour change, not per file.

### 6. Write the test evidence

- Quote the exact test command from verify and its verbatim result line.
- Quote the exact build command from verify and its verbatim result line.
- One quoted result line per command, never a pasted log, CI dump, or command transcript.
- When tests did not run, write `Tests not run: <reason from verify>` and leave the checklist box unchecked. Never write a passing test line without the verify quote behind it.

### 7. Write the issue link and checklist

- When the issue exists and the change resolves it, write `Fixes #<number> — <issue title copied exactly>`. When the change only relates to the issue, write `Refs #<number> — <issue title copied exactly>`.
- When the issue is `none`, write no `Fixes`/`Refs` line and note under `## Notes` that no issue is linked.
- Mark each checklist box `[x]` only when the verify return proves it. A box with no proof stays `[ ]`.

### 8. Add a reviewer aid only when it earns its place

- Add an aid only when it saves the reviewer from reconstructing the change; introduce it with one sentence saying what to notice. Omit it when prose is clearer.
- A compact before/after block for a changed contract (API, schema, payload, output shape).
- A small Mermaid diagram for an async flow, queue, or state transition. Keep it simple; omit it when the rendering is uncertain.
- A screenshot or recording note when visual evidence exists.
- A rollout, compatibility, risk, or review-order note when reviewers or adopters need it.

### 9. Assemble the body

Use this template, in this order, with nothing added — for every non-trivial change. A small change uses the one-paragraph shape from step 3 instead.

```markdown
## Summary

<summary>

## Changes

- <change group, with file paths>

## Test evidence

- <test command> — <verbatim result line>
- <build command> — <verbatim result line>

## Linked issue

Fixes #<number> — <issue title>

## Checklist

- [x] Tests and build run, output quoted above
- [x] Diff reviewed file by file
- [x] No secrets, tokens, keys, or credentials in the diff
- [x] Branch name follows `<type>/<short-description>`
- [x] Base branch is correct

## Notes

<waivers quoted verbatim, unread files, or "none">
```

## Return contract

Return exactly this, nothing else:

- **title:** the exact PR title.
- **body:** the exact PR body, in full.
- **blocked:** the blocking reasons from verify, or `none` — a non-empty value means this draft is a review artifact only and the open phase must refuse it.
- **owner:** repo owner.
- **repo:** repo name.
- **head:** head branch name.
- **base:** base branch name.
- **evidence_sources:** the verify result lines quoted, each with the command it came from.

## Rules

- Write only what prepare and verify proved. A sentence with no source behind it is deleted, not softened.
- Never invent a test result, a build result, an issue number, or a change description.
- Never put a token, password, key, or secret value in the title or body.
- Never include customer or organization names, user emails, support ticket contents, secrets, or PII in the title or body.
- Never paste commands, CI logs, validation dumps, commit logs, placeholders, or exhaustive file lists in the body.
- Never write internal process terminology in the body — no mention of phases, agents, prompts, or checklists-as-process. Describe the change, not how the PR was produced.
- The draft is a proposal until the user approves it. Do not describe it as the PR, and do not call the create step from this phase.
