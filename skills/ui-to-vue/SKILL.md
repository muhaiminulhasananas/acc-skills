---
name: ui-to-vue
description: "Batch-convert UI screenshots or design exports into Vue 3 Composition API components, optionally targeting Vant, Element Plus, or Ant Design Vue, with shared components extracted and router wiring included. Use when a directory of design images needs a first pass of page components."
---

# UI to Vue

Design screenshots in, Vue 3 components out — a first pass that gets structure, layout, and component boundaries right so a human can refine behavior. The value is in consistent decomposition across many screens, not pixel-perfection on one.

## Inputs to pin down first

- The image set: directory of screenshots/exports, one per screen, ideally named by route or page.
- Target stack: Vue 3 with `<script setup>` assumed; UI library if any (Vant for mobile, Element Plus or Ant Design Vue for desktop admin) — components must use the library's primitives where they exist rather than reinventing buttons and inputs.
- Project conventions if converting into an existing app: folder layout, naming, CSS approach (scoped styles, Tailwind, UnoCSS), router structure. Match them; a conversion that ignores house style creates cleanup work equal to writing from scratch.
- Viewport basis: design width (e.g. 375px mobile, 1440px desktop) so sizes translate sanely to rem/responsive units.

## Conversion model

1. **Inventory the screens.** List every image, infer its route and purpose, and note repeated elements across screens (headers, tab bars, cards, list rows). Repetition across screens is your shared-component list.
2. **Extract shared components first.** Build `AppHeader`, `ProductCard`, `EmptyState` etc. once, with props for the varying parts. Pages then compose them. Converting page-by-page without this step yields five slightly different headers.
3. **Convert each page** to a single-file component: template structure mirroring the visual hierarchy, `<script setup lang="ts">` with typed props/emits, reactive state for obvious interactions (tabs, toggles, form fields), and placeholder data shaped like the real API response would be — name fields as the backend likely would, and mark mock data clearly with a comment.
4. **Wire the router.** One route per screen, lazy-loaded, with names matching the inventory. Navigation elements (tab bar, back buttons, list items) link to the routes they obviously target; ambiguous targets get a TODO comment, not a guessed destination.
5. **Assets:** icons via the project's icon system or inline SVG placeholders; images as placeholder blocks with correct aspect ratios. Never hotlink the design export itself as a background to fake fidelity.

## Reading a screenshot honestly

- Text in the image is content, not always copy: reproduce visible labels; where text is illegible or clearly placeholder, use sensible placeholder copy and flag it.
- Infer states you can't see (loading, empty, error) only as TODO notes, not invented designs.
- Spacing and type scale: derive a small set of repeated values and reuse them; don't emit 37 unique pixel values because the screenshot had anti-aliasing.

## API keys and external services

If conversion uses a vision/design API, keys come from environment variables or the project's existing config — never hard-coded, never committed, never echoed in logs or output. If no key is configured, say what is needed and stop that path rather than asking the user to paste a secret into chat. Screenshots may contain sensitive product plans: process them only through services the user has approved, and say which service will see the images before sending.

## Output review checklist

- [ ] Every input screen has a component and a route; nothing silently dropped
- [ ] Shared elements are shared components, not copies
- [ ] Library primitives used where the design matches them (buttons, inputs, dialogs, toasts)
- [ ] Props/emits typed; mock data marked; TODOs listed in the summary
- [ ] Project builds and routes render without console errors
- [ ] Responsive behavior sane at widths adjacent to the design width

## Troubleshooting

- **Layout drift:** compare rendered page vs screenshot side by side at the design width first; fix structure (flex/grid direction, gaps) before nudging pixels.
- **Library component mismatch:** if the design's control doesn't match the library's, compose from primitives and note the deviation rather than forcing a wrong component.
- **Build errors from generated code:** usually untyped props or missing imports — fix in the shared component, not per page.

## Verification gate

Build passes, every route renders, and a side-by-side check against each screenshot shows matching structure and hierarchy. The summary lists: screens converted, shared components extracted, mock data and TODOs remaining, and any design elements that couldn't be interpreted.

## Pitfalls

- Pixel-chasing one screen while nine others wait; breadth first, polish after.
- Absolute positioning everywhere to match the screenshot — breaks at any other width and with real content lengths.
- Inventing backend behavior (validation rules, API calls) the design doesn't show.

