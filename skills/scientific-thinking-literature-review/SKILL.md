---
name: scientific-thinking-literature-review
description: Conduct a systematic literature review — question framing, search planning across databases, screening with explicit criteria, data extraction, thematic synthesis, citation verification, and a reproducible search log. Use when a body of academic or technical literature must be found, screened, synthesized, and cited.
---

# Literature Review

Use this when the task is to find, screen, synthesize, and cite a body of academic or technical literature: building a systematic, scoping, or narrative review; synthesizing the state of the art for a research question; finding gaps, contradictions, or future-work directions; preparing citation-backed background sections for papers or reports; or comparing evidence across peer-reviewed papers, preprints, patents, and technical reports. The discipline that separates a review from a reading list is reproducibility — another person, given your protocol and log, should land on the same corpus.

## Pick the review type first

| Type | What it is | Fit |
|---|---|---|
| Narrative | Broad synthesis, lighter protocol | Orientation, background sections |
| Scoping | Maps concepts, methods, and evidence gaps | Exploratory questions, "what exists?" |
| Systematic | Predefined protocol, reproducible search, explicit screening and exclusion, flow counts | Publication, clinical or policy claims |
| Meta-analysis | Systematic review plus quantitative effect aggregation | Comparable effect sizes across studies |
| Rapid evidence summary | Systematic methods with explicit, labelled shortcuts | Time-boxed decisions |

Ask the user which level of rigor is needed. If unspecified, default to a scoping review for exploratory work and a systematic review for publication or clinical claims. State the type and its limits up front; never dress a narrative review in systematic clothing, and never claim systematic rigor without a reproducible protocol.

## Workflow

### 1. Define the question

Convert the prompt into a searchable research question before touching a database. For clinical or biomedical work use PICO: **Population, Intervention or exposure, Comparator, Outcome**. For technical work use the analogue: system or domain, method or intervention, comparison baseline, evaluation metric. Write inclusion and exclusion criteria now, before searching — criteria invented after seeing results, to exclude inconvenient studies, invalidate the review.

### 2. Plan the search

