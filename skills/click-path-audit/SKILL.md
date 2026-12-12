---
name: click-path-audit
description: Trace every interactive element through its full sequence of state changes to find bugs where handlers individually work but cancel each other, race, or leave the UI contradicting its label. Use when users report dead buttons despite clean static debugging, after refactors touching shared state stores, or before release on critical flows.
---

# Click-Path Audit

Static debugging asks: does the handler exist, does it crash, are types right? The bugs that survive it are interaction bugs — each call correct, the *sequence* wrong. This audit traces sequences.

## The canonical failure

A "New Email" button ran `setComposeMode(true)` then `selectThread(null)`. Both functions worked. But `selectThread` reset `composeMode: false` as a side effect, so the button visibly did nothing. No crash, no missing wiring — only a final state contradicting the label. That class of bug is the target.

## Step 1 — Map the stores first

Before auditing any button, build a side-effect map of every state store/context in scope. For each action record fields it sets **and fields it resets**, especially resets of state it doesn't conceptually own:

```text
STORE mailStore
  openCompose()      sets {composeMode:true, composeData}
  selectThread(t)    sets {selectedThread, messages}  RESETS {composeMode:false, composeData:null}
DANGEROUS RESETS: selectThread clears compose state owned by openCompose
```

This map is shared context for the whole audit; in a multi-agent run, one agent produces it before others start.

## Step 2 — Trace each touchpoint in order

For every button, toggle, submit, and change handler in scope:

1. List handler calls **in execution order**, including effects triggered by state changes.
2. For each call, note reads, writes, resets, and async boundaries.
3. Compute the final state. Compare it with what the label promises the user.
4. Check ordering hazards: later calls undoing earlier ones, async completions racing, effects re-firing.

## Bug patterns to check explicitly

- **Sequential undo** — call B resets what call A just set.
- **Async race** — two promises write the same field; winner depends on network timing. Fix with sequencing, cancellation, or a single source of truth.
- **Stale closure** — handler captures an old value; repeated updates collapse into one. Prefer functional updates.
- **Missing transition** — "Save" validates but never persists; "Delete" sets a flag but never calls the API.
- **Dead conditional** — guard state is always false at that point, so the real work never runs.
- **Effect interference** — a `useEffect`/watcher observes the new state and resets it.

## Step 3 — Report with traces

```text
CLICK-001 · HIGH · "New Email" (ThreadList.tsx:88) · Sequential undo
  1. setComposeMode(true)   → composeMode = true
  2. selectThread(null)     → RESETS composeMode = false
  Expected: compose view opens. Actual: nothing visibly happens.
  Fix: select thread first, then open compose — or stop selectThread
       resetting compose state it doesn't own.
```

Severity by user impact: broken primary action = critical/high; wrong-but-recoverable state = medium; cosmetic inconsistency = low. Every finding gets a regression test at the handler/store level before the fix is called done.

## Scoping

This audit is thorough and therefore expensive. Match scope to trigger: single page after a broken-button report; all consumers of a changed store action after store edits; full app (split by page, store map first) before launch or after major shared-state refactors. Skip it for API-shape bugs (use systematic debugging), styling issues (visual inspection), and performance (profiling).

## Verification gate

- [ ] Store map covers every action the audited handlers call
- [ ] Each touchpoint's final state compared against its label promise
- [ ] Async and effect paths traced, not just synchronous calls
- [ ] Fixes verified by re-tracing the sequence and by a failing-then-passing test

## Pitfalls

Auditing handlers without the store map (the bug is invisible); reading code top-to-bottom instead of execution order; ignoring effects/watchers; fixing call order when the real defect is an action resetting foreign state — prefer removing the dangerous reset so future callers are safe too.

## Deep-dive reference

See [`references/patterns-and-reporting.md`](references/patterns-and-reporting.md) for store mapping, six bug patterns, report format, scope/agent split, worked example.