## Deep reference

### Library mapping guides

**Vant (mobile):** `van-nav-bar`, `van-tabbar`, `van-cell`/`van-cell-group`, `van-button`, `van-field`, `van-list` (infinite scroll), `van-pull-refresh`, `van-swipe`, `van-popup`/`van-action-sheet`, `van-toast`/`van-dialog`, `van-image` (lazy), `van-empty`, `van-skeleton`. Design width typically 375; use the project's rem/viewport scaling setup (postcss-pxtorem / viewport units) consistently — mixing px and rem across converted pages breaks scaling. Safe-area insets for tabbar/notch.

**Element Plus (desktop admin):** `el-container` layout, `el-menu`, `el-table` + `el-pagination`, `el-form` + `el-form-item` validation, `el-dialog`/`el-drawer`, `el-select`/`el-date-picker`, `el-card`, `el-tag`, `el-breadcrumb`. Admin screens are table/form heavy: convert the chrome (layout, sidebar, header) once as a layout component; pages fill the content slot.

**Ant Design Vue:** `a-layout`, `a-menu`, `a-table`, `a-form`, `a-modal`, `a-select`, `a-card`, `a-statistic`. Similar admin logic; theme tokens via ConfigProvider — map design colors to tokens rather than hard-coding per component.

General rule: if the screenshot element matches a library component's purpose, use it even if styling needs theme overrides; hand-rolled replicas lose accessibility, keyboard behavior, and edge-case handling the library already solved.

### Component decomposition method

Per screen, mark regions: chrome (header/tabbar/sidebar — shared), repeated units (cards, rows, chips — shared with props), unique content (page-level), overlays (dialogs/sheets — separate components). Props from variation points: title, image, price, badge, status. Events from interactions: click, select, submit. Slots where content varies structurally. Naming: PascalCase, domain-prefixed (`ProductCard`, `OrderStatusTag`), pages suffixed or in `views/` per project convention.

### State and data placeholders

Local reactive state for UI interactions (active tab, dialog open, form fields). Mock data arrays shaped like API responses:

```ts
// TODO: replace with GET /api/products response
const products = ref<Product[]>([ { id: "1", name: "…", price: 19900, image: "" } ]);
```

Prices in minor units if that's the backend convention — flag the assumption. Loading/empty/error states: implement the visual state if the design shows it; otherwise add TODO comments naming the missing states. Don't invent API calls, validation rules, or business logic the design doesn't show; stub handlers with TODOs.

### Styling translation

Extract a token set from the design set: palette (primary, text levels, backgrounds, borders, status colors), type scale, spacing rhythm, radii, shadows. Map to project variables/Tailwind theme/CSS vars once; components reference tokens. Layout with flex/grid; absolute positioning only for badges/overlays. Responsive: design width is the reference; add breakpoints for adjacent widths (mobile designs: 320–430 fluid; desktop: min-width behavior + sidebar collapse). Images: aspect-ratio boxes + `object-fit: cover`; icons: project icon set, sized consistently.

### Router wiring detail

Route per screen, lazy imports, names from inventory, meta for title/tabbar visibility, nested routes under layout components (tabbar pages as children). Redirect root to the design's home screen. 404 catch-all if project lacks one — note it. Navigation from tabbar/menu/list items wired to obvious targets; ambiguous → TODO comment + summary entry. Route params for detail screens (`/product/:id`) even if mock data ignores them yet.

### Batch workflow

Inventory all screens first (table: file, route, purpose, shared elements, library components needed). Build shared components. Convert pages in dependency order (chrome → list → detail → forms). Build + render check after each batch of ~5 screens, not after all 30. Keep a conversion log: assumptions, illegible text, missing states, TODOs — delivered as the summary.

### Quality checks per page

Side-by-side at design width · text overflow with longer strings · empty list state · tap targets ≥44px mobile · contrast of text on images/gradients · form labels associated with inputs · images have alt/placeholder handling · no console errors · route reachable from navigation.

### Troubleshooting (expanded)

Vision API misreads numbers/prices — verify all numerals against the image manually; they're the highest-risk OCR errors. Design exports at 2x/3x: divide measurements by scale factor before tokenizing. Inconsistent spacing across screens from same design system: normalize to the spacing scale, note deviations. Library version differences (Vant 3 vs 4 API changes): check installed version before using component props from memory.
