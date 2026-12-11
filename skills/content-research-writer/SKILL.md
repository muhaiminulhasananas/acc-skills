---
name: content-research-writer
description: Use when the user asks to research a topic and draft publishable content from it — a blog post, article, newsletter, launch copy, case study, or tutorial — with every factual claim traced to a cited source and a full references list. Triggers on "write a blog post about", "research and draft", "launch copy", "article with sources", "article with references", "write-up with citations", "help me write about". Do NOT use for a single quick fact, a live price or availability check, a one-line rewrite, or publishing or sending anything — publishing always needs the user's explicit approval first.
---

# Content Research Writer (Muse)

Research a topic and draft publishable content from it — with sourced citations on every factual claim. The original (ComposioHQ/awesome-claude-skills, single 14 KB `SKILL.md`, read in full 2026-11-16) is a flat list of writing tips: it shows example citations that look invented ("40% time savings", "Dr. Jane Smith, MIT"), never checks a source, and has no method for proving a claim. This version replaces tips with a deterministic pipeline: brief → research → draft → verify. A claim that cannot be traced to a source read in full never reaches the published draft — it goes to the unverified list, or it is cut.

## When to use

- The user asks for a blog post, article, newsletter, launch copy, case study, or tutorial that needs research behind it.
- The user asks for a write-up "with sources" or "with citations".
- The user has a draft and wants research and citations added to it.
- The user wants ShopExample launch copy or a ShopExample blog post grounded in real market facts.

## When NOT to use

- A single quick fact — answer with `browser.search` directly.
- A live price, stock, availability, booking, or account check — check the live source directly; search snippets never establish those.
- A one-line rewrite or a grammar fix — edit directly, no pipeline.
- Publishing, posting, emailing, or sending the finished piece — this skill drafts. Publishing needs the user's explicit approval first, every time.

## Effort tiers — scale to the piece

| Tier | When | Research | Verification |
|---|---|---|---|
| quick | Short post, newsletter blurb, or launch caption; one narrow claim set | 1 research pass, 3–5 sources | Citation check only (every claim traced, no 3-vote round) |
| standard | The default: a blog post or article needing several sources | 3–4 angles, 2+ sources per key claim | Full claim audit in phase 4; uncited claims moved to unverified |
| deep | Strategic, contested, or high-stakes piece; user asked for exhaustive coverage | 5–6 angles + gap-analysis second wave (max 2 extra passes) | Full claim audit + a critic read of the draft before delivery |

Never run a deep tier on a quick piece. Never present a quick tier as a verified report.

## Phases — one subagent per phase

Every phase brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW. Every phase reads `references/citation-format.md` and follows it exactly.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Brief + outline | `skills/brief-and-outline/SKILL.md` | Intake (topic, audience, goal, length, format, voice, language), research brief, outline with a research flag on every section that needs evidence, effort tier |
| 2. Research | `skills/research/SKILL.md` | Angle research per the deep-research method: broad-first search, sources read in full, source quality tiers, evidence ledger of claim → source → quote |
| 3. Drafting | `skills/drafting/SKILL.md` | Draft section by section from the outline and the evidence ledger only; insert citations inline; hook options; preserve the writer's voice |
| 4. Verify + polish | `skills/verify-and-polish/SKILL.md` | Claim audit (every factual claim traced to a cited source), unverified bucket, final review, pre-publish checklist, publish-ready files |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Budgets (fixed — stop at the cap, report what was not covered)

- Research: max 12 sources read in full per standard-tier piece (6 quick, 20 deep). A source counts only when its page text was read with `browser.open`, not when its snippet was seen.
- Drafting: max 2 full-draft passes (draft + one revision pass). Further changes are targeted edits to named sections, not fresh drafts.
- Verification: every factual claim in the draft gets exactly one audit pass; claims that fail go to the unverified list, they are not re-argued.

## Worked examples

