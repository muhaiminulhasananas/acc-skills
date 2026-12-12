---
name: react-patterns
description: Write and review modern React (18/19) components — pure rendering, hooks discipline, where state belongs, server/client component boundaries, Suspense and error boundaries, form actions, composition patterns, and accessible markup. Use whenever creating or reviewing React components, hooks, or pages.
---

# React Patterns

## Mental model
A component is a function from props + state to UI. Rendering must be pure: no fetching, subscriptions, mutation of outside variables, or writing refs during render. Anything that touches the outside world belongs in an event handler or an effect — and most effects should not exist at all.

## Before adding an effect, ask
1. Is this transforming data for display? Compute during render (memoize only if measurably expensive).
2. Is this responding to a user action? Put it in the handler.
3. Is this syncing with an external system (subscription, DOM API, network)? Then an effect is right — with cleanup, and every reactive value it reads in the dependency list.
State that can be derived from props/state must not be stored and synced; that pattern is the top source of stale-UI bugs.

## Where state belongs
- One component uses it → local state.
- Siblings need it → lift to their nearest common parent.
- Distant tree / many consumers → context, split by update frequency so one change does not re-render everything.
- It belongs in the URL (filters, selected tab, page) → search params, so links and back-button work.
- It comes from a server → a data-fetching cache, not `useState` + effect.

## Server / client boundary (RSC frameworks)
Default to server components; add `"use client"` only where interactivity, browser APIs, or hooks require it, and push that boundary as low in the tree as possible. Pass serializable props across the boundary; pass server-rendered children into client shells instead of converting whole pages. Secrets and data access stay server-side; client components receive only what they display.

## Async UI
Pair `Suspense` fallbacks (shaped like the content, not spinners over blank pages) with error boundaries that offer retry. Place boundaries so one failing widget does not blank the page, and so navigation does not collapse layout.

## Forms
Prefer form actions / `useActionState` for submit-and-validate flows in React 19; keep controlled inputs when the UI must react per keystroke (live formatting, dependent fields). Validate on the server regardless of client checks, return field-level errors, and preserve user input after a failed submit. Disable double-submit while pending, but never disable so long the user is trapped.

## Composition over configuration
Reach for `children` and named slots before adding boolean props; compound components (shared context) for families like Tabs/Accordion; a function-as-child only when the parent truly owns logic the caller must render. Ten optional props usually means the component wants splitting.

## Accessibility is part of the pattern
Semantic elements first (`button`, `nav`, headings in order), labels tied to inputs, focus visible and managed on route/dialog changes, `aria-*` only to fill gaps semantics cannot. A clickable `div` is a bug, not a style choice.

## Pitfalls
- Index as key in reorderable lists; keys must follow identity.
- `useMemo`/`useCallback`/`memo` sprinkled everywhere — measure first; they cost comparison and complexity.
- Effects that set state from props; remount with a `key` or derive instead.
- Context value recreated each render re-rendering all consumers; memoize the value.

## Verification gate
- No effect without an external system to sync; no stored derived state.
- Keyboard-only pass: every action reachable, focus visible, dialogs trap and return focus.
- Loading, error, and empty states each rendered once deliberately.
- React DevTools Profiler (or a render log) confirms no unexpected cascade on the main interaction.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
