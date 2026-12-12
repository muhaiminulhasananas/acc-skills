---
name: yoruba-localization-testing
description: "Test Yoruba (yo) and English bilingual interfaces for tone marks and underdots, Unicode normalization, font rendering, translation fallback, plural/date/number formatting, and screen-reader accessibility. Use when building or reviewing yo/en interfaces or fixing corrupted Yoruba diacritics."
---

# Yoruba Localization Testing

Yoruba orthography carries meaning in diacritics: tone marks (à á ā) and underdots (ẹ ọ ṣ) distinguish words that look identical without them. Interfaces that strip, misplace, or fail to render these marks aren't slightly wrong — they're saying different words. This skill tests the full path from message catalog to pixels to screen reader.

Note the boundary: this skill verifies *correctness of handling*, it does not certify translations. Machine-generated Yoruba copy needs review by a fluent speaker before shipping; flag unreviewed strings rather than presenting them as approved.

## Core concepts

- **Characters:** vowels ẹ/ọ (e/o with dot below), ṣ (s with dot below), and tone marks — grave (low), acute (high), macron (mid, often unmarked in practice). Combined forms exist: ẹ̀, ẹ́, ọ̀, ọ́, ṣ with tone where applicable.
- **Normalization:** the same visible text can be encoded as precomposed code points (NFC) or base + combining marks (NFD). Mixed normalization breaks search, sorting, string equality, and deduplication while looking identical on screen. Pick NFC as the canonical form for storage and comparison, normalize at input boundaries, and test with both forms.
- **Fonts:** many fonts lack underdot glyphs or position combining tone marks badly (floating, overlapping, clipped by line-height). Test the actual font stack at actual sizes; tofu boxes or detached marks are failures.
- **Fallback:** missing `yo` strings fall back to `en` visibly and intentionally — never to raw keys (`home.title`), empty strings, or silently to a third language.

## What to test

1. **Round-trip integrity:** strings with ẹ ọ ṣ and tone marks survive save → load → render unchanged (byte-compare after NFC normalization). Include database, API JSON, and URL encoding paths.
2. **Normalization equivalence:** NFC and NFD forms of the same word match in search and dedupe; user input from different keyboards/OSes (which emit different forms) behaves identically.
3. **Rendering:** underdots visible (not clipped by line-height/overflow), tone marks seated correctly on dotted vowels, no tofu, at small sizes and in bold. Check line-height — underdots plus descenders need room.
4. **Catalog parity:** every `en` key has a `yo` counterpart or an explicit fallback decision; interpolation placeholders (`{name}`, `{count}`) preserved and correctly ordered in translation — word order differs, so concatenated sentence fragments are a bug.
5. **Plurals, numbers, dates:** use `Intl.PluralRules('yo')`, `Intl.NumberFormat('yo')`, `Intl.DateTimeFormat('yo')` rather than hard-coded English rules; verify output with a speaker where formats are culturally specific.
6. **Sorting/search:** locale-aware collation (`Intl.Collator('yo')`) for lists; search that matches with and without diacritics if users commonly type unmarked text — decide deliberately, test both.
7. **Accessibility:** `lang="yo"` on Yoruba content (and `lang="en"` on English islands) so screen readers switch pronunciation; test with a screen reader that supports Yoruba voices, and note where support is absent rather than assuming. Alt text and aria-labels localized, not left in English.
8. **Layout:** Yoruba strings run longer than English equivalents; test buttons, tabs, and table headers for truncation/overflow at mobile widths. No text baked into images.

## Example regression tests

See `examples/` for runnable Node tests covering normalization equivalence, diacritic preservation, fallback behavior, and placeholder parity. Adapt the message catalog shape to your i18n library (i18next, FormatJS, Vue I18n all expose the needed hooks).

```js
const nfc = "Ẹ ṣéun";              // precomposed
const nfd = nfc.normalize("NFD");  // combining marks
assert.equal(normalize(nfd), normalize(nfc));  // search/dedupe must treat as equal
assert.match(render("yo", "greeting"), /[ẹọṣ]/); // diacritics not stripped
```

## Workflow

Inventory locales and catalogs → run parity + normalization checks in CI → render key screens in `yo` at mobile/desktop sizes and inspect diacritics visually → screen-reader pass with correct `lang` attributes → speaker review of copy → ship with fallback behavior verified by temporarily removing a `yo` string.

## Verification gate

- Diacritic round-trip and NFC/NFD equivalence tests pass in CI.
- No raw keys or empty strings reachable via missing translations.
- Visual check: underdots/tone marks render correctly in the production font stack.
- `lang` attributes correct; localized labels present.
- Unreviewed translations flagged for fluent-speaker review, not silently shipped.

## Pitfalls

- Stripping diacritics "for simplicity" in slugs/search without a deliberate, documented decision.
- Comparing strings without normalization — passes in dev, fails with real user input.
- Assuming the default font covers ṣ/ẹ/ọ; many don't.
- Translating by concatenating fragments around variables.
- Treating a passing automated check as translation approval.
