---
name: brand-guidelines-apply-audit
description: Use when a material needs to be made on-brand, or when checking whether existing materials follow the brand sheet — Phase 4 of brand-guidelines: apply the brand sheet to a material (page, document, slide, social post, app screen) or audit existing materials against it and list every violation with its fix. Do NOT use to redesign a page's layout or components (use frontend-design) or to judge marketing effectiveness (use marketingskills measurement).
---

# Apply & Audit (Brand Guidelines, Phase 4)

Make a material follow the brand sheet — or prove that it does not, with the exact fix for each violation.

## Inputs

- The `brand-sheet.md` for the brand (read it in full first — an audit against a sheet you have not read is a guess).
- The material: a file, a page, a deck, or a list of materials to audit. If no brand sheet exists yet, stop and say so — the coordinator runs phases 1–3 first.

## Steps

1. **Apply mode (one material, build or fix it).** Rewrite the material's colors, fonts, and words to the sheet: palette hexes only from the sheet, fonts only from the sheet, logo only per the logo rules, copy only in the voice. Every change names the sheet rule it follows. If the material needs a logo variant, color, or word the sheet does not have, stop and flag `[NEED: ...]` — do not invent it.
2. **Audit mode (one or more materials, check only).** Check each material against every section of the sheet: identity (name spelling, logo rules), color (hexes, contrast pairs), type (fonts, scale, hierarchy), voice (word lists, register, tone per channel). Record each violation as: material + location (file and line, or screen and element), the sheet rule violated, what is there now, and the exact fix.
3. **Rank the violations.** Brand-breaking first (wrong logo, wrong name spelling, failing contrast), then visible (wrong hex, wrong font), then voice (banned word, wrong register). A failing contrast pair outranks a wrong shade.
4. **Write the audit report.** One report per run, in the workspace next to the brand sheet: violations ranked, each with its fix, plus a count of clean materials. A material with zero violations is listed as clean — a clean result is a result, not an omission.
5. **Do not fix silently in audit mode.** An audit lists fixes; it does not apply them. Applying is a separate apply-mode run the user asks for.

## Return contract

Return to the coordinator:

- `applied:` (apply mode) the material path and the sheet rule behind each change, plus any `[NEED: ...]` flags.
- `violations:` (audit mode) ranked list — material, location, rule violated, current state, exact fix.
- `clean:` materials with zero violations.
- `report:` the path to the audit report file.

## Rules

- The sheet is the judge. A choice that looks good but contradicts the sheet is a violation, not a matter of taste.
- Never invent a missing asset to make a material pass. A missing logo variant is a `[NEED: ...]`, never a drawn substitute.
- Never change the brand sheet during an audit. If the sheet itself is wrong, that is a phases 1–3 edit the user asks for — the audit reports it as a proposal, it does not rewrite the sheet.
- Quote the exact offending text, hex, or font in each violation. A violation with no quote is not filed.
