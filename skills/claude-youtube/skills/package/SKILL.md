---
name: claude-youtube-package
description: Phase 4 of claude-youtube — build or review a copy-paste-ready SEO metadata package (titles, description, tags, chapters, hashtags), write the thumbnail brief with A/B variants, and review hooks against the retention rules.
---

# Package (Claude YouTube, Phase 4)

The pre-publish advisory gate: produce the metadata package, grade a draft package, and brief the thumbnail — so the creator pastes a checked package instead of guessing. The skill advises and writes the package text. The user pastes it and publishes it himself; the skill applies nothing.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Topic / target keyword | Yes | Primary keyword the video should rank for |
| Channel niche | Yes | Content category |
| Target audience | Yes | Who the video is for (demographics, skill level, intent) |
| Video content summary | Yes | What the video covers — key points and structure |
| Draft title / description / tags | No | When reviewing a draft instead of building from scratch |
| Secondary keywords | No | Additional keywords to weave in |
| Video length | No | Approximate duration (drives chapter planning) |
| Video title (chosen) | For the thumbnail brief: yes | The chosen title or top candidate |
| Visual style | No | Existing brand style (colours, face prominence, text style) |

## References to load

- `references/benchmarks.md` — title length data, chapter impact, hashtag limits, thumbnail CTR by niche
- `references/growth-playbook.md` — SEO rules, retention and hook rules, information-split rule, thumbnail A/B rules
- `references/policy.md` — misleading-metadata suppression, originality check

## Steps

1. **Load the references.** Read `references/benchmarks.md`, `references/growth-playbook.md`, and `references/policy.md` in full before generating any output.
2. **Analyse the keyword.** Identify the primary keyword, 3–5 secondary keywords, and 2–3 long-tail variations. Record the search intent (informational, navigational, transactional) with the reason.
3. **Check the SERP context.** Use `browser.search` for the primary keyword plus "youtube" and read the top results. Record the title patterns and lengths of the top 5 ranking videos and whether small creators appear among them. When the search returns nothing usable, write `[SERP unavailable]` and proceed on the playbook rules alone.
4. **Write 3 title variants.** Variant A search-optimised (keyword in first 40 characters), Variant B browse/curiosity-driven (keyword present but not leading), Variant C hybrid. Every title is 60–100 characters. Run each title through the honesty check in `references/policy.md`: the title promises only what the content summary says the video delivers. A title that fails is rewritten or dropped with the reason recorded. Recommend one variant with a one-sentence justification tied to channel size and niche.
5. **Write the description.** Maximum 5,000 characters. Structure: first 150 characters carry the primary keyword plus the hook; timestamps/chapters next; 200–350 word body with the primary keyword 2–4 times and secondary keywords woven in naturally; resources with real links only (never a placeholder link); CTA; 3–5 hashtags at the bottom, never in the title. Record the character count and keyword counts.
6. **Generate tags.** 10–15 tags in priority order, total under 500 characters, starting with the exact target keyword. Tags cover misspellings and disambiguation only where they apply — never unrelated tags, never stuffing.
7. **Write chapters.** Minimum 3 chapters, starting at 0:00, each at least 10 seconds, with keyword-rich labels drawn from the content summary.
8. **Select hashtags.** 3–5 hashtags, most specific first, broadest last. Never more than 15 — exceeding 15 makes YouTube ignore all of them.
9. **Build the thumbnail brief.** Analyse the chosen title first: record what information the title already communicates, then specify what the thumbnail must add — never duplicate the title. Write the primary brief (focal point and position, expression when face-based, text overlay of maximum 3 words, colour palette with hex codes, composition, negative space, mobile legibility at 168×94px). Create 3 A/B variants, each changing exactly one meaningful variable from the primary concept. Run the synergy check: title handles X, thumbnail handles Y, no overlap. Set the CTR target from the niche benchmark in `references/benchmarks.md`. The brief is text only — the skill generates no image. Hand image generation to the media pipeline or a designer.
10. **Review the hooks (when a script outline is supplied).** Grade the first 30 seconds against the retention rules: grab in 0:00–0:05, promise in 0:05–0:15, stakes in 0:15–0:30, target 70%+ retention at 0:30. Name each drop-off risk with its timestamp and the fix. Never open with a greeting ("Hey guys welcome back") — flag it as a failure when present. Hand full hook writing to youtube-agent-skill phase 1.
11. **Validate the package.** Run `python3 ~/.claude/skills/youtube-automation/scripts/metadata_check.py` against the package when that script exists and the package is in a file it can read; otherwise check the limits by hand (title ≤100 chars, description ≤5,000, tags ≤500, hashtags ≤15, chapters ≥3 starting 0:00). Record the validation result in the output.
12. **Compile the pre-publish checklist.** One checkbox per item: title length and keyword position, description keyword in first 25 words, chapters present, tags within limit, hashtags within limit, thumbnail brief complete, cards/end screen planned, audience setting and category chosen, originality check passed.

