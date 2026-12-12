# Performance and Navigation (swiftui-patterns reference)

## Invalidation debugging
Symptoms: whole screen re-renders on a keystroke, list scroll hitches,
animations restart. Method: identify which properties each view reads;
narrow row inputs to values; split the view so the frequently-changing
state (search text, timer, scroll offset) is read by the smallest subtree.
With `@Observable`, reads are tracked per property — but only properties
actually accessed in `body` count; passing the whole model to a row and
reading one field still subscribes to that field only, yet the row's
identity/inputs churn if the model instance changes. Value inputs remain
the cleanest contract.

## List performance checklist
- `List` (reuse) or `LazyVStack` for large collections; never eager stacks
  over hundreds of rows.
- Stable `Identifiable` IDs from the data, never indices in editable lists.
- Row body: no formatter allocation (shared statics), no sorting/filtering
  (model precomputes), no synchronous image decode (downsample + cache).
- Offscreen effects per row (shadow/blur/mask) minimized; test scroll on
  oldest supported device, release build, with Instruments hitches template.
- `Equatable` rows only after profiling shows body cost dominates.

## Navigation patterns beyond basics
- Deep links: parse URL to `[Route]`, assign path; test cold-start and
  warm-start links, including invalid IDs (graceful not-found view).
- Per-tab stacks: each tab owns router + path; reselection pops to root
  where platform convention expects it.
- Sheets: `.sheet(item:)` with identifiable payload; detents and
  interactive-dismiss control where forms hold unsaved state; confirmation
  dialog for destructive actions.
- Programmatic dismissal and pop-to-specific-route via path manipulation,
  not boolean flags scattered through children.
- State restoration: persist path (Codable routes) for scene restoration
  where the app promises it; version the persisted form.

## Environment and dependency injection
`.environment(model)` for observable services; `@Environment(Type.self)`
consumption; custom `EnvironmentKey` for values (theme, feature flags).
Preview and test injection use the same path with fakes. Missing
environment object crashes at runtime — inject at the root and preview
every screen to catch omissions early.

## ViewModifier and styling system
Reusable modifiers (card, chip, primary button) with `View` extensions;
design tokens (spacing, radius, color) as constants, not magic numbers per
view; dark mode and increased-contrast variants checked in previews.

## Accessibility specifics
Labels for icon buttons, hints where outcome is non-obvious, combined row
elements with meaningful summaries, Dynamic Type to accessibility sizes
without clipping (layout adapts: stack instead of squeeze), contrast ratios,
44pt targets, Reduce Motion respected for decorative animation, VoiceOver
rotor order sane. Audit with Accessibility Inspector plus a real VoiceOver pass.

## Preview matrix per screen
Empty, loading, loaded (typical), loaded (extreme: long text, many items),
error, dark mode, largest Dynamic Type. `#Preview` with fake repositories
and fixed data; preview-only code stays out of release paths.

## Migration verification
After ObservableObject → @Observable migration: grep for `@Published`,
`@StateObject`, `@ObservedObject`, `@EnvironmentObject` remnants; run UI
tests; scroll-profile the heaviest list; confirm views update when only
the property they read changes (the new granularity can expose missing reads
that whole-object invalidation used to mask).