Create the protocol before collecting sources: databases to search, date range, languages, publication types, inclusion criteria, exclusion criteria, and the exact search strings per database (controlled vocabulary plus free-text synonyms, adapted to each database's syntax).

Minimum useful database set:

- **PubMed** — biomedical and life-sciences literature.
- **arXiv** — CS, math, physics, quantitative biology, and preprints.
- **OpenAlex, Semantic Scholar, or Crossref** — broad cross-field academic discovery.
- **Domain-specific sources** where relevant: clinical-trial registries, patent databases, standards bodies, official technical documentation.

Do not use a single database for a broad claim unless the scope is explicitly limited to that database. Decide deliberately about grey literature and preprints: in fast-moving fields, include them or explicitly exclude them with a stated reason.

### 3. Search and log evidence

Keep a search log that makes the review reproducible — every search, including ones that returned nothing useful:

```markdown
| Database | Date searched | Query | Filters | Results | Export |
| --- | --- | --- | --- | ---: | --- |
| PubMed | 2026-05-11 | `("CRISPR"[tiab] OR "Cas9"[tiab]) AND "sickle cell"[tiab]` | 2020:2026, English | 86 | PMID list |
| arXiv | 2026-05-11 | `CRISPR sickle cell gene editing` | q-bio, 2020:2026 | 9 | BibTeX |
```

Save raw IDs, URLs, DOIs, abstracts, and notes separately from the final prose, so the evidence layer can be audited without unpicking the narrative. Search snippets are discovery aids, never evidence.

### 4. Deduplicate

Deduplicate in this order, strongest identifier first:

1. DOI
2. PMID or arXiv ID
3. Exact title
4. Normalised title plus first author and year

Keep the version of record when a preprint and a published version collide, and record how many duplicates were removed — the count feeds the flow reconciliation.

### 5. Screen sources

Screen in stages: title, then abstract, then full text. At abstract stage, when in doubt, include for the full-text check; false exclusions are unrecoverable, false inclusions cost one read. For systematic work record exclusion reasons at full-text stage, using a fixed vocabulary:

- wrong population
- wrong intervention
- wrong outcome
- not primary research
- duplicate
- unavailable full text
- outside date range

Dual independent screening is the systematic ideal; if screening solo, say so in the limitations.

### 6. Extract data

Use a structured extraction table, one row per included study:

```markdown
| Study | Design | Population/Data | Method | Comparator | Outcome | Key finding | Limitations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Author Year | RCT/cohort/review/etc. | sample or corpus | method | baseline | measured outcome | result | caveat |
```

For technical papers include dataset, benchmark, metric, baseline, and reproducibility notes (code/data availability, seeds, compute). Extract what the paper shows in its methods and results, not what its abstract claims — abstracts overstate, and key papers must be read beyond the abstract.

### 7. Synthesize

Group evidence by theme rather than summarising papers one by one. Useful lenses: strongest evidence; conflicting evidence; methodological weaknesses; population or dataset limits; recency and replication; practical implications; unanswered questions. Where studies conflict, explain why — design, population, era, measurement — instead of vote-counting ("7 of 10 studies found…") without quality weighting; that is not synthesis. Report effect sizes with uncertainty where available, and do not omit negative or conflicting findings.

Separate claims by confidence:

- **High confidence** — replicated, high-quality evidence across sources.
- **Medium confidence** — plausible but limited by sample, method, or recency.
- **Low confidence** — early, speculative, single-source, or weakly measured.

### 8. Verify citations

Before finalising, for every reference: verify the DOI, PMID, arXiv ID, or official URL resolves; check author names and publication year against the source; confirm the paper actually makes the claim it is cited for; mark preprints as preprints; distinguish reviews from primary evidence; check for retractions or corrections. Never mix preprints, reviews, and primary studies without labelling them, and never list references that are never used (citation stuffing).

## Output template

```markdown
# Literature Review: <Topic>

Generated: <date>
Review type: <narrative | scoping | systematic | meta-analysis>
Search window: <dates>
Databases: <list>

## Research Question
## Search Strategy
## Inclusion and Exclusion Criteria
## Evidence Summary
## Thematic Synthesis
## Gaps and Limitations
## References
## Search Log
```

## Worked micro-example

Question: "Does X improve Y in Z?" → PICO framing fixes population Z, intervention X, comparator (usual care / prior method), outcome Y with its measurement. Protocol names two-plus databases, a date window with justification, and strings combining controlled terms and synonyms. Log shows hits per database; dedup by DOI removes the overlap; title/abstract screening drops clearly off-question records; full-text exclusions each carry one reason from the fixed list; extraction rows carry numbers, not adjectives; synthesis groups by outcome variant and flags the one contradictory trial and its design difference; confidence labels separate the replicated finding from the single small study. Flow counts reconcile at every stage.

## Edge cases

- **Empty or near-empty corpus** — report it as a finding (a genuine gap), widen one protocol dimension at a time (date, then synonyms, then databases), and log each widening; do not silently broaden.
- **One dominant lab or dataset** — flag concentration risk; apparent replication may share data or authors.
- **Preprint later published with different results** — cite the version of record, note the change if it affects conclusions.
- **Retracted or corrected paper in corpus** — exclude or annotate, and state which; never cite it as live evidence.
- **Non-English literature material to the question** — language limits are a stated limitation, not an invisible filter.

## Verification gate

- Flow counts reconcile: found − duplicates − excluded = included, at each stage.
- The search log alone reproduces the corpus; criteria predate screening.
- Every reference resolves, metadata matches, retractions checked.
- Spot-checked citations support the exact sentences attached to them.
- Review type, limits, and confidence labels are stated, not implied.