## Output template

```markdown
## Upload Metadata Package: "[Working Title]"

**Target keyword**: [keyword] — Intent: [informational/navigational/transactional]
**Secondary keywords**: [...] | **Long-tail**: [...]
**SERP context**: [top-5 title patterns observed + date, or SERP unavailable]

### TITLE OPTIONS (3 variants)
| Type | Title | Chars | Keyword position |
|------|-------|-------|------------------|
| Search-optimised | [...] | [N] | [chars X–Y] |
| Browse-optimised | [...] | [N] | [chars X–Y] |
| Hybrid (recommended) | [...] | [N] | [chars X–Y] |
**Recommendation**: Use [type] because [reason].
**Honesty check**: [passed — title promises only what the video delivers / failed item + rewrite]

### FINAL DESCRIPTION (copy-paste ready)
```
[First 2 lines — keyword in first 25 words, hook]
TIMESTAMPS: 0:00 [chapter] / [MM:SS chapter] ...
[Body 200–350 words]
RESOURCES: [real links only]
CONNECT: [real links only]
ABOUT THIS CHANNEL: [1–2 sentences]
#hashtag1 #hashtag2 #hashtag3
```
**Character count**: [N] / 5000 | **Primary keyword appears**: [N] times

### TAGS ([N] chars / 500)
[tag 1, tag 2, ... in priority order]

### HASHTAGS
[#tag1 #tag2 #tag3 — most specific first]

### CHAPTERS
0:00 [label] / [MM:SS label] ...

### THUMBNAIL BRIEF
**Title communicates**: [...] | **Thumbnail must add**: [...] | **Information split**: [title X, thumbnail Y]
**Primary brief**: focal point [...], expression [...], text overlay "[max 3 words]", palette [hex + role], composition [...], mobile legibility at 168x94px [...]
**A/B variant 1**: [one variable changed + what it tests]
**A/B variant 2**: [one variable changed + what it tests]
**A/B variant 3**: [one variable changed + what it tests]
**CTR target**: [niche benchmark % from references/benchmarks.md]

### HOOK REVIEW (when a script outline was supplied)
| Timestamp | What happens | Retention risk | Fix |
|-----------|-------------|----------------|-----|
**Verdict**: [hook passes / fails — reason]

### CARDS & END SCREENS
Cards at ~20% and ~70% of video length → [linked video + reason] | End screen final 20 seconds → [video suggestion + subscribe element]

### PUBLISH SETTINGS
Day/time: [day, date, time, timezone] | Audience: [made for kids: yes/no] | Category: [...] | Language: [...]

### PRE-PUBLISH CHECKLIST
- [ ] [item] — [status]
**Validation**: [metadata_check.py result or hand-checked limits]
**Originality check**: [passed — no competitor title copied / item rewritten + differentiation angle]
```

## Return contract

Return to the coordinator: the filled output template above, the recommended title in one line, and the list of any titles or claims that failed the honesty check. The package text is copy-paste ready; the skill never claims it was applied.

## Quality criteria

- Every title is 60–100 characters with the keyword position recorded; the recommended title is justified by channel size and niche.
- The description keeps the primary keyword in the first 25 words and the total under 5,000 characters; no placeholder links appear anywhere.
- Tags total under 500 characters and contain no unrelated terms.
- Chapters number 3 or more, start at 0:00, and carry keyword-rich labels.
- Hashtags number 3–5 and never exceed 15.
- The thumbnail brief adds information the title does not carry; each A/B variant changes exactly one variable.
- The hook review names a timestamp and a fix for every risk it flags.
- The validation result and the originality check are recorded in the output, not assumed.
