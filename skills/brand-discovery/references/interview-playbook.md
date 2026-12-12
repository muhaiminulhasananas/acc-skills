# Brand discovery — interview playbook (deep reference)

Companion to SKILL.md and module-templates.md. The method in full: session
protocol, interview discipline, the eight modules with their frameworks and
prompts, state persistence, multi-founder reconciliation, synthesis, and
quality checks. Goal artifact: `90_SYNTHESIS.md`, a master brandbook that
can brief designers, writers, and collaborators without the founder in the
room.

## When this applies

Creating a brand, repositioning one, or making implicit identity explicit;
work expected to span days/weeks; several founders/stakeholders needing
individual interviews before reconciliation; a structured repeatable method
wanted instead of an ad-hoc chat; existing documentation scattered or
founder-dependent. Not for a one-off name/logo tweak — that is a design task,
not discovery.

## Session-start protocol (every activation, before any question)

1. Look for prior progress: module files + `state.json` in the project's
   brand-identity directory.
2. Fresh start: confirm brand name, participants, and save location, then
   begin at Module 10.
3. Resuming: read the in-progress module file, scan its Raw section so you
   do not re-ask settled ground.
4. Report in 2–3 sentences: current module, status, what remains. Ask
   "continue here, or switch?" — honour jumps, record skips in state.

Starting without reading state is the cardinal anti-pattern: it discards all
continuity from prior sessions.

## Interview discipline

1. **One question at a time.** Never a list — lists produce checklist
   answers, not insight.
2. After each answer: short paraphrase (proves listening, lets them correct)
   → one deepening probe, or close the thread if saturated. Never move on
   silently.
3. **Laddering:** for every "what" answer ask "why does that matter to you?"
   until a core value surfaces — typically 2–4 rungs.
4. **5 Whys** for beliefs/positioning claims: push to the root assumption.
5. **Thin-answer detection:** generic, jargon-heavy, or vague ("quality",
   "synergy", "passionate") → ask for a concrete example, a story, a number,
   a named client. Adjectives without evidence are placeholders.
6. **Projective techniques**, once per module to break a plateau:
   - "If the brand were a person, how would they walk into a room?"
   - Brand obituary: "If it closed in five years, what would people say was
     lost?"
   - Competitive contrast: "Name a peer you admire but would never want to
     become — what exactly would you avoid?"
7. **Saturation signal:** two consecutive probes yield nothing new → module
   is done. If they still yield, it is not done, however long it has taken.
8. End of module: write the module file with `## Raw` (verbatim quotes and
   examples — the founder's words, not your polish) and `## Synthesis`
   (interpretation + three candidate formulations varying register and
   specificity), then update `state.json`.

Record contradictions as data, not errors: a tension between modules is
exactly what synthesis must resolve explicitly.

## Module sequence and frameworks

Complete in order; each module feeds the next.

| File | Module | Frameworks |
|---|---|---|
| `10_purpose-why.md` | Purpose / Why | Sinek Golden Circle, Lencioni |
| `20_positioning.md` | Positioning | Dunford, Moore template |
| `30_audience-niche.md` | Audience & niche | Baker, ICP |
| `40_personality-archetype.md` | Personality & archetype | Mark & Pearson 12 archetypes, J. Aaker 5 dimensions |
| `50_voice-tone.md` | Voice & tone | voice guidelines / spectrum |
| `60_narrative-story.md` | Narrative / story | Neumeier trueline, story arc |
| `70_founder-tension.md` | Founder vs organisation brand | Enns |
| `90_SYNTHESIS.md` | Master brandbook | Kapferer prism, Aaker system |

### 10 Purpose / Why
Raw: core belief (why this exists); the behavioural How — values in action,
not poster slogans ("we answer support ourselves" beats "customer-first");
what the brand refuses to be or do; founder quotes strong enough to become
internal anchors. Synthesis: 2–3 candidate Why formulations; multi-founder
contradictions; how the Why constrains/enables positioning (bridge to 20).
Probe: "What would you keep doing if it stopped being profitable?" and
"What have you turned down because of this belief?" — refusals are evidence.

### 20 Positioning
Raw: target client (role, company type, situation); category as clients
currently solve the problem; differentiator vs alternatives *in that
category*; what the client cares about most; competitive alternatives
including "do nothing" and "hire in-house"; phrases/metaphors the founder
uses naturally. Synthesis: Dunford-style positioning statement, alternative
framings (vary category or differentiator), open questions, tensions with
Module 10 flagged for Module 90. Moore template as cross-check: "For
[target] who [need], [brand] is a [category] that [benefit]; unlike
[alternative], we [differentiator]." If the differentiator also describes
every competitor, it is table stakes, not positioning.

### 30 Audience & niche
Raw: ideal client as a specific person, not a segment; trigger situation;
what they tried before and why it fell short; success in *their* words;
fears/avoidance; worst-fit clients and why; real past-client stories.
Synthesis: ICP table (role/title, organisation type & size, trigger,
primary pain, desired outcome, budget signal, red-flag/disqualifier);
psychographic portrait in 2–3 sentences (how they think, what they value,
what they distrust); niche hypothesis — smallest viable market the brand
could credibly own; segments to test if primary/secondary is ambiguous;
threads to reconcile with Module 20. Worst-fit answers are as valuable as
ideal-fit: they define the boundary that makes positioning sharp.

### 40 Personality & archetype
Raw: walk-into-a-room answer; archetype instinct among the 12 and why; three
adjectives used naturally; an admired brand/figure the brand must NOT become
(and specifically what to avoid); one whose register it aspires to; how
clients should *feel* (not think). Synthesis: primary archetype + shadow
(what it risks becoming, what keeps it honest); J. Aaker scores 1–5 with
evidence per dimension — Sincerity, Excitement, Competence, Sophistication,
Ruggedness; three behavioural guidelines derived from the archetype;
tensions with Module 50. A score without cited evidence is a guess — send it
back for an example.

### 50 Voice & tone
Raw: admired copy with source; disliked copy and what is wrong with its
register; words/phrases used constantly; words actively avoided; how it
should sound on a sales page vs an error message vs a proposal; "we always… /
we never…" statements. Synthesis: voice spectrum positions (Formal↔Casual,
Serious↔Playful, Distant↔Warm, Conventional↔Irreverent, Minimal↔Expressive,
each 1–5 with notes); one-paragraph voice statement a writer can internalise;
tone matrix by content type (homepage headline, case study, proposal,
error/apology, social) with an example phrase each; the three checks every
draft must pass. Voice is constant, tone flexes by context — the matrix is
where that distinction becomes usable.

