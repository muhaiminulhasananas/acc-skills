---
name: swiftui-patterns
description: Build and review SwiftUI interfaces with correct state ownership (@State, @Binding, @Observable, @Bindable, @Environment), view composition that limits invalidation, type-safe NavigationStack routing, list and rendering performance, previews with fakes, and accessibility. Use when building SwiftUI views, structuring view models, fixing re-render or navigation problems, or modernizing ObservableObject-era code.
---

# SwiftUI Patterns

SwiftUI bugs are usually ownership bugs: state stored in the wrong place,
views invalidated by data they do not read, navigation modeled as booleans.
Get ownership right and most performance and correctness problems disappear
before optimization begins.

## State ownership decision table

| Situation | Tool | Why |
| --- | --- | --- |
| View-local value (toggle, text field, sheet flag) | `@State` | Owned by the view, survives re-renders, dies with it |
| Child edits parent's value | `@Binding` | Two-way reference; child owns nothing |
| Reference model owned by this view | `@State` holding an `@Observable` class | View creates it once; observation tracks per-property reads |
| Model passed in, read-only use | plain property of `@Observable` type | No wrapper needed; reads are tracked |
| Child binds into a model's property | `@Bindable` | Derives bindings from an observable object |
| App-wide service (auth, router, theme) | `@Environment(Type.self)` + `.environment(...)` | Injected once, consumed anywhere below |
| Derived value | computed property | Never store what you can compute; stored copies drift |

Rules that prevent most pain:

- The view that creates a model owns it with `@State`; children receive it.
  Creating a view model inside a child that does not own the data resets it
  on re-render and splits the truth.
- `@Observable` tracks which properties each view actually reads, so a change
  re-renders only readers. Legacy `ObservableObject`/`@Published` invalidates
  every observer on any change — migrate new code, and migrate old code when
  touched. `@StateObject`/`@ObservedObject`/`@EnvironmentObject` are the
  legacy counterparts of the table above.
- Keep models `@MainActor` (explicitly or via default isolation): UI state
  mutated off the main actor is a race the compiler should catch.

```swift
@Observable
@MainActor
final class LibraryModel {
    private(set) var books: [Book] = []
    private(set) var isLoading = false
    private(set) var loadError: String?
    var searchText = ""

    private let repository: any BookRepository
    init(repository: any BookRepository = LiveBookRepository()) {
        self.repository = repository
    }

    var visibleBooks: [Book] {           // derived, not stored
        searchText.isEmpty ? books
            : books.filter { $0.title.localizedCaseInsensitiveContains(searchText) }
    }

    func load() async {
        isLoading = true
        defer { isLoading = false }
        do { books = try await repository.fetchAll(); loadError = nil }
        catch { loadError = "Could not load your library. Pull to retry." }
    }
}

struct LibraryView: View {
    @State private var model: LibraryModel
    init(model: LibraryModel = LibraryModel()) { _model = State(initialValue: model) }

    var body: some View {
        List(model.visibleBooks) { book in BookRow(book: book) }
            .searchable(text: $model.searchText)
            .overlay { if model.isLoading { ProgressView() } }
            .task { await model.load() }          // cancelled on disappear
            .refreshable { await model.load() }
    }
}
```

Note the error state: swallowing errors into an empty list (`try?`) makes
"no books" and "load failed" indistinguishable. Model loading, empty, and
error as explicit states the view renders differently.

## View composition and invalidation

- Extract subviews as separate structs taking only the values they render.
  A row receiving a whole model re-renders when any tracked property it read
  changes; a row receiving `title` and `subtitle` strings re-renders only
  when those change. Pass values down, actions up (closures), not models
  everywhere.
- `body` must be cheap and pure: no I/O, no sorting of large collections, no
  date-formatter allocation per row. Precompute in the model; formatters are
  shared statics.
- Avoid `AnyView` type erasure in lists — it defeats diffing. Use
  `@ViewBuilder` and `Group` for conditionals.
- For genuinely expensive views, `Equatable` conformance lets SwiftUI skip
  re-render when inputs are unchanged; measure first, this is rarely the fix.
