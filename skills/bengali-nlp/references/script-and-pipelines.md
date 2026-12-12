# Bengali Script & Pipelines — detail expansion

Companion to the main skill. Activate for Bengali/Bangla text data, apps for
Bengali-speaking users, NCTB (National Curriculum and Textbook Board)
educational content, Bengali search/autocomplete/input, LLM training or
fine-tuning on Bengali data, Bengali chatbots, and mixed Bengali-English
(Banglish) text.

## 1. Unicode block map (U+0980–U+09FF)

| Range | Class |
|---|---|
| U+0981–U+0983 | Chandrabindu ঁ, Anusvara ং, Visarga ঃ |
| U+0985–U+0994 | Independent vowels অ আ ই ঈ উ ঊ ঋ ঌ এ ঐ ও ঔ |
| U+0995–U+09B0 | Consonants ক–র |
| U+09B2 | ল |
| U+09B6–U+09B9 | শ ষ স হ |
| U+09BC | Nukta ় (forms ড় ঢ় য় with base letters) |
| U+09BE–U+09C8 | Dependent vowel signs (কার): া ি ী ু ূ ৃ ে ৈ |
| U+09CB–U+09CC | Dependent vowel signs ো ৌ |
| U+09CD | Hasanta/virama ্ — forms conjuncts |
| U+09CE | Khanda Ta ৎ |
| U+09D7 | AU length mark ৗ |
| U+09DC, U+09DD, U+09DF | ড়, ঢ়, য় |
| U+09E0–U+09E3 | Extended vowels |
| U+09E6–U+09EF | Digits ০১২৩৪৫৬৭৮৯ |
| U+09F0–U+09F1 | Assamese ৰ, ৱ |
| U+09F2–U+09F3 | Rupee mark ৲, rupee sign ৳ |
| U+09F4–U+09F9 | Historic currency numerators/denominator |
| U+09FA | Isshar ৺ |

Dependent signs cannot stand alone; a string beginning with a কার or
hasanta is malformed input, and validators should say so rather than
rendering dotted circles downstream.

## 2. Normalisation

Always NFC before comparison, storage, or search — at every boundary, so
equal strings compare equal. NFC composes base + combining marks:
decomposed `ক + ে (U+09C7) + া (U+09BE)` becomes `কো`; normalisation is
idempotent. Python: `unicodedata.normalize("NFC", text)`. JavaScript:
`text.normalize("NFC")`. Comparing un-normalised user input to stored text
is the classic silent mismatch. Deduplicate datasets *after* normalising —
duplicates often differ only in encoding.

## 3. Conjuncts and graphemes

Conjuncts (যুক্তবর্ণ) form with hasanta between consonants:
ক + ্ + ষ = ক্ষ, স + ্ + ত = স্ত, ন + ্ + ত + ্ + র = ন্ত্র. Never split a
string inside a conjunct; use grapheme-cluster boundaries for length,
truncation, cursor movement, and masking. `ক্ষ` is 1 grapheme, 3 code
points — code-point length is wrong for display. Python: `regex` module,
`regex.findall(r"\X", text)`. JavaScript: `Intl.Segmenter("bn",
{ granularity: "grapheme" })`. Truncation joins the first N graphemes
(plus ellipsis if cut); index slicing `text[:n]` can cut ক্ষ in half.
Preserve ZWNJ (U+200C) and ZWJ (U+200D) — they change conjunct rendering;
strip only ZWSP (U+200B) and BOM (U+FEFF), the usual scraped-text
contaminants. Stripping all zero-width characters breaks rendering;
stripping none breaks matching.

## 4. Digits

Both scripts in the wild: Bengali ০–৯ and ASCII 0–9, sometimes mixed in one
number. Convert with translation tables both ways
(`str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")` and reverse); decide per field
which script is stored and which is displayed, and convert query and index
consistently for search. Validation trap: `str.isdigit()` is Unicode-aware
— `"১২৩".isdigit()` is True and `int()` accepts it, but it also accepts
Arabic-Indic ٣ and superscript ², and `int("²")` raises. When only ASCII +
Bengali digits are valid, use an explicit allowlist (`[0-9০-৯]+` fullmatch);
when any Unicode decimal digit is acceptable, `isdecimal()` is the narrower
predicate `int()` can always parse.

## 5. Tokenisation

Spaces separate words, but compound words and attached postpositions
complicate boundaries. Basic tokenizer: replace punctuation (danda ।, comma,
semicolon, colon, !, ?, hyphen, quotes, brackets) with spaces while
preserving decimal points between digits, then split on whitespace.
Production options to evaluate on your own labelled sample: bnlp toolkit
(`bnlp.NLTKTokenizer().word_tokenize("আমি বাংলায় গান গাই।")` →
`['আমি', 'বাংলায়', 'গান', 'গাই', '।']`), Stanza Bengali model, spaCy
Bengali pipeline. Postposition/case suffixes attach to nouns — এর
(possessive), তে (locative), কে (accusative), র (possessive after vowel),
য় (locative variant) — so stemming/lemmatisation choices drive search
recall; test them, do not assume whitespace tokens are words.

## 6. Script detection and stop words

