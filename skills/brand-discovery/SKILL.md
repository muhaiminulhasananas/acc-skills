---
name: brand-discovery
description: Run a resumable, multi-session brand identity interview across purpose, positioning, audience, personality, voice, narrative, and founder-versus-company tension, persisting raw answers and synthesis to disk and finishing in a master brandbook. Use when creating or repositioning a brand, briefing designers/writers, or making implicit founder knowledge explicit.
---

# Brand Discovery

Founders usually *know* their brand; they just can't say it in a form a designer or writer can use. This interview extracts that knowledge over several sessions and leaves behind a brandbook, not a transcript.

## Session discipline

**Open every session by resuming, not restarting.** Look for the module files and `state.json` in the agreed brand directory. Report where things stand in two or three sentences — current module, what's done, what's left — and ask whether to continue there or switch. On a fresh start, confirm brand name, participants, and save location first.

**One question at a time.** Lists produce checklist answers. After each answer: paraphrase briefly, then either probe deeper or close the thread — never drift to the next topic silently.

**Digging tools**, in rough order of use:

- *Laddering* — for every "what", ask why it matters, two to four rounds, until a value surfaces.
- *Five Whys* — for positioning claims, push past the slogan to the root reason.
- *Concrete-example demand* — generic or jargon answers get "give me one real client/story/number".
- *Projective prompts* (once per module, to break plateaus): "If the brand walked into a room, how?"; the obituary test — "closed in five years: what would customers miss, what would you regret not saying?"; the admired-but-wrong peer — "who do you respect but never want to become, and exactly why not?"

**Saturation** is the stop signal: two consecutive probes yielding nothing new means summarise and close. Closing early to reach the brandbook produces shallow output; so does interrogating past saturation.

## Module sequence

Work in order; honour a request to jump, and record the skip in state.

1. **Purpose** — the belief that exists independent of what's sold; values as behaviour; what the brand refuses.
2. **Positioning** — target client, category frame, alternatives (including do-nothing and hire-in-house), unique value, differentiator.
3. **Audience** — one concrete ideal client: trigger, prior failed attempts, desired outcome in their words, fears, disqualifiers.
4. **Personality** — archetype and its shadow, three natural adjectives, the anti-personality, how clients should *feel*.
5. **Voice** — admired and hated copy samples, habitual and banned phrases, tone shifts by context (sales page vs error message vs proposal).
6. **Narrative** — unpolished founding story, the conflict that made the brand necessary, transformation, invitation; distil a one-sentence trueline.
7. **Founder vs company** — who clients actually buy, what breaks if the founder steps back, where each brand should invest over 3–5 years.
8. **Synthesis** — reconcile all modules into the master brandbook (below).

Templates for each module file: [references/module-templates.md](references/module-templates.md).

## What gets written, and when

After each module closes, write two things before moving on:

- **Module file** with `## Raw` (verbatim quotes, stories, examples — exact language, attributed) and `## Synthesis` (your interpretation, 2–3 candidate formulations, open questions, contradictions). Keeping these separate is what makes later synthesis trustworthy.
- **`state.json`** checkpoint: session id, output path, completed modules, in-progress module, next module, participants, timestamp. On finishing synthesis, mark it completed and clear in-progress, or the next session will treat a finished brandbook as unfinished.

Confirm to the user after each save: module saved, next module named.

## Multiple founders

Interview separately first — collective sessions anchor everyone to the loudest voice. Store per-person answers under `founders/<slug>.md` (validate slugs: alphanumerics and hyphens only; reject path separators and `..`; keep output paths inside the project). When all founders finish a module, run a reconciliation pass: convergences, divergences, and "productive tensions" worth a group workshop rather than a forced compromise.

## The brandbook (synthesis)

Reconcile, don't concatenate. It must commit to: the Why and refusals; positioning statement and owned white-space; ideal-client portrait and disqualifier; personality/archetype with shadow; voice statement plus three draft checks; trueline and story arc; founder/company boundary; a table of module-to-module tensions and how each was resolved; deferred questions; 3–5 concrete next actions.

## Verification gate

- [ ] Every synthesis claim traces to Raw material
- [ ] Contradictions are resolved or explicitly deferred — none silently dropped
- [ ] Positioning names a real alternative it beats
- [ ] Voice section would let two writers sound like one person
- [ ] `state.json` reflects reality; brandbook marked complete

## Pitfalls

Starting without reading state; multi-question barrages; synthesis before saturation; group-first multi-founder work; treating this as a one-sitting questionnaire; paraphrasing in Raw (destroys the founder's actual language, which is often the best copy).

## Deep reference

Read [`references/interview-playbook.md`](references/interview-playbook.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
