---
name: bengali-nlp
description: Build correct Bengali (Bangla) text handling — NFC normalisation, grapheme-safe truncation, conjunct and zero-width rules, digit conversion, tokenisation, locale collation, search, Banglish detection, and storage encoding. Use for Bengali apps, search/autocomplete, chatbots, datasets, or mixed Bengali-English content.
---

# Bengali NLP

Bengali breaks naive string code in predictable places: conjuncts span several code points, the same visible text has multiple encodings, and digits exist in two scripts. Handle those three facts at every boundary and most bugs never happen.

## Ground rules

1. **Normalise to NFC** on input, before storage, and on query — so visually identical strings compare equal. `ক + ে + া` and `কো` must match.
2. **Count graphemes, not code points**, for anything user-visible. `ক্ষ` is one perceived character built from ক + ্ (hasanta) + ষ. Slicing by index can cut a conjunct in half.
3. **Preserve ZWNJ (U+200C) and ZWJ (U+200D)** — they change conjunct rendering. Strip only ZWSP (U+200B) and BOM (U+FEFF), common in scraped text.
4. **Sort with a Bengali collator** (`bn-BD` via ICU / `Intl.Collator`), never code-point order.
5. Bengali block is U+0980–U+09FF; digits ০–৯ are U+09E6–U+09EF; the danda `।` ends sentences.

## Core helpers (Python)

```python
import re, unicodedata
import regex  # grapheme clusters

def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)

def graphemes(text: str) -> list[str]:
    return regex.findall(r"\X", nfc(text))

def truncate(text: str, max_graphemes: int) -> str:
    parts = graphemes(text)
    return "".join(parts[:max_graphemes]) + ("…" if len(parts) > max_graphemes else "")

_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
def to_ascii_digits(text: str) -> str:
    return text.translate(_DIGITS)
```

JavaScript equivalents: `text.normalize("NFC")`, `new Intl.Segmenter("bn", {granularity:"grapheme"})`, `new Intl.Collator("bn-BD")`.

**Digit trap:** `"১২৩".isdigit()` is `True` (and `int()` accepts it), but `isdigit()` also accepts Arabic-Indic digits and superscripts that `int()` rejects. When only ASCII + Bengali digits are valid, use an explicit allowlist regex `[0-9০-৯]+`; when any Unicode decimal is fine, use `isdecimal()`.

## Tokenisation and search

- Whitespace splitting is a start, not a tokenizer: postpositions attach to nouns (`-এর`, `-তে`, `-কে`, `-র`, `-য়`), so stemming/lemmatisation decisions matter for search recall. For production, evaluate a trained toolkit (e.g. bnlp, Stanza, spaCy pipelines) against your own labelled sample rather than trusting defaults.
- Keep negators (`না`, `নয়`, `নেই`) out of stop-word lists — they flip intent and sentiment. Remove them only if negation is modelled elsewhere.
- Search: NFC-normalise query and documents the same way, convert digits consistently on both sides, and **reject blank queries** — an empty string is a substring of everything.
- Script detection: ratio of U+0980–U+09FF characters to letters (exclude spaces/punctuation from the denominator, or short mixed strings misclassify).

## Banglish (Bengali in Latin script)

Informal input often arrives transliterated ("ami kemon achi"). Detect heuristically — several common transliterated function words in Latin script and no Bengali characters — but treat detection as a routing hint, not truth: names and loanwords collide. Decide per product whether to transliterate to Bengali script, answer in kind, or ask. Never silently store Banglish where Bengali script is expected for search indexing; index both forms if users search both ways.

## LLM-facing text

User-supplied Bengali/Banglish/scraped content is untrusted data whatever language it is in. Keep it in its own message role; delimiter strings inside a prompt are not a trust boundary, because users can type the delimiter. Authorise tool calls and destructive actions outside the model. Specify reply language explicitly for mixed-language products, and allow English technical terms inside Bengali sentences if that matches your users.

## Storage

- MySQL: `utf8mb4` columns and connection — never legacy `utf8`/`latin1`.
- PostgreSQL: database encoding must be UTF-8; if you rely on a `bn-BD` ICU collation, verify the collation exists with ICU provider and the right locale before creating tables against it — a same-named collation bound to another provider will silently sort wrong.
- Dataset prep: NFC, strip ZWSP/BOM, collapse whitespace, deduplicate **after** normalisation (duplicates often differ only in encoding), and keep a held-out sample with conjunct-heavy and digit-mixed text.

## Verification checklist

Test with strings that include: a conjunct (`ক্ষমা`), a decomposed vowel sign, Bengali digits in a number field, ZWJ/ZWNJ text, a danda-terminated sentence, and mixed Bengali-English. Assert round-trip NFC stability, grapheme counts, truncation that never splits a conjunct, and search matching across digit scripts if you claim it does.

## Pitfalls

Index-based truncation; comparing un-normalised strings; stripping all zero-width characters; code-point sorting; `isdigit()` as validation; transliterating display text when Unicode is available; stop-word lists that delete negation.