### 60 Narrative / story
Raw: founding story unpolished (what happened, when, why this); the conflict
that made the brand necessary; the world when the work succeeds; a client
story that illustrates it; brand-obituary answer; the invitation — what
clients are asked to do or believe. Synthesis: Neumeier trueline ("[Brand]
is the only [category] that [unique claim]"); story arc table (Context →
Conflict → Resolution → Invitation); brand as guide, client as hero — what
the *client* achieves; tensions with Modules 20/10. If the trueline's claim
is not defensibly "only", weaken the claim or sharpen the category until it
is true.

### 70 Founder vs organisation brand
Raw: is the founder personally known, how; do clients buy founder or
organisation (evidence, not instinct — win/loss reasons, referral wording);
what happens if the founder steps back; founder's personal-brand wishes in
3–5 years; what the organisation brand must do independently; where
founder-brand has been asset vs constraint. Synthesis: current vs target
(3-year) position on the founder↔institution spectrum; what the founder
brand owns and keeps; what the organisation must own independently;
transition-plan sketch if moving institutional; risk if nothing changes;
threads for Module 90.

## State write protocol

After each module saturates/completes, write two things:
- Module file at `modules/{moduleFile}` — full Raw + Synthesis.
- `state.json` checkpoint: `completedModules`, `inProgressModule`,
  `nextModule`, `lastUpdated` (plus recorded skips).
Confirm aloud: "Module X saved. State updated. Next: Y."

Terminal module: before writing `90_SYNTHESIS.md`, set
`inProgressModule: "90_SYNTHESIS.md"`, `nextModule: null`; after writing, add
it to `completedModules` and set `inProgressModule: null` — leaving it
populated makes a future session treat the finished brandbook as in
progress. Confirm: "Brandbook complete. All modules saved."

## Multi-founder mode

Interview founders individually first — collective discussion first creates
anchoring bias and hides disagreement. Each founder's answers go to
`founders/{participant}.md`. Validate inputs before writing: participant
names alphanumeric + hyphens only (reject `/`, `\`, `..`, special chars);
`moduleFile` against the enumerated 10–90 sequence; `outputPath` absolute
and inside the project directory (reject relative paths and `..` escapes).
After all founders finish a module, run reconciliation: summarise
convergences and divergences in the module file, flag "productive tensions"
for a group alignment workshop — do not silently average conflicting answers
into mush.

## Synthesis (Module 90) structure

1. The Why (10) 2. Positioning (20) 3. Audience (30)
4. Kapferer prism — Physique, Personality, Culture, Relationship,
   Reflection, Self-image — plus Aaker brand system summary (40)
5. Voice & tone summary (50) 6. Narrative assets (60)
7. Founder/organisation boundary (70)
8. Tensions resolved: table of module-vs-module conflicts and how each was
   settled (and by whom)
9. Open questions deferred, with owners
10. Practical next steps

Raw section in 90 holds only material gathered during synthesis itself.

## Anti-patterns and quality gate

- Starting without reading state; multiple questions at once; synthesis
  before saturation; skipping multi-founder reconciliation; treating it as
  one-shot (rushing to 90 in one conversation yields shallow output).
- Synthesis that introduces claims absent from Raw sections — traceability
  check: every brandbook assertion cites a module.
- Voice/personality described only in adjectives, no example phrases or
  behavioural guidelines.
- Positioning whose differentiator fits all competitors; ICP with no
  disqualifier; trueline that is not true.
- Deferred questions without owners; tensions "resolved" by omission.

Follow-ups: competitive-platform analysis scopes the competitor set after
positioning exists; a dedicated brand-voice profile can deepen Module 50
from source texts. Worked mini-example: a founder says "we're premium"
(thin) → ladder: "why does premium matter?" → "clients who haggle churn and
blame us" → projective contrast names a discount peer they refuse to resemble
→ Raw captures the quote, Synthesis candidate: "priced to filter for clients
who value outcomes over hours" — evidence-backed, usable in Modules 20/30.
