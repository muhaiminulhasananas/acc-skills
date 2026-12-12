---
name: vue-patterns
description: "Vue 3 patterns with the Composition API: component architecture, reactivity discipline, composables, Pinia state, Vue Router, template and performance practices, testing, and Nuxt SSR specifics. Use when building or reviewing Vue 3, Nuxt, or Pinia code."
---

# Vue 3 Patterns

Vue 3 with `<script setup>` rewards small components, explicit data flow, and logic extracted into composables. The failure modes are equally consistent: reactivity lost by destructuring, state smeared across components, and watchers doing the work computed properties should.

## Project shape

Feature-first layout scales better than type-first:

```text
src/
  features/
    billing/        # components, composables, store, routes for billing
    auth/
  shared/           # truly generic components/composables/utils
  app/              # router, root component, plugins
```

A file used by one feature lives in that feature. Promote to `shared/` on the second real use, not in anticipation.

## Components

Single-file component order: `<script setup>`, `<template>`, `<style scoped>`. Presentational components receive props and emit events; container components fetch and orchestrate. Mixing both in one component is how 800-line SFCs happen.

Props and emits are typed contracts:

```vue
<script setup lang="ts">
const props = withDefaults(defineProps<{ title: string; count?: number }>(), { count: 0 });
const emit = defineEmits<{ select: [id: string] }>();
</script>
```

Props flow down, events flow up. Mutating a prop is a bug even when it "works" — emit an update event or use `defineModel` for two-way binding. Slots for composition; render functions only when templates genuinely can't express it.

## Reactivity discipline

- `ref` for primitives and replaceable values, `reactive` for stable objects. Pick per codebase convention and be consistent; mixing randomly confuses readers about `.value`.
- Destructuring a reactive object or props loses reactivity — use `toRefs`/`toRef`, or (Vue 3.5+) reactive props destructure where the version supports it. Know which version the project runs before using newer APIs (`useTemplateRef`, `onWatcherCleanup`, `useId`, lazy hydration).
- `computed` for derived state, always. A `watch` that sets another ref based on a source is a computed wearing a disguise, with extra failure modes.
- `watch` is for side effects (fetching, logging, DOM). Specify sources explicitly; `watchEffect` only when dependencies are genuinely dynamic. Clean up async effects (abort stale fetches) so slow responses don't overwrite newer ones.

## Composables

Extract reusable logic into `useX` functions that own their state and lifecycle cleanup:

```ts
export function usePagination(total: Ref<number>) {
  const page = ref(1);
  const pageCount = computed(() => Math.max(1, Math.ceil(total.value / 20)));
  watch(total, () => { page.value = 1; });
  return { page, pageCount };
}
```

Rules: call composables at the top level of `setup` (not conditionally), return refs (not unwrapped values) so callers keep reactivity, and clean up listeners/timers in `onUnmounted`/`onScopeDispose`. Composables replace mixins — no implicit merging, no name collisions, explicit inputs and outputs.

## State: Pinia, sparingly

Local state in components, shared state in composables, app-wide state in Pinia. Not everything deserves a store. When it does, setup stores mirror composable style:

```ts
export const useCartStore = defineStore("cart", () => {
  const items = ref<Item[]>([]);
  const total = computed(() => items.value.reduce((s, i) => s + i.price, 0));
  function add(item: Item) { items.value.push(item); }
  return { items, total, add };
});
```

Keep stores domain-shaped (cart, session), not page-shaped. Server state (fetched data, caching, invalidation) belongs in a query library (TanStack Query for Vue) rather than hand-rolled store fetching, once the app has more than a couple of endpoints.

## Router

Lazy-load route components (`component: () => import(...)`), name routes and navigate by name, and treat route params as reactive — a component reused across param changes must watch or key on the param, or it will show stale data. Guards: `beforeEach` for auth, per-route `beforeEnter` for feature-specific checks; return redirect locations rather than calling `next()` in modern style. Scroll behavior and document titles are router concerns; set them centrally.

## Templates and performance

