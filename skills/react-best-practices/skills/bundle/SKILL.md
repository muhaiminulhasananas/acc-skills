---
name: react-best-practices-bundle
description: Phase 2 of react-best-practices — shrink the JavaScript bundle: barrel imports, statically analyzable paths, dynamic imports for heavy components, deferred third-party scripts, conditional loading, and intent-based preloading. Use when the first load is heavy or a route ships code its users never run.
---

# Bundle (React Best Practices, Phase 2)

Bundle size decides Time to Interactive and Largest Contentful Paint: code shipped on first load is code every user pays for. Check imports and loading patterns in the file list for the six checks below.

## Checks

### 1. `bundle-barrel-imports` — P0

- **Check:** an import from a barrel file (`index.ts` re-exporting a whole directory, a library root import that pulls in everything) when only one or two members are used.
- **Fix:** import the member's module directly.
```tsx
// Before
import { Button } from '@/components'
// After
import { Button } from '@/components/Button'
```
- **Do not flag** when the barrel is small, tree-shakeable, and the bundler can prove it — say why in one line if you checked and cleared it.

### 2. `bundle-analyzable-paths` — P1

- **Check:** a dynamic `import()` or file-system read whose path is built from a variable (`import(PAGE_MODULES[pageName])`, template-string paths), forcing the bundler to include a broad set of possible files.
- **Fix:** an explicit map of lazy import functions so the reachable set stays narrow.
```tsx
// Before
const Page = await import(PAGE_MODULES[pageName])
// After
const PAGE_MODULES = {
  home: () => import('./pages/home'),
  settings: () => import('./pages/settings'),
} as const
const Page = await PAGE_MODULES[pageName]()
```

### 3. `bundle-dynamic-imports` — P0

- **Check:** a heavy component (charts, editors, maps, rich text) statically imported but rendered only on one route, tab, or interaction.
- **Fix:** `next/dynamic` (Next.js) or `React.lazy` + `<Suspense>` (plain React).
```tsx
// Before
import Chart from './Chart'
// After
import dynamic from 'next/dynamic'
const Chart = dynamic(() => import('./Chart'), { ssr: false })
```
- **Do not flag** components rendered on first paint — deferring those hurts, it doesn't help.

### 4. `bundle-defer-third-party` — P1

- **Check:** analytics, logging, chat widgets, or other third-party scripts loaded synchronously before or during hydration.
- **Fix:** load after hydration (`next/script` with `strategy="afterInteractive"` or `lazyOnload`, or a dynamic import in an effect). Never block first paint on a tracker.

### 5. `bundle-conditional` — P1

- **Check:** a module imported at the top of a file but used only when a feature is activated (a flag, a user action, an admin-only panel).
- **Fix:** move the import behind the condition with a dynamic `import()`.

### 6. `bundle-preload` — P2

- **Check:** a heavy chunk the user will almost certainly need next (an editor behind a button, a modal) with no preload on the intent signal.
- **Fix:** preload on hover/focus.
```tsx
const preload = () => { void import('./monaco-editor') }
<button onMouseEnter={preload} onFocus={preload} onClick={openEditor}>Open Editor</button>
```
- **Do not flag** as a defect on its own — this is a follow-up improvement, P2, only worth naming when the chunk is large and the intent signal is clear.

## Version gates

- `next/dynamic` and `next/script` are Next.js-only. On a Vite/SPA project, use `React.lazy` + `<Suspense>` and a dynamic `import()` in an effect instead, and say so in the finding.
- `ssr: false` in `next/dynamic` is only valid in Client Components — flag it if the file is a Server Component.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P0/P1/P2), one line on what's wrong, incorrect → correct code. Add a **verify by** line to every P0: `next build` and compare the route's First Load JS, or `npx @next/bundle-analyzer` — bundle claims are estimates until the user runs one of those. If a file has no bundle issue, say so in one line.
