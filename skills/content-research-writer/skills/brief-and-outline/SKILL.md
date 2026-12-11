---
name: content-research-writer-brief-and-outline
description: Phase 1 of content-research-writer — turn a writing request into a research brief and an outline with a research flag on every section that needs evidence, plus the effort tier and the writer's voice notes.
---

# Brief + Outline (Content Research Writer, Phase 1)

Turn "write something about X" into a brief and an outline that the research phase can execute without guessing. A vague brief produces a vague draft; this phase removes the vagueness before any searching starts.

## Inputs

- The user's request (topic, any draft or notes they pasted, any sources they named).
- TODAY's date (from the brief — never assume it).
- `~/workspace/writing/<slug>/` — create it; `<slug>` is the kebab-case topic slug (e.g. `shop-example-example-city-launch`).

## Steps

1. **Memory check first.** Run `muse.memory_search` with 2–3 phrasings of the topic.
2. **Record what memory already settles.** The user's own records outrank a web guess. For ShopExample pieces, memory holds the rollout sequence (example-city first, then Gulshan–Banani, then east Dhaka, then Mirpur/Uttara), the model (fashion, then medicine, then gadget accessories; grocery as a starting category), and competitor notes — record these facts so research does not re-prove them.
3. **Ask clarifying questions only when the answer changes the work.** Ask at most 3, and only about: topic/angle, target audience, goal (educate, persuade, announce, recruit), length/format, language (English, Bengali, or both), and voice (formal, conversational, technical). If the request already answers them, ask nothing. Never ask which skill to use.
4. **Fix the effort tier.** quick (short post, blurb, caption; 1 research pass, 3–5 sources), standard (default blog post or article; 3–4 angles, 2+ sources per key claim), or deep (strategic, contested, high-stakes; 5–6 angles + gap-analysis second wave, max 2 extra passes). Record the tier and the reason in the brief.
5. **Capture the writer's voice.** If the user pasted a draft or writing samples, record 3–5 voice notes (sentence length, favourite openers, words they use, words they never use, tone). If there is no sample, record the tone the user named, or "conversational, direct" as the default. Drafting must match these notes; it must not invent a voice.
6. **Write the outline.** Use the template below. Every section that makes a factual claim gets a `[research: <specific question>]` flag naming the exact fact to find — never a bare `[research needed]` with no question. Sections that are opinion, story, or the writer's own experience get `[no research: opinion/story]`. The hook is a line item, not a paragraph yet.
7. **Write `brief.md`** to `~/workspace/writing/<slug>/brief.md` (template below).
8. **Return the handoff** using the return contract below.

## Outline template

```markdown
# Outline: [Title]

## Hook
- [Opening line idea: question / surprising fact / story — mark which facts need a source]
- [Why the reader should care]

## Introduction
- Context and background [research: <question> / no research: <reason>]
- Problem statement
- What this piece covers

## Main Sections
### Section 1: [Title]
- Key point A [research: <question>]
- Key point B [no research: opinion]
- Example / evidence [research: <question>]

### Section 2: [Title]
- Key point C [research: <question>]
- Counter-argument [research: <question>]
- Resolution

## Conclusion
- Summary of main points
- Call to action
- Final thought

## Research To-Do
- [ ] <exact question 1>
- [ ] <exact question 2>
```

## Brief file template (`brief.md`)

```markdown
# Research Brief: [Title]
- slug: <slug>
- date: <YYYY-MM-DD>
- tier: quick | standard | deep (reason: <one line>)
- audience: <who reads this>
- goal: educate | persuade | announce | recruit | explain
- format: blog post | article | newsletter | launch copy | case study | tutorial
- length: <approx words>
- language: English | Bengali | both
- voice notes: <3–5 bullets, or "none supplied — default conversational, direct">
- user-supplied sources: <URLs or "none">
- memory facts already settled: <bullets, each with where it came from>
- out of scope: <what this piece will NOT claim>
```

## Return contract

Return to the orchestrator:

- `brief_path:` the path to `brief.md`.
- `outline:` the full outline text.
- `tier:` quick | standard | deep, with the reason.
- `research_questions:` the numbered list of exact questions from the Research To-Do.
- `voice_notes:` the 3–5 voice bullets.
- `open_questions:` anything the user still needs to answer before research starts (empty when nothing blocks the work).

## Rules

- Never start searching in this phase. Research belongs to phase 2.
- Never write draft prose in this phase. Outline bullets only.
- A research flag without an exact question is a defect — fix it before returning.
- If the user asked for a language, the brief records it and every later phase delivers in that language.
- If the topic is a live fact (a price, a date, an availability), record the check date in the brief and warn the orchestrator that the fact must be re-checked at publish time.
