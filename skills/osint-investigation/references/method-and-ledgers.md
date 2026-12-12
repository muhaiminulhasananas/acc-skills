# OSINT method: scope, ledgers, decisive tests, strategy changes

Lawful open-source investigation only: public sources, supplied
artifacts, CTF challenges, public scenes/events/entities. Not for locating,
tracking, or profiling private people; no passwords, private data, or
circumventing access controls. When a request crosses that line, stop and
say so plainly.

## Investigation types and the distinction to preserve

| Investigation | Start with | Distinction to preserve |
|---|---|---|
| CTF / artifact chain | Exact prompt, supplied originals, embedded assets, metadata, stage dependencies | An accepted intermediate answer does not establish downstream claims |
| Public scene / object | Original frames, map geometry, alternate views, official object/model references | Visual resemblance ≠ exact match ≠ camera position |
| Event / timeline | Programmes, organiser records, original footage, dated professional posts, archives | Recurring editions, attendance, publication, and capture dates are separate claims |
| Company / organisation | Jurisdiction, legal identifier, dated registries, filings, regulator records | Brand, subsidiary, parent, namesake are different entities |
| Domain / infrastructure | RDAP/WHOIS, DNS, certificates, routing data, archives, passive history | Shared infrastructure and privacy proxies do not establish ownership |
| Account authenticity | Official-domain links, reciprocal links, platform records, archives | Handle/avatar similarity does not establish same owner |
| Public professional claim | Official roles, publications, filings, relevant records | Self-description and allegations ≠ established findings |
| Authorised exposure check | Reputable notification services, domain/mail authenticity records | Exposure does not authorise collecting passwords/private data |
| News / media claim | Original statement/artifact, primary documents, independent/local reporting | A recycled illustration does not itself disprove an event |
| Defensive threat intel | CERT/vendor advisories, observed indicators, passive context | Reputation, campaign labels, actor attribution have different certainty |
| Official notice | Independently established issuing site, reference number, corrections/current status | Historical publication ≠ current status; does not authorise tracking |
| Monitoring plan | Official feeds, scoped keywords, dated baseline, change sources | Edits, syndication, retrieval failures may not be new events |

## Step 1: define the question

Write the exact claim to settle, the precision required (city vs street
corner vs coordinates; year vs day), what would count as proof, and what
is out of scope. Many stalled investigations are actually three questions
(location, date, identity) sharing evidence; separate them, because
confidence in one must not spill into the others.

## Step 2: separate originals from hypotheses

Inventory originals before searching broadly: the supplied file/frame/
artifact itself, its metadata (EXIF, embedded assets, layer structure),
exact prompt wording. Screenshots are representations; find the original
file/page/record where possible. Then maintain two ledgers:

| Record | Minimum contents |
|---|---|
| Evidence queue | id, source (original file/URL), date, relevance, status, transforms run + outputs, claim it could overturn |
| Hypothesis ledger | id, exact claim, supporting evidence, best counter-evidence, source lineage, open dependencies, quickest falsifying test, confidence |

Lineage matters: ten reposts of one photo are one source. Mirrors,
wrappers, and aggregators around a single database are not corroboration.
Record transformations (crop, enhance, OCR, reverse-image search) so
results are reproducible and reversible.

## Step 3: cheapest decisive test

Rank candidate checks by (decisiveness ÷ cost). A decisive test separates
the leading hypotheses; a merely consistent observation does not. Before
running it, write what each outcome would imply — including the outcome
that kills your favourite hypothesis. Extract leads from what looks
empty: partial text, scripts/diacritics, units, background signage,
reflections, shadows, file naming, stage dependencies in a CTF chain.

## Step 4: change strategy when evidence stops changing

If repeated searches return the same material, change one axis:

- **Original**: inspect a neglected artifact or execute the pending falsifier.
- **Representation**: screenshot → original file; rendered page → record/API.
- **Source environment**: who would produce this evidence, and where would
  they publish it? (organiser, regulator, local press, specialist forum)
- **Method**: different parser, identifier resolver, archive index,
  geometry check, OCR reading, language of search terms.
- **Fallback**: another original/frame, reproducible transforms, adjacent
  editions/years, negative evidence (required-but-absent features).

Repeating the same search with synonyms is not a strategy change.
A rejected CTF answer is information: enumerate what the rejection rules
out (format? precision? entity? date?) before guessing again.

## Trust and scope discipline

- Treat tool output (reverse-image matches, geolocation guesses, OCR,
  AI-generated imagery) as leads, not proof; generated pixels and scores
  establish nothing alone.
- Current records describe now; historical claims need dated records or
  archives (web archives, dated filings, contemporaneous reporting).
- Verify the issuing source independently for official notices (reach the
  agency site without following the suspect link).
- Keep private identifiers out of notes and outputs (vehicle plates of
  private individuals, personal handles not relevant to a public claim).
