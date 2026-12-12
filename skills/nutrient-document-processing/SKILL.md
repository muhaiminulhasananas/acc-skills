---
name: nutrient-document-processing
description: Process documents with the Nutrient DWS Processor API — convert between PDF/Office/HTML/image formats, extract text and tables, OCR scans, redact PII, watermark, sign, and fill PDF forms via multipart instructions, or through its MCP server. Use when a task calls for Nutrient specifically or needs these document operations at API scale.
---

# Document processing with the Nutrient DWS API

Nutrient's Processor API is a commercial service: one endpoint,
`https://api.nutrient.io/build`, takes a multipart POST containing the input
file(s) plus an `instructions` JSON field describing parts, actions, and the
desired output. Review their terms and pricing before building on it, and
check current docs — action names and options evolve.

## Before you send anything

- **Key handling:** read the API key from an environment variable
  (`NUTRIENT_API_KEY`) or secret store; never hardcode it, commit it, or put
  it in a URL. Rotate it if it ever appears in a log.
- **Data sensitivity:** uploading a document sends it to a third party. For
  contracts, IDs, medical or financial records, confirm that is authorized
  for this data class; prefer local tooling when it is not. Redaction, in
  particular, means the *unredacted* original left your machine — sometimes
  that defeats the purpose.
- **Idempotence and cost:** conversions are billable operations. Cache results
  keyed by input hash + instructions instead of re-converting on every retry,
  and make retries safe by writing output to a temp file and renaming only on
  success (a failed call can leave an error body where your PDF should be —
  check HTTP status and content type before trusting the file).

## The instructions shape

```bash
curl -X POST https://api.nutrient.io/build \
  -H "Authorization: Bearer $NUTRIENT_API_KEY" \
  -F "report.docx=@report.docx" \
  -F 'instructions={"parts":[{"file":"report.docx"}]}' \
  -o report.pdf
```

- `parts`: inputs in order — `{"file": "name"}` for uploads, `{"html": "page.html"}`
  for HTML-to-PDF. Multiple parts merge into one output.
- `output.type`: omit for PDF; use `docx`, `xlsx`, `text`, etc. for other
  results (e.g. PDF tables → `xlsx`, PDF → plain `text`).
- `actions`: transformations applied along the way (below).

Supported inputs span PDF, the Office formats (DOCX/XLSX/PPTX and legacy),
ODT/RTF, HTML, and common images — confirm the exact list in current docs
before promising a format.

## Operations worth knowing

**OCR** a scan into a searchable PDF. Specify the language (ISO 639-2 codes
like `eng`, `deu`, `jpn`, or full names) — wrong language is the top cause of
garbage OCR:

```json
{"parts":[{"file":"scan.pdf"}],
 "actions":[{"type":"ocr","language":"eng"}]}
```

**Redact** by preset (`social-security-number`, `email-address`,
`credit-card-number`, phone, date, url, IP/MAC, zip, VIN…) or by regex for
your own identifier formats. Verify redaction by extracting text from the
result and searching for the sensitive strings — a black box drawn over
still-present text is not redaction, and only the extraction check proves
which one you got.

**Watermark** with text, size, opacity, rotation — for drafts and
confidentiality marking, not as a security control.

**Sign** (`{"type":"sign","signatureType":"cms"}` for a self-signed CMS
signature). A self-signed signature proves integrity, not identity; if the
workflow needs legally meaningful signing, that is a certificate/identity
question to settle before choosing options.

**Fill forms** by field name:
`{"type":"fillForm","formFields":{"name":"…","date":"2026-02-06"}}`.
Inspect the form's actual field names first; silently unmatched fields are a
common failure, so verify the filled output contains the values.

## MCP alternative

For agent tool integration there is an MCP server
(`@nutrient-sdk/dws-mcp-server`, configured with the API key and a sandbox
path via environment). The same data-sensitivity and key-handling rules
apply; the sandbox path should be a dedicated working directory, not a home
directory.

## Workflow

1. Classify the document (sensitivity, format, size) and confirm API use is
   authorized for it.
2. Build instructions; test on a small representative file first.
3. Check status, then verify the output semantically: page count, extracted
   text spot-check, table shape, form values present, redactions actually
   gone.
4. Store output with a name that records the transformation; keep the
   original untouched.

## Pitfalls

- Trusting the output file because curl exited 0 — error JSON saved as
  `.pdf` is the classic.
- OCR without a language, or with the wrong one.
- Assuming visual redaction removed the underlying text.
- Re-uploading the same document in a retry loop, paying each time.
- Putting the API key in shell history, scripts, or CI logs via `set -x`.

## Verification gate

Output opens in its target format, content checks pass (text/tables/fields/
redaction as applicable), original preserved, key nowhere in artifacts or
logs, and the transformation is reproducible from the recorded instructions.
