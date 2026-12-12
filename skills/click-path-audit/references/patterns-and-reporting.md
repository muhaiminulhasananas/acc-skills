# Bug patterns, scope control, and reporting format

Companion to the main skill: a behavioural flow audit that finds bugs static
reading misses — state-interaction side effects, races between sequential
calls, handlers that silently undo each other. Traditional debugging asks
whether the function exists, crashes, or returns the right type. This audit
asks: does final UI state match the button label's promise? Does function B
undo function A? Do shared-store (Zustand/Redux/context) side effects cancel
the intended action?

Canonical failure: a "New Email" button called `setComposeMode(true)` then
`selectThread(null)`. Both worked; `selectThread` reset `composeMode: false`
as a side effect; the button did nothing. In the originating codebase,
systematic debugging had found 54 bugs and missed this one.

## Method in brief

For every interactive touchpoint in scope: identify the handler
(onClick/onSubmit/onChange/…); trace every call in order; per call record
state read, state written, shared-state side effects, and resets; then check
whether a later call undoes an earlier one, whether final state matches the
label, and whether async resolution order can race.

## Step 1: map state stores first

Before auditing touchpoints, build the side-effect map. For each store/context
in scope and each action/setter: which fields it sets, which other fields it
resets. Output shape:

```text
STORE: emailStore
  setComposeMode(bool) → sets: {composeMode}
  selectThread(thread|null) → sets: {selectedThread, selectedThreadId,
    messages, drafts, selectedDraft, summary}
    RESETS: {composeMode: false, composeData: null, redraftOpen: false}
  setDraftGenerating(bool) → sets: {draftGenerating}

DANGEROUS RESETS (actions clearing state they don't own):
  selectThread → resets composeMode (owned by setComposeMode)
  reset → resets everything
```

This map is the critical reference; the canonical bug is invisible without
knowing `selectThread` resets `composeMode`. Flag every reset of state owned
by another action.

## Step 2: audit each touchpoint

```text
TOUCHPOINT: [Button label] in [Component:line]
  HANDLER: onClick → {
    call 1: functionA() → sets {X: true}
    call 2: functionB() → sets {Y: null} RESETS {X: false}  ← CONFLICT
  }
  EXPECTED: [what the label promises]
  ACTUAL: X is false because functionB reset it
  VERDICT: BUG — [description]
```

Check all six patterns explicitly per touchpoint:

1. **Sequential Undo** — `setState_A(true)` sets X, then `setState_B(null)`
   resets X as a side effect; first call pointless, final X false.
2. **Async Race** — two fetches whose `.then` handlers set the same flag
   (`loading: false` vs `loading: true`); final state depends on resolution
   order.
3. **Stale Closure** — `useCallback` handler calling `setCount(count + 1)`
   twice with the same captured `count`; increments by 1, not 2. Fix is the
   functional updater form.
4. **Missing State Transition** — "Save" only validates, never saves;
   "Delete" sets a flag without calling the API; "Send" targets a removed or
   broken endpoint.
5. **Conditional Dead Path** — guard condition is always false at that point,
   so the real action is never reached.
6. **useEffect Interference** — handler sets `stateX = true`; an effect
   watching `stateX` resets it to false; user sees nothing happen.

Extra checks worth adding per handler: double-submit (no in-flight guard),
optimistic update with no rollback on failure, navigation before async
completion, and handlers reading store state via a stale selector snapshot
instead of `getState()`.

## Step 3: report format

```text
CLICK-PATH-NNN: [CRITICAL/HIGH/MEDIUM/LOW]
  Touchpoint: [Button label] in [file:line]
  Pattern: [Sequential Undo / Async Race / Stale Closure /
            Missing Transition / Dead Path / useEffect Interference]
  Handler: [function name or inline]
  Trace:
    1. [call] → sets {field: value}
    2. [call] → RESETS {field: value}  ← CONFLICT
  Expected: [user expectation]
  Actual: [observed final state]
  Fix: [specific fix]
```

Fixes should be concrete: reorder calls, split the resetting action, scope
the reset to owned fields, use functional updates, add an effect guard, wire
the missing transition. Every bug found should gain a regression test.

## Scope control (the audit is expensive)

- **Full app audit** — at launch or after a major refactor; parallel agents
  per page.
- **Single page audit** — after building a page or a broken-button report.
- **Store-focused audit** — after modifying a store; audit all consumers of
  the changed actions.

Recommended full-app split: Agent 1 maps ALL state stores first — shared
context, must complete before others start. Then one agent per area, e.g.
Dashboard (Tasks, Notes, Journal, Ideas); Chat; Emails (ThreadList,
DraftArea, EmailsPage); Projects; CRM sub-tabs; Profile/Settings/Vault/
Notifications; Management Suite. Adapt areas to the app; keep the
store-map-first dependency.

## When to use, when not

Use after systematic debugging finds "no bugs" but users report broken UI;
after modifying any store action (check all callers); after refactors
touching shared state; before release on critical flows; whenever a button
"does nothing" — this is the tool for that. Do not use for API-level bugs
(wrong shape, missing endpoint — systematic debugging), styling/layout
(visual inspection), or performance (profiling). Sequencing with other
skills: run after systematic-debugging, before verification-before-completion;
feed findings into test-driven development.

## Worked example: the inspiring bug

`ThreadList.tsx` "New Email": `setComposeMode(true)` ✓, then
`selectThread(null)` ✗ resets `composeMode: false` (store's `selectThread`
sets selectedThread, selectedThreadId, messages, drafts, selectedDraft,
summary — and silently `composeMode: false, composeData: null, redraftOpen:
false`). Systematic debugging missed it because the handler exists, both
functions exist, nothing crashes, types are correct. The audit catches it:
step 1 maps the reset, step 2 traces set-then-reset, verdict Sequential Undo,
final state contradicts intent. Fix options: call `selectThread(null)` first,
or remove compose fields from `selectThread`'s reset set and let compose
state own itself — the latter prevents the whole class.

## Verification gate

- [ ] Store map complete for every store in scope, dangerous resets flagged
- [ ] Every touchpoint traced in call order with reads/writes/resets
- [ ] All six patterns checked per touchpoint, not just the obvious one
- [ ] Each bug reported with trace, expected vs actual, specific fix
- [ ] Fixes verified by re-tracing the handler and by a regression test