**Example 1 — standard tier, ShopExample launch copy.** User: "Write a launch blog post for ShopExample's example-city rollout, with sources on Dhaka quick-commerce demand." Brief-and-outline fixes the audience (example-city residents and local shop owners), the goal (announce + recruit shops), and the outline, flagging the demand section for research. Research runs 4 angles — Dhaka quick-commerce growth, competitor coverage in example-city, delivery-time expectations, and shop-owner pain points — and returns an evidence ledger; the claim "Alfamart opened its 12th Bangladesh store at Dhaka Uddan on 30 October" traces to the store's own announcement. Drafting writes from the ledger only. Verify-and-polish kills the uncited claim "most Dhaka shoppers prefer 10-minute delivery" (one blog, no primary source) and moves it to the unverified list. The delivered post is in English with a Bengali version offered, since ShopExample copy serves a Dhaka audience.

**Example 2 — quick tier.** User: "Short newsletter blurb: why quick delivery matters, with one or two sources." Brief picks the quick tier: 1 research pass, 3 sources, citation check only. The blurb ships with 2 inline citations and a note that it is a quick check, not a verified report.

**Example 3 — research added to an existing draft.** User pastes a finished draft and asks for citations. Brief-and-outline extracts the draft's factual claims into the outline's research flags; research traces each claim to a source or marks it unverified; drafting inserts citations without rewriting the user's voice; verify-and-polish returns the draft plus the unverified list, and the user decides what to cut.

## Rules that never bend

- Public sources only. Never use credentials, private accounts, or paid access the user did not approve. Never contact anyone on the user's behalf as part of research.
- A search snippet is not a fact. A single source is not proof. A claim with one supporting source is UNVERIFIED, not a finding.
- Every decisive claim needs 2+ independent sources. Sources that copy each other count as one.
- Every factual claim in the draft traces to a cited source, in the format `claim → source → quote` (see `references/citation-format.md`). A claim with no trace goes to the unverified list or is cut — never into the published draft dressed up as fact.
- Never invent a statistic, a quote, or an expert. Never cite a source that was not read in full. Never cite a search result page.
- Read sources in full — don't skim. Replace blog, aggregator, and encyclopedia citations with the primary source behind them. If sources conflict, report both sides with evidence and say which is more credible and why; never paper over uncertainty with confident-sounding prose.
- Never present a price, availability, schedule, or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis.
- Opinion, analysis, and the writer's own voice need no citation — but they must never be written in a way that looks like a sourced fact.
- Evidence lives on disk (`~/workspace/writing/<slug>/`), not in chat alone. Drafting reads from the persisted evidence ledger, never from memory alone.
- A failed step never discards the run — the phase reports what was checked, what failed, and what is unverified, and the run continues with that record attached.
- Say what was not checked. Every delivery ends with the unverified list and a "what I did not check" section.
- Approval before any outward action: never publish, post, email, or send the piece without the user's explicit approval. Drafting is the end of this skill's job.

## File layout per piece

```
~/workspace/writing/<slug>/
├── brief.md          # research brief + outline (phase 1)
├── evidence.md       # evidence ledger: claim → source → quote (phase 2)
├── draft-v1.md       # first draft (phase 3)
├── draft-v2.md       # revised draft, only if a revision pass ran
├── final.md          # publish-ready draft (phase 4)
└── unverified.md     # claims that failed verification + what was not checked (phase 4)
```

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in order.
- `browser.search` — discovery; set the matching vertical when one applies (`news`, `finance`, `datetime`). Broad-first: short 2–4 word queries, then narrow.
- `browser.open` — fetch page text; copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known about the topic from the user's own context before searching the web; the user's own records outrank a web guess. For ShopExample pieces, memory holds the rollout sequence, model, and competitor notes — check it first.
- `muse.read` / `muse.write` — the piece's files under `~/workspace/writing/<slug>/`.
- Artifact tools — write the final piece as a document when the user asked for a file.
- `deep-research` skill — the research half of this skill follows its method; when the research burden grows past this skill's budgets, hand the research phase to deep-research and return with its evidence ledger.