- Reusable styling via `ViewModifier` + a `View` extension keeps call sites
  declarative and consistent.

## Navigation

Model routes as data, not scattered booleans:

```swift
enum Route: Hashable {
    case book(Book.ID)
    case author(Author.ID)
    case settings
}

@Observable @MainActor
final class Router {
    var path: [Route] = []
    func push(_ route: Route) { path.append(route) }
    func popToRoot() { path.removeAll() }
}

struct RootView: View {
    @State private var router = Router()
    var body: some View {
        NavigationStack(path: $router.path) {
            LibraryView()
                .navigationDestination(for: Route.self) { route in
                    switch route {
                    case .book(let id): BookDetailView(id: id)
                    case .author(let id): AuthorView(id: id)
                    case .settings: SettingsView()
                    }
                }
        }
        .environment(router)
    }
}
```

Pass IDs, not whole objects, so destinations load fresh state and deep links
are just path construction. Sheets and alerts are presentation state
(`@State` optionals with `.sheet(item:)`), separate from the navigation path.
For tabbed apps, one stack (and router) per tab preserves each tab's history.

## Lists and rendering performance

- `List` for large or dynamic collections (cell reuse built in);
  `LazyVStack`/`LazyHStack` inside `ScrollView` when custom layout is needed.
  Eager `VStack` over hundreds of rows builds every view up front.
- Stable identity: `Identifiable` with persistent IDs. Array indices as IDs
  cause wrong-row animations and state bleeding between rows after edits.
- Minimize offscreen-rendering modifiers in scrolling content: shadows,
  blurs, and masks per row are the usual frame-rate killers. Pre-render or
  simplify.
- Images: downsample to display size, cache decoded images, reserve frame
  space so layout does not jump as they load.
- Profile with Instruments (SwiftUI template / time profiler) before and
  after; "feels smoother" is not a measurement. Check on the oldest device
  class you support, in release build.

## Async work in views

- `.task` for view-lifetime work (auto-cancelled); `.task(id:)` to restart
  when an input changes — the standard fix for stale search results.
- Debounce search input in the model, cancel superseded requests, and guard
  against out-of-order responses overwriting newer state.
- Never start unstructured `Task {}` in `body` or `init`; it leaks past the
  view's lifetime and duplicates on re-render.

## Previews and accessibility

- `#Preview` per state — empty, loading, loaded, error, long text, dark mode,
  largest Dynamic Type — using fake repositories, not live services. If a
  state is hard to preview, it is hard to test; that is design feedback.
- Accessibility is structure, not decoration: labels on icon-only controls,
  combined elements for rows, Dynamic Type respected (no fixed font sizes
  that clip), sufficient contrast, tap targets at least 44pt, and VoiceOver
  order that matches visual order. Test with VoiceOver on, not just the audit.

## Migration checklist (ObservableObject to @Observable)

1. Replace `ObservableObject` + `@Published` with `@Observable`; delete
   `@Published`.
2. `@StateObject` becomes `@State`; `@ObservedObject` becomes a plain
   property (add `@Bindable` where bindings are needed);
   `@EnvironmentObject` becomes `@Environment(Type.self)`.
3. Re-check views that relied on whole-object invalidation; they now update
   only when properties they read change — usually a performance win,
   occasionally exposing a missing read.

## Pitfalls

- View models created in `body` or in child views that do not own them.
- Storing derived state and synchronizing it by hand.
- Boolean-per-destination navigation that cannot deep-link or pop to root.
- Index-based `ForEach` identity in editable lists.
- Heavy work, formatter allocation, or image decoding inside row bodies.
- Error states collapsed into empty states via `try?`.

## Verification gate

- [ ] Every piece of state has one owner; wrappers match the decision table
- [ ] Rows receive values, not whole models; `body` is pure and cheap
- [ ] Navigation is route data with ID-based destinations; deep link tested
- [ ] Lists lazy/reused with stable IDs; profiled on low-end device, release
- [ ] Loading/empty/error states distinct and previewed
- [ ] VoiceOver pass, Dynamic Type extremes, dark mode checked

## Reference

Detailed material: `references/performance-and-navigation.md` — read it when implementing or reviewing in depth.
