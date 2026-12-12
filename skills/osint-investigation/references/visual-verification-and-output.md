# Visual verification, lineage/time/fidelity, convergence, output

## Clue families and discriminators

| Clue family | Useful discriminators |
|---|---|
| Text / writing | Partial words, scripts, diacritics, units, domains, alternate OCR readings |
| Civic / institutional symbols | Exact seal, flag arrangement, agency or transit branding |
| Vehicles / registration systems | Regional format, fleet livery, driving side; omit private identifiers |
| Roads / mobility | Markings, signals, curbs, rails, crossings, drainage |
| Architecture / construction | Façade sequence, roofline, windows, masonry, setbacks, renovation period |
| Furniture / utilities | Lamps, bollards, bins, poles, hydrants, utility cabinets |
| Distinctive objects / public art | Silhouette, damage, plaque position, base, exact morphology |
| Commerce / institutions | Public business fragments, storefront order, institutional design |
| Geography / ecology | Terrain, shoreline, geology, vegetation, seasonal state |
| Light / weather / time | Shadows, sun direction, weather, construction, temporary signage |
| Provenance | credits, frame/border artefacts, first appearance, crop/edit history |
| Negative / relational clues | Required but absent features; impossible adjacency or ordering |

A single family rarely settles location; convergence of independent
families (architecture + transit branding + road markings) does. Weight
discriminators by rarity: a generic lamppost is weak, a distinctive
sculpture with matching damage is strong.

## Verifying visual scenes and geometry

1. Fix camera position/direction hypotheses from vanishing points,
   occlusion order, and relative sizes — then test against map/satellite
   geometry: can this camera, here, see those façades in that order?
2. Check adjacency and ordering: storefront sequence, intersection
   angles, rail/road crossings must be simultaneously satisfiable.
3. Alternate views: street-level imagery from other dates, official
   photos, planning documents. Note capture dates of comparison imagery;
   renovations change façades, signage, and street furniture.
4. Shadow/sun analysis bounds time-of-day and season (shadow direction +
   length vs latitude/date); weather archives bound specific days.
   Treat both as ranges with error bars, not timestamps.
5. Exact-match discipline: same object ≠ same instance (chain stores,
   mass-produced statues, fleet vehicles). Damage, plaque position, and
   surroundings individuate.

## Lineage, time, and fidelity

- Trace media to earliest appearance; cropping/editing lineage explains
  missing context. A recycled photo from an earlier edition/event is the
  classic false confirmation.
- Separate four dates: event date, capture date, publication date,
  retrieval date. Recurring events (annual festivals, conferences) make
  edition identification its own claim: programmes, line-ups, signage,
  and dated professional posts discriminate editions.
- Fidelity: check whether the artifact could be synthetic or composited
  (inconsistent shadows, text rendering, metadata absence is weak
  evidence either way). State the check performed, not just a verdict.
- Conflicting reports: prefer primary documents and independent local
  reporting over aggregation; record the contradiction in the ledger
  instead of averaging it away.

## Converge, reopen, or stop

Conclude when all hold:

- Exact entity, relationship, date, and requested precision are supported.
- Material originals and signalled transformations are processed, or
  their impact is explicitly bounded.
- Support is direct and source dependence understood; the strongest
  credible contradiction has been addressed.
- A deliberate falsification attempt was performed and recorded.
- Contradictions are resolved or explicitly limit the conclusion.

Reopen when new originals appear or a load-bearing assumption breaks.
Stop honestly when evidence is exhausted: report the narrowed candidate
set, what would settle it, and confidence per claim. Provisional results
with honest uncertainty beat a confident guess — never hide contradictions
or withhold the provisional state.

## Output format

```markdown
## Answer (per claim, with confidence)
- Location: … (high) — evidence ids E1, E3
- Date: … (medium; edition confirmed, day bounded to …)
## How it was established
<decisive tests, in order, with outcomes>
## Evidence ledger (summary)
<id, source, date, what it supports/overturns>
## Contradictions and limits
<unresolved items, precision limits, what would change the answer>
## Method note
<transforms/searches performed, so the work is reproducible>
```

## Worked example shape: public-scene location + event date

Frames show a plaza, partial banner, distinctive sculpture, tram tracks.
Hypotheses: three cities with similar plazas. Decisive test: sculpture
morphology + plaque position matches one city's public-art registry
photo; tram livery and track gauge eliminate a second; façade sequence
from the hypothesised camera spot matches map geometry. Location: high
confidence. Date: banner fragment matches the festival's 2023 programme
design, not 2024; weather archive (rain that weekend) and wet pavement
in frame bound the day; publication date of the earliest upload is two
days later and is *not* used as event date. Report location and date
with separate confidences, ledger ids for registry photo, programme PDF,
weather record, earliest upload.

## Anti-patterns

- Theory built around the first distinctive name/number/model guess.
- Counting mirrors/reposts/wrappers as corroboration.
- Repeating searches without changing evidence or testing the anchor.
- Treating current records, generated pixels, tool success, or a match
  score as proof.
- Location confidence spilling into date/identity/event claims.
- Hiding contradictions, abandoning originals, withholding provisional
  results.

Related capabilities: broader research routing, deep background
synthesis, optional search providers, and application security review are
separate skills — passive OSINT does not become active probing.