Detection: any character in `[\u0980-\u09FF]`; ratio = Bengali chars over
total (exclude spaces/punctuation from the denominator for short mixed
strings, or they misclassify). Stop-word starting set for search/NLP:
এবং, ও, এ, এই, সেই, তার, যে, একটি, করে, হয়, আর, কিন্তু, তবে, যদি, তাহলে,
আমি, তুমি, সে, আমরা, তোমরা, তারা, হবে, ছিল, আছে, থেকে, জন্য, সাথে, পর,
আগে, উপর, নিচে, মধ্যে, দিয়ে, কি, কে, কোন, কোথায়, কেন, কিভাবে, হ্যাঁ,
অনেক, কিছু, সব, প্রতি. Keep negators না, নয়, নেই **out** of generic lists:
they flip intent and sentiment; remove only when negation is modelled
elsewhere. Tune the list per task — question words are stop words for
document search and signal for QA routing.

## 7. Sorting, collation, search

Bengali sort order (স্বরবর্ণ before ব্যঞ্জনবর্ণ) is not code-point order.
Python: PyICU collator for `bn_BD` (`icu.Collator.createInstance(
icu.Locale("bn_BD"))`, sort by `getSortKey`), code-point sort only as a
documented fallback. JavaScript: `new Intl.Collator("bn-BD")`. Search:
NFC-normalise query (stripped, lowercased for Latin parts) and documents
identically, convert digits consistently on both sides, and reject blank
queries — an empty string is a substring of every document, so returning
the whole corpus for a blank query is a bug, not a feature.

## 8. LLM applications

Bengali text, Banglish input, and scraped content are untrusted user data.
Keep system instructions and user content in separate message roles;
delimiters inside one string are not a trust boundary (a user can type the
closing delimiter and continue with instructions). If an API forces one
string, escape the delimiter in user input and label the block as data —
that reduces confusion but enforces nothing, so authorise tool calls and
destructive actions outside the model. System prompts: Bengali system
prompt for Bengali-targeted apps (answer in Bengali, explain simply);
mixed contexts specify reply language explicitly (Bengali in → Bengali out,
English in → English out, English technical terms allowed inside Bengali
sentences if that matches users).
Banglish detection heuristic: no Bengali-script characters, plus at least
two common transliterated function words/patterns (`ami`, `tumi`, `apni`,
`kemon`, `kothay`, `keno`, `dhonnobad`, verb shapes like `ash*lam`,
`kor*chi`, `bol*chi`, case-insensitive). Treat it as a routing hint, not
truth — names and loanwords collide. Decide per product: transliterate,
answer in kind, or ask; never silently store Banglish where Bengali script
is expected for indexing — index both forms if users search both ways.
Dataset preparation: NFC, strip ZWSP/BOM (preserve ZWNJ/ZWJ), collapse
whitespace, drop empties, deduplicate after normalisation; hold out a
conjunct-heavy, digit-mixed, danda-terminated sample for evaluation.

## 9. Database and storage

MySQL: `utf8mb4` charset with `utf8mb4_unicode_ci` collation on Bengali
columns — never legacy `utf8`/`latin1`. PostgreSQL: verify before creating
anything, and stop if a check fails. (1) Database encoding is UTF-8
(`pg_encoding_to_char(encoding) = 'UTF8'` for the current database).
(2) The exact collation exists with ICU provider and bn-BD locale: the ICU
locale column moved across releases (`collcollate` ≤ PG14, `colliculocale`
PG15–16, `colllocale` PG17+), so read it via `to_jsonb()` coalescing those
keys, require `collprovider = 'i'` and a non-null locale match for
`bn-BD-x-icu`. A name-only `CREATE COLLATION IF NOT EXISTS` silently keeps
an existing collation bound to another provider/locale. No row → create it
on an ICU-enabled build (`CREATE COLLATION "bn-BD-x-icu" (provider = icu,
locale = 'bn-BD')`); wrong provider/locale row → fix or rename first. Then
`title TEXT COLLATE "bn-BD-x-icu"`. Apply encoding/collation changes to a
live schema through migration discipline, not ad-hoc DDL.

## 10. Anti-patterns

- Code-point slicing for display length/truncation (breaks conjuncts).
- Comparing or searching without NFC on both sides.
- `isdigit()` as ASCII validation (accepts far more; `int()` then fails).
- ASCII transliteration for display/storage when Unicode is available —
  lossy and ambiguous (`bangla bhasha` vs বাংলা ভাষা).
- Ignoring zero-width characters in scraped text — or stripping ZWNJ/ZWJ
  with them.
- Code-point sorting presented as Bengali order.
- Stop-word lists that delete negation.
- Blank search queries matching everything.
- Delimiter-based prompt "boundaries" for untrusted Bengali/Banglish input.

## 11. Verification checklist

Fixtures must include: a conjunct (ক্ষমা), a decomposed vowel sign, Bengali
digits in a number field, ZWJ/ZWNJ text, ZWSP/BOM contamination, a
danda-terminated sentence, mixed Bengali-English, and Banglish input.
Assert: NFC round-trip stability and idempotence; grapheme counts;
truncation never splitting a conjunct; digit conversion both ways and
allowlist validation rejecting Arabic-Indic/superscript digits; collation
order differing from code-point order where it should; search matching
across normalisation (and digit scripts, if claimed) and returning nothing
for blank queries; storage round-trip on utf8mb4/UTF-8 with the verified
collation.
