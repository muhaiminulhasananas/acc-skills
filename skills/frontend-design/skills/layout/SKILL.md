---
name: frontend-design-layout
description: Phase 4 of frontend-design — the page plan by kind of business, one section per screen, equal edges, and the hero. Use after the token system, before components.
---

# Layout (Frontend Design, Phase 4)

The kind of business decides the page. Write the kind on the plan's first line, then one line per section: its id, its one idea, its picture, and its height in screens.

## Kinds

| Kind | Examples | Leads with |
|---|---|---|
| software | SaaS, AI tool, developer tool, fintech app | Its own UI, live and at true size (a code-review tool shows a real diff with its Accept action — never a generic dashboard) |
| gaming | A game, a studio launching its game | Its name in the h1, its world as full-bleed key art |
| tech | Hardware, a device | Its photographs; a render only when the brief asks for 3D |
| product | A physical product or brand | The product big and whole, a different picture each section |
| service | Clinic, law firm, agency, studio | The people, the rooms, the work |
| place | Cafe, bakery, shop, guesthouse, gym | Photographs lead: 12–20 on a full page; the visit block on screen two |

A maker that also opens its door or teaches (a ceramics studio, a bakery with a web shop) is a **place**; its web shop becomes the goods section. Effects, scenes, and dark grounds are tech only — every other kind gets photographs, flat colour, type, and photo- or type-led moments.

## Page rules

- **One section per screen.** The hero alone on the first screen; every section exactly one or two screens tall at 1440×900; no second section heading peeking in. A live photo-chapters section may run three or four screens.
- **Equal left and right content edges.** Every block sits on the wrap lines or the grid's columns; nothing drifts to one side; no sideways scroll.
- **The hero is the work, not a mood.** Open with the most characteristic thing in the subject's world — a headline, an image, an animation, a live demo, an interactive moment. A big number with a small label, supporting stats, and a gradient accent is the default treatment: use it only if it is truly the best option.
- **One object never carries the page.** The product or hero object leads the hero and at most two more sections; another kind of visual the brief supports carries the rest.
- **One main action a screen.** At most two hero actions; one action twice a screen at most.
- **60–80 words a screen** outside UI mocks (tech pages). Every headline promise is pictured — a family bike shows the child bench.
- **Variety without effects:** sections deal different compositions, never two sections round one picture; one type moment (the address or name set large); no fact twice; a different picture each section, never one view twice.

## Responsive

Plan the same page at 1440, 1024, 768, and 390: sections stay on their screens; splits stack text first; one column at 390, buttons full width, a full-screen menu. Nothing lies on anything else; nothing passes the screen at 320.

## Return contract

Return to the coordinator:

- `kind:` the kind, and why.
- `plan:` one line per section — id, one idea, picture, screens (1 or 2).
- `hero:` the hero treatment and why it is the most characteristic thing.
- `moments:` the one or two dealt moments (photo- or type-led) and which sections hold them.
