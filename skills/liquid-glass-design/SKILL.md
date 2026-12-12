---
name: liquid-glass-design
description: Build iOS 26 Liquid Glass interfaces in SwiftUI, UIKit, and WidgetKit — glass materials, containers, morphing transitions, scroll-edge effects, and accented widget rendering — with accessibility and performance checks. Use when adopting or migrating to the iOS 26 glass design language.
---

# Liquid Glass on iOS 26

Liquid Glass is a material, not a decoration: it samples and refracts what sits behind it, so it belongs on the floating control layer (toolbars, tab bars, floating buttons, sheets) while content stays underneath. If everything is glass, nothing reads as a control.

> API note: verify symbol names against the SDK you compile with — glass APIs were new in iOS 26 and minor signatures shift between betas. Guard with availability checks when the deployment target is lower.

## Decide first

1. **Deployment target.** iOS 26-only, or must it degrade? For mixed targets, wrap glass in an availability branch with a `.regularMaterial`/solid fallback that still passes contrast.
2. **Where glass earns its place.** Navigation chrome, floating actions, grouped controls. Avoid glass on long-form content cards, text-heavy surfaces, and stacked glass-on-glass.
3. **What is behind it.** Glass over a flat opaque background looks like grey plastic; it needs scrolling content, imagery, or colour beneath to refract.

## SwiftUI workflow

Start with the simplest form, then customise only what the design needs:

```swift
Label("Filter", systemImage: "line.3.horizontal.decrease")
    .padding(.horizontal, 14).padding(.vertical, 8)
    .glassEffect()                       // regular variant, capsule

Button("Save") { save() }
    .buttonStyle(.glassProminent)        // tinted, for the primary action

Button("Cancel") { dismiss() }
    .buttonStyle(.glass)
```

Custom shape/tint/interactivity:

```swift
content
    .glassEffect(.regular.tint(.indigo).interactive(),
                 in: .rect(cornerRadius: 18))
```

- `.interactive()` only on elements that actually respond to touch/pointer — it adds the press deformation; non-interactive glass that squishes is a lie.
- Apply `glassEffect` after layout modifiers (frame/padding) so the material covers the final bounds.

### Grouping and morphing

Sibling glass elements go in one container so the system can merge nearby shapes and animate between states:

```swift
@Namespace private var glassNS
@State private var expanded = false

GlassEffectContainer(spacing: 32) {
    HStack(spacing: 32) {
        Image(systemName: "pencil").frame(width: 56, height: 56)
            .glassEffect()
            .glassEffectID("edit", in: glassNS)
        if expanded {
            Image(systemName: "eraser").frame(width: 56, height: 56)
                .glassEffect()
                .glassEffectID("erase", in: glassNS)
        }
    }
}
Button("Toggle") { withAnimation(.snappy) { expanded.toggle() } }
```

