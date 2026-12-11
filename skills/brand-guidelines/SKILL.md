---
name: brand-guidelines
description: "Use when the user wants a brand identity system — logo rules, colors, typography, and voice — created, applied, or audited as one canonical brand sheet: a brand for a product or startup, a brand sheet or style guide, logo usage rules, a color palette or type pairing, a voice and tone guide, or an audit of existing materials against the brand. Do NOT use for per-page UI design or token implementation (use frontend-design), for market positioning or campaign copy (use marketingskills), or to generate a logo image with an external AI API (out of scope)."
---

# Brand Guidelines (Muse)

One canonical brand sheet for a product or startup: who the brand is, how it looks, how it sounds, and whether the materials in front of you actually follow it. The original this is built from (Anthropic's official skill) only applied one company's fixed palette to slides — this version builds the user's own brand from scratch, and it works for any brand, not Anthropic's.

## The deliverable

Every run produces or updates one file: `brand-sheet.md` (in the workspace, next to the work it belongs to). It has exactly these sections, in this order:

1. **Identity** — name, what it does, who it is for, values, personality, logo rules.
2. **Color** — canonical palette: role, hex, where it is used, contrast pairs.
3. **Type** — heading font, body font, fallbacks, scale, hierarchy rules.
4. **Voice** — traits, tone by channel, do/don't words, sample lines.
5. **Usage** — the don'ts: what never happens to the logo, colors, or voice.

A phase that finds its section already exists reads it first and changes only what the task asks to change — a brand sheet is edited, never silently rewritten.

## The loop

1. **Identity** — dispatch `skills/identity/SKILL.md`: brand core and logo rules. Runs first; everything else reads it.
2. **Color & Type** — dispatch `skills/color-type/SKILL.md`: the canonical palette and typography. Produces the brand's colors and fonts plus a tokens handoff block that frontend-design can consume.
3. **Voice** — dispatch `skills/voice/SKILL.md`: how the brand sounds, per channel, in the languages it actually uses.
4. **Apply & Audit** — dispatch `skills/apply-audit/SKILL.md`: apply the sheet to a material, or audit existing materials against it and list every violation with its fix.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases 2 and 3 can run in parallel once identity is set; phase 4 runs last. A subagent's "success" report is never evidence on its own — read the brand sheet it produced before the next phase starts.

## Example

**Input:** "ShopExample needs a brand before launch — we have a name and a green logo, nothing else."

**Output:** `brand-sheet.md` with all five sections filled. Identity: three values and three traits with opposites, logo rules for the one variant that exists, `[NEED: monochrome variant]` for the one that does not. Color & Type: a palette with a contrast ratio on every text/background pair and a Bengali-capable body font, plus the tokens handoff block for frontend-design. Voice: formal আপনি register fixed for Bengali, one tone line per channel, ten do-use and ten never-use words. The missing monochrome logo is flagged, never invented.

## Routing — what this skill does NOT do

- **Market positioning** (who it is for, what problem it solves, why it wins) belongs to marketingskills `positioning`. Identity reads the positioning doc as input; it does not re-decide positioning.
- **Per-page UI tokens, layout, components, and the accessibility review** belong to frontend-design. Color-type hands frontend-design the canonical palette and fonts; frontend-design turns them into a token system for a page or app.
- **Campaign copy and page copy** belong to marketingskills `copywriting` and frontend-design `copy`. Both read the voice section; neither rewrites it.
- **Logo image generation** via external AI image APIs is out of scope — no API keys live here. Logo rules (clear space, sizes, variants, don'ts) are in scope; the image itself comes from the user or their designer.

## Rules that never bend

- **The brand sheet is the single source of truth.** A color, font, or voice choice that contradicts the sheet is wrong until the sheet is changed — and the sheet changes only when the user asks.
- **Ground every choice in the subject.** A palette or voice that would fit any startup fits none. The brand's industry, audience, and materials are where distinctive choices come from. If a choice reads like the default for its category, revise it and say what changed and why.
- **No invented assets.** Never invent a logo, a tagline, customer quotes, or usage examples and present them as the brand's own. Missing assets are flagged `[NEED: ...]`, never filled in with a guess.
- **Contrast is a rule, not a preference.** Every text/background pair in the palette must pass WCAG AA (4.5:1 for body text, 3:1 for large text). A pair that fails is not shipped — the palette is revised instead.
- **One name, one spelling, one voice.** The brand name, its spelling, and its pronouns are fixed in the identity section and used identically everywhere, including in file names.
- **Never copy another brand.** A reference brand's colors, type pairing, tagline, or voice are never copied. References are a bar for quality, not a source to lift from.

## What this skill is not

- It does not design a web page or app UI — that is frontend-design, which consumes this skill's output.
- It does not position the product or write campaign copy — that is marketingskills.
- It does not generate logo or banner images with external AI APIs.
- It does not apply Anthropic's brand to anything. The original's Anthropic palette and Poppins/Lora pairing are a reference example of a complete spec, never the default for the user's brand.