- `v-for` always with a stable `:key` (the item's id, never the index for mutable lists).
- `v-if` for rare toggles (removes from DOM), `v-show` for frequent ones (CSS only).
- Avoid expensive expressions in templates; hoist to computed.
- Big lists: virtualize. Heavy components below the fold: lazy/async components. `v-memo` and `shallowRef` are targeted tools for measured problems, not defaults — profile first with Vue DevTools.

## Testing

Vitest + Vue Test Utils for components (mount with props, assert rendered output and emitted events — behavior, not implementation), Pinia testing utilities for stores, Playwright for critical journeys. Mock at the network boundary, not by stubbing your own composables.

## Nuxt specifics

- Data fetching via `useFetch`/`useAsyncData` so SSR and client hydration agree; plain `$fetch` in setup causes double-fetching or hydration mismatches.
- `runtimeConfig` for environment values: server-only secrets outside `public`, everything in `public` is shipped to the browser.
- Server routes (`server/api/`) for backend-for-frontend logic; auto-imports are convenient but know what's auto-imported before debugging "undefined" that isn't.
- Hydration errors mean server and client rendered different HTML — usually dates, random values, or browser-only APIs during setup. Fix the cause; don't suppress the warning.

## Verification gate

- Type check (`vue-tsc`) and tests pass; build succeeds.
- No reactivity-loss patterns (destructured reactive/props without `toRefs` on older Vue).
- Route param changes, empty/loading/error states exercised.
- Nuxt: production build hydrates without mismatch warnings.

## Pitfalls

- Watchers chaining state updates that computed would derive cleanly.
- A Pinia store for every component's local state.
- Index as `v-for` key on reorderable lists — state attaches to the wrong row.
- Fetching in `onMounted` for SSR pages, guaranteeing a content flash and SEO hole.

## Deep reference

### Reactivity internals that matter

`ref` wraps values (objects become deeply reactive via proxy on access); `reactive` proxies the object itself — reassigning a `reactive` variable loses the connection, which is why `ref` is the safer default for replaceable state. `shallowRef`/`shallowReactive` for large immutable structures (big lists replaced wholesale, chart data) to skip deep proxying. `markRaw` for class instances/third-party objects that must not be proxied (map instances, editors). `toRaw` to escape the proxy for serialization or identity checks — sparingly, it breaks tracking. `triggerRef` after mutating a shallowRef's internals. Effects track during synchronous execution; accessing reactive state inside `setTimeout`/promise callbacks doesn't track — a classic "computed not updating" cause is actually async access in a watcher.

### Computed and watchers in depth

Computed are cached by dependency; a computed that returns a new object/array identity every evaluation can trigger downstream watchers — return stable references where identity matters. Writable computed for two-way derived state (get/set pair) — the clean way to implement `v-model` transformations. `watch` options: `immediate`, `deep` (expensive on big objects — watch a getter returning the specific nested value instead), `flush: "post"` for DOM-dependent effects, `once` (3.4+). Cleanup: `onWatcherCleanup` (3.5+) or the `onCleanup` callback param — abort fetches, clear timers. `watchEffect` tracks automatically; explicit `watch` sources are clearer for anything non-trivial. Stop handles for watchers created outside setup scope.

### Component communication matrix

| Need | Mechanism |
|---|---|
| Parent → child data | props |
| Child → parent event | emits |
| Two-way binding | `defineModel` (3.4+) / `modelValue` + `update:modelValue` |
| Content projection | slots (default, named, scoped) |
| Deep descendant access | `provide`/`inject` with typed `InjectionKey` |
| Imperative child API | template ref + `defineExpose` (use sparingly) |
| Cross-tree/app state | Pinia |
| DOM/event bus needs | usually a sign state belongs in Pinia instead |

`provide/inject` is not reactive by default for primitives — provide a ref/reactive object if descendants must see updates. Fallthrough attributes (`attrs`) land on the root element; `inheritAttrs: false` + `useAttrs()` when wrapping native elements (custom input components) so classes/listeners go to the right node.

### Template patterns

Dynamic components `<component :is>`, async components `defineAsyncComponent` with loading/error components and delay/timeout. `Teleport` for modals/toasts (defer option 3.5+ for target-not-yet-mounted). `KeepAlive` for tab state preservation — with `include`/`max`, and awareness that deactivated components keep watchers/timers alive. `Suspense` for async setup with fallback (experimental status awareness). Transition/TransitionGroup for enter/leave and list animations; FLIP via CSS transitions on keyed items. `v-once`/`v-memo` for static/expensive subtrees with measured justification. Directives: custom `v-focus`, `v-click-outside` — implement cleanup in `unmounted`, SSR-safe (`getSSRProps` where needed).

### Forms

`v-model` modifiers `.lazy`, `.number`, `.trim`. Validation: schema-based (VeeValidate/Zod, FormKit, or hand-rolled composable) — validate on blur + submit, not every keystroke by default; error summary + per-field messages with `aria-describedby`/`aria-invalid`. Controlled vs uncontrolled inputs; file inputs are uncontrolled by nature. Debounce search inputs; abort stale requests. Form state libraries earn their place past ~5 fields with cross-field rules.

### Pinia in depth

Setup stores vs option stores — setup for composition reuse, option for DevTools-familiar structure. `storeToRefs` to destructure state/getters reactively (actions destructure directly). Plugins for persistence (`pinia-plugin-persistedstate`) — persist selectively, version the schema, never persist secrets/tokens in localStorage without a security decision. `$subscribe` for side effects, `$onAction` for logging/analytics hooks. Multiple Pinia instances / SSR: state serialization and hydration via framework integration. Testing: `createTestingPinia` with stubbed actions, or real store with seeded state for integration tests. Hot module replacement: `acceptHMRUpdate` in store files during dev.

### Router in depth

Route records: `path`, `name`, `component(s)` (named views), `children` (nested layouts), `meta` (typed via `declare module "vue-router"` RouteMeta augmentation), `props: true` to pass params as props, `alias`, `redirect`. Guards: global `beforeEach`/`afterEach`, per-route `beforeEnter`, in-component `onBeforeRouteUpdate`/`onBeforeRouteLeave` (unsaved-changes prompts). Return values over `next()`: `return { name: "login", query: { redirect: to.fullPath } }`, `return false` to cancel. Dynamic route addition for permission-based menus (`router.addRoute`) — register before first navigation completes or re-navigate. Scroll behavior with savedPosition for back/forward. Navigation failures are typed (`NavigationFailureType`) — duplicated navigation is not an error to toast. Lazy routes + prefetch on hover for perceived speed; chunk-load errors after deploys need a reload handler (`router.onError` matching chunk load failure → location.reload once).

### Performance in depth

Profile with Vue DevTools performance tab + browser profiler before optimizing. Usual wins: virtualize long lists (`vue-virtual-scroller`/TanStack Virtual), lazy-load routes and heavy components, `shallowRef` for big datasets, avoid deep watchers, keep templates' expressions cheap, split vendor chunks. `v-memo` for list items with stable props. Image/media lazy loading native attributes. Bundle analysis to find the 200kb dependency imported for one function. SSR/SSG for content pages; islands/partial hydration in Nuxt for mostly-static pages.

### Testing in depth

Component tests: mount vs shallowMount (prefer mount with stubs for heavy children), `setProps`, `trigger`, assert emits via `wrapper.emitted()`, slots via mount options, provide/inject via `global.provide`, Pinia via testing plugin, router via memory history with real routes for integration-ish tests. Composable tests: call inside a small harness component or `withSetup` helper when lifecycle hooks are used; plain call when not. E2E: Playwright with role/text locators, network stubbing via route interception, visual regression for design-system components. Coverage scoped to logic (composables/stores/utils) more than templates.

### Nuxt in depth

Directory conventions: `pages/` file routing, `layouts/`, `components/` auto-import (prefix by directory), `composables/` + `utils/` auto-import, `server/api` + `server/routes` + `server/middleware`, `plugins/` (`.client`/`.server` suffixes), `middleware/` route guards (named/global), `modules/` local modules. Data: `useFetch` (SSR-aware, keyed, cached), `useAsyncData` for custom sources, `$fetch` for client actions/mutations; `useState` for SSR-safe shared state (not module-level refs — cross-request leakage on server!). Runtime config: `runtimeConfig` server secrets vs `runtimeConfig.public`; env override via `NUXT_` prefix. Rendering modes per route: `routeRules` for ssr/ssg/swr/isr/prerender mixes. Layers for shared bases across apps. Image/font/script modules for performance defaults. DevTools for inspecting routes/state/payload. Deployment presets (Nitro): node, serverless, edge, static — output differs, test the target preset.

### Vue 3.5+ APIs (check project version first)

Reactive props destructure (stable 3.5), `useTemplateRef`, `onWatcherCleanup`, `useId` (SSR-safe ids), `data-allow-mismatch` for intentional hydration differences, lazy hydration strategies for async components, improved reactivity performance (alien-signals based) in 3.6 line. Using these on older versions fails silently or loudly — verify `vue` version in package.json before reaching for them.

### Anti-pattern catalog

Destructuring reactive/props (pre-3.5) · watch-as-computed · prop mutation · index keys on mutable lists · mega-components · Pinia for local state · fetching in onMounted for SSR pages · module-level state in Nuxt (request leakage) · `v-html` on user content (XSS) · deep watchers on huge objects · event bus instead of state · mixing Options and Composition in one component without reason.