- Container `spacing` is the merge distance: elements closer than it visually fuse. Tune it against the actual layout gap, not by feel alone.
- `glassEffectUnion(id:namespace:)` forces several views into one shared glass shape (e.g. a segmented control's segments).
- Morphing needs stable `glassEffectID`s inside a `@Namespace` plus `withAnimation` on the state change; without either, elements pop instead of flowing.

## UIKit workflow

```swift
let effect = UIGlassEffect()
effect.isInteractive = true
effect.tintColor = .systemIndigo.withAlphaComponent(0.25)

let glassView = UIVisualEffectView(effect: effect)
glassView.layer.cornerRadius = 18
glassView.clipsToBounds = true          // required, or corners leak
// content goes in glassView.contentView, never as direct subviews
```

- Multiple glass views: host them in a `UIVisualEffectView` with `UIGlassContainerEffect` and set its `spacing`, mirroring the SwiftUI container.
- Scroll edges: `scrollView.topEdgeEffect.style = .automatic` (or `.hard`/hidden per edge) so content fades under bars instead of colliding with them.
- Toolbar items that should not share the glass background: `item.hidesSharedBackground = true`.

## WidgetKit

Widgets render in full-colour or accented (tinted Home Screen) mode; design for both:

```swift
@Environment(\.widgetRenderingMode) private var renderingMode

var body: some View {
    VStack(alignment: .leading) {
        Text(title).widgetAccentable()          // joins the accent group
        Text(subtitle)                          // primary group
        Image("chart").widgetAccentedRenderingMode(.monochrome)
    }
    .containerBackground(for: .widget) { Color.indigo.opacity(0.18) }
}
```

Check the accented preview explicitly — brand colours collapse to tint, so hierarchy must survive on weight/position alone.

## Verification gate

- [ ] Builds against the target SDK; availability fallbacks compile and render acceptably on the older OS.
- [ ] Light, dark, and (for widgets) accented appearances screenshotted.
- [ ] Text/icons on glass meet contrast over the busiest background the screen can show — test over photos, not just the empty state.
- [ ] Reduce Transparency and Increase Contrast accessibility settings checked; glass must solidify gracefully.
- [ ] Scroll performance profiled with glass chrome visible; nested glass containers flattened if frame drops appear.
- [ ] Morphing transitions run without popping (ids + namespace + animation all present).

## Pitfalls

- **Glass everywhere** — reserve it for the control layer; content cards stay solid/material.
- **Standalone siblings without a container** — no merging, worse performance, inconsistent highlights.
- **Opaque background directly behind glass** — kills refraction; let content scroll beneath.
- **Forgetting `clipsToBounds`** in UIKit, or adding subviews outside `contentView`.
- **Tint as decoration** — tint signals prominence (primary action); tinting everything removes the signal.
- **Ignoring accented widget mode** until a user with a tinted Home Screen reports an unreadable widget.


## API inventory (what to reach for, per framework)

**SwiftUI.** `.glassEffect()` alone gives the regular variant in a capsule.
Variants compose: `.regular.tint(.orange).interactive()` inside a chosen
shape — `.capsule` (default), `.rect(cornerRadius:)`, or `.circle`.
Buttons have dedicated styles: `.buttonStyle(.glass)` for secondary actions,
`.glassProminent` for the primary one. `GlassEffectContainer(spacing:)`
hosts siblings (its spacing is the merge distance, independent of the layout
stack's spacing — set both deliberately, e.g. container 40 with an
`HStack(spacing: 40)` of 80×80 symbol tiles at 36pt). `glassEffectUnion(id:
namespace:)` fuses chosen views into one shape — e.g. first two tiles in
`group1`, the rest in `group2` — while `glassEffectID(_:in:)` inside a
`@Namespace` plus `withAnimation` morphs elements that appear/disappear.
Horizontal scroll content that should slide under a sidebar/inspector needs
no extra modifier: let the scroll content reach the container's leading and
trailing edges and the system handles the underlap.

**UIKit.** `UIGlassEffect` carries `tintColor` (e.g. system blue at 0.3
alpha) and `isInteractive`; host it in a `UIVisualEffectView`, set
`layer.cornerRadius` with `clipsToBounds = true`, constrain it like any view
(centre anchors, explicit width/height), and add labels/controls to its
`contentView` with their own constraints. Several glass views go inside a
`UIVisualEffectView` whose effect is `UIGlassContainerEffect` with `spacing`
set (40 is a sane start) — the UIKit mirror of the SwiftUI container.
Per-edge scroll treatment: `scrollView.topEdgeEffect.style = .automatic`,
`.hard` for a firmer boundary, `leftEdgeEffect.isHidden = true` to opt an
edge out. A bar button that must not join the shared glass background sets
`hidesSharedBackground = true`.

**WidgetKit.** Read `@Environment(\.widgetRenderingMode)`: `.accented` means
the tinted Home Screen treatment (white-tinted themed glass), otherwise
full colour. `.widgetAccentable()` assigns views to the accent group while
unmarked views stay in the primary group — use it to build hierarchy that
survives tinting. Images need `.widgetAccentedRenderingMode(.monochrome)`
(or the appropriate mode) so they don't render as colour blocks, and
`.containerBackground(for: .widget)` supplies the backdrop the glass tints
against.

## Decision table

| Situation | Choice | Why |
|---|---|---|
| Several sibling glass controls | one container, tuned spacing | merging + morphing + cheaper rendering |
| Element appears/disappears | namespace + stable ID + animation | morph instead of pop |
| Segmented/joined control | union IDs per group | one continuous glass shape |
| Non-interactive label/card | plain `.glassEffect()`, no `.interactive()` | press deformation would promise a tap target |
| Primary action | prominent style or tint | tint is a prominence signal, not decoration |
| Widget on tinted Home Screen | accented branch + accentable hierarchy | brand colour collapses; structure must carry |
| Toolbar item standing apart | `hidesSharedBackground` | opts out of the shared plate deliberately |

Activate when building/updating for iOS 26+, adding glass buttons/cards/
toolbars/containers, creating morphing transitions, applying glass to
widgets, or migrating older blur/material effects to the glass API. Reserve
glass for navigation bars, tab bars, floating actions, card containers that
float over content, and interactive controls needing depth — and test light,
dark, and accented appearances with real content behind the material.
