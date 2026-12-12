# Regex vs LLM Structured Text — Deep Reference

Decision framework, full hybrid implementation (own code), production
metrics, and testing guidance behind the main skill. Applies to
quizzes, forms, invoices, receipts, tables, logs — any structured text
with repeating patterns where cost matters. Core insight: regex
handles 95–98% of regular cases cheaply and deterministically; reserve
LLM calls for the flagged remainder.

## 1. Decision framework

```
Is the format consistent and repeating?
├── Yes (>90% follows a pattern) → start with regex
│   ├── regex handles 95%+ → done, no LLM needed
│   └── regex handles <95% → add LLM for edge cases only
└── No (free-form, highly variable) → LLM directly
```

Refine with three corpus questions: stable anchors (labels,
delimiters, fixed columns)? How bad is a wrong field, and can errors
be detected mechanically (checksums, totals, valid ranges)? Volume ×
per-call cost and latency budget? Detectable errors make cheap
extraction safe; undetectable, expensive errors argue for LLM/human
review regardless of regularity. Pure LLM fits low-volume, wildly
variable documents; pure regex fits rigid formats; most real corpora
are 90%+ regular with a messy tail — build the hybrid.

## 2. Architecture

Source text → regex parser (extracts structure, 95–98%) → text cleaner
(removes markers, page numbers, artifacts) → confidence scorer →
high confidence (≥0.95) direct output; low confidence (<0.95) → LLM
validator → output, with still-failing items going to a human queue,
never silent acceptance. Define the typed schema first (types,
required fields, enums, ranges); both passes target it and share
validation code. Preserve provenance — source span/offsets per value —
so errors are auditable. Log every LLM correction; recurring patterns
become new regex rules, shrinking LLM traffic over time.

## 3. Implementation (own implementation, quiz-shaped example)

```python
import re
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class ParsedItem:
    id: str
    text: str
    choices: tuple[str, ...]
    answer: str
    confidence: float = 1.0

ITEM_RE = re.compile(
    r"(?P<id>\d+)\.\s*(?P<text>.+?)\n"
    r"(?P<choices>(?:[A-D]\..+?\n)+)"
    r"Answer:\s*(?P<answer>[A-D])",
    re.MULTILINE | re.DOTALL,
)
CHOICE_RE = re.compile(r"[A-D]\.\s*(.+)")

def parse_structured_text(content: str) -> list[ParsedItem]:
    items = []
    for m in ITEM_RE.finditer(content):
        choices = tuple(c.strip()
                        for c in CHOICE_RE.findall(m.group("choices")))
        items.append(ParsedItem(id=m.group("id"),
                                text=m.group("text").strip(),
                                choices=choices,
                                answer=m.group("answer")))
    return items
```

Keep regexes readable: named groups, `re.VERBOSE` layout for complex
patterns, one pattern per field with unit tests from real samples.
Anchor on labels, not positions; tolerate whitespace/case variation;
normalize numbers, dates, units at extraction time. Items are frozen —
cleaning/validation return new instances (`dataclasses.replace`),
never mutate parsed objects.

## 4. Confidence scoring

```python
@dataclass(frozen=True)
class ConfidenceFlag:
    item_id: str
    score: float
    reasons: tuple[str, ...]

def score_confidence(item: ParsedItem) -> ConfidenceFlag:
    reasons, score = [], 1.0
    if len(item.choices) < 3:
        reasons.append("few_choices"); score -= 0.3
    if not item.answer:
        reasons.append("missing_answer"); score -= 0.5
    if len(item.text) < 10:
        reasons.append("short_text"); score -= 0.2
    return ConfidenceFlag(item.id, max(0.0, score), tuple(reasons))

def identify_low_confidence(items, threshold=0.95):
    return [f for f in map(score_confidence, items)
            if f.score < threshold]
```

Generalize the signals per domain: anchor found vs inferred, format
validity, cross-field consistency (line items sum to total, end date
after start, answer among choices), coverage of expected fields. No
signal must mean low confidence, not default-high — a scorer that is
always confident because its checks are missing is worse than none.
Tune the threshold on a labelled sample (100–200 documents spanning
the messy tail), reporting per-field accuracy for regex-only,
LLM-only, and hybrid plus cost/latency per 1,000 documents; a
vibes-chosen threshold wastes money or leaks errors.

## 5. LLM validator (edge cases only)

Send the flagged item, its source excerpt (redacted/minimized — never
whole documents with personal data when an excerpt suffices), the
schema, and the deterministic attempt; ask for corrected JSON matching
the schema, or an explicit "correct" verdict. Use the cheapest
adequate model class (Haiku-class is sufficient for validation) with a
small token cap. Instruct "null if absent" — never let the model
invent missing values; nulls on required fields stay low-confidence.
Validate the reply against the schema; retry once with the validation
error, then escalate to human review showing both attempts. Shape:

```python
def validate_with_llm(item, excerpt, client):
    reply = client.messages.create(
        model="<cheapest-adequate-model>", max_tokens=500,
        messages=[{"role": "user", "content":
            "Extract question, choices, answer as JSON matching the "
            f"schema, or reply CORRECT.\nText: {excerpt}\n"
            f"Current extraction: {item}"}])
    # parse + schema-validate reply; return a NEW ParsedItem
```

## 6. Hybrid pipeline

```python
def process_document(content, *, llm_client=None,
                     confidence_threshold=0.95):
    items = parse_structured_text(content)          # 95–98%
    flagged = {f.item_id for f in
               identify_low_confidence(items, confidence_threshold)}
    if not flagged or llm_client is None:
        return items
    return [validate_with_llm(it, excerpt_for(it, content), llm_client)
            if it.id in flagged else it for it in items]
```

Note the excerpt discipline versus sending the whole document per
item: cheaper, faster, and less data exposure.

## 7. Real-world metrics and honest measurement

Production quiz-parsing pipeline, 410 items: regex success 98.0%; low-
confidence items 8 (2.0%); LLM calls needed ~5; cost saving vs all-LLM
~95%; test coverage 93%. Treat these as a shape to reproduce on your
corpus, not a promise: measure per-field accuracy on your labelled
set, and log pipeline health continuously (regex success rate, LLM
call count, correction rate) so format drift shows up as a metric
before it shows up as bad data.

## 8. Best practices, anti-patterns, verification

Do: start with regex even if imperfect (a baseline to improve);
confidence-score programmatically; cheapest LLM for validation;
immutable parsed items; TDD — tests for known patterns first, then
edge cases (malformed input, missing fields, encoding issues, OCR
noise, swapped columns); log metrics; feed corrections back into
rules. Avoid: sending everything to an LLM when regex handles 95%+;
regex on free-form variable text; skipping confidence scoring and
hoping; mutating during cleaning/validation; regexes fitted to the
five samples you looked at; no feedback loop, so the same edge case
pays LLM prices forever. Worked routing: invoice with printed labels
and reconciling total → regex, accepted, provenance `regex`; crooked
scan, total mismatched → LLM re-reads totals region, accept as
`llm-corrected` only if numbers now reconcile, else human review.
Verification gate: labelled-set per-field accuracy meets target with
threshold and costs recorded; every accepted value has provenance;
every low-confidence item has a recorded disposition; adversarial
samples route to LLM/human, never to silent wrong answers.
