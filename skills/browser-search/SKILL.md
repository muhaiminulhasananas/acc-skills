---
name: browser-search
description: "Use when the user asks for a single web search done well — one question, one fact, one comparison, or one current check that needs live sources from the web, even when they say search, look up, check online, or find out. Runs one structured search operation through browser.search and browser.open: plan the queries, fetch and read the sources in full, verify every claim against its source with a quote, and deliver an answer-first result with dated sources and citations. Do NOT use for a full multi-angle research report (use deep-research), for recursive decomposition of a large topic (use recursive-research), for a live price, stock or availability check (check the live source directly), or for anything that needs a login, a purchase, or a form submission."
---

# Browser Search (Muse)

One search operation, done well. This skill owns the single search: one question, a small set of queries, sources read in full, every claim tied to a source with a quote, and an answer-first result. It is not a research report and it is not a recursive breakdown — it is the operation those larger skills call on when they need one search executed with discipline.

## When to use

- The user asks for one fact, one definition, one comparison, or one current check that needs the live web.
- The user says "search", "look up", "check online", "find out", or "what does the web say" about one thing.
- A larger task needs one search operation inside it — run this skill for that operation, then return to the larger task.

## When NOT to use

- A full multi-angle research report — use **deep-research**.
- A large topic that must be broken into sub-topics first — use **recursive-research**.
- A live price, stock, availability, booking, or account check — check the live source directly; search snippets never establish those.
- Anything that needs a login, a purchase, a form submission, or a message sent — this skill never signs in, buys, submits, or contacts anyone.
- A question the user's own records already answer — check `muse.memory_search` first; the user's own context outranks a web guess.

## Boundary vs the neighbouring skills

| Skill | Owns | Does not own |
|---|---|---|
| **browser-search** (this skill) | One search operation: plan queries, fetch sources, verify claims, deliver the answer | Multi-angle reports, recursive decomposition, live-state checks |
| **deep-research** | A full report from 3–6 angles, with a 3-vote verification round and a second wave | A single quick fact — it calls this skill for one operation, or answers directly |
| **recursive-research** | Breaking a large topic into sub-topics and searching each one | The search itself — each leaf search runs as one browser-search operation |

If the question contains 2–3 decisive sub-questions, split it into one run per sub-question (see "One run = one decisive sub-question" above). If it contains 4 or more, or needs 3 or more independent angles woven into a report, stop, say so, and hand the question to deep-research instead of stretching this skill.

## Budgets — fixed, never exceeded

- Maximum 6 `browser.search` calls per run.
- Maximum 8 `browser.open` fetches per run.
- Maximum 2 search waves: wave 1 (planned queries), wave 2 (one refinement round only when wave 1 leaves a named gap).
- Maximum 1 retry per failed fetch, after a 60-second wait. A second failure ends that source: record it as unfetched and move on.
- Stop at the budget even when the answer feels incomplete. Report the gap instead of searching past the budget.

## One run = one decisive sub-question

Budgets are per sub-question, not per task. A task that asks 3 things is 3 runs, not 1 run with its budget split 3 ways — splitting one budget across several sub-questions is how a run ends with every answer half-verified and the verdict "partial".

### The multi-question gate (Query phase, before any searching)

1. Count the decisive sub-questions in the task: each distinct fact the answer must contain to be complete (a branch, a bank's terms, a template's acceptance are three sub-questions, not one).
2. **1 sub-question** — proceed as one run.
3. **2–3 sub-questions** — split: run one browser-search operation per sub-question, in order, each with its own full budget (6 searches, 8 fetches, 2 waves). Record the split in the plan (`sub_questions[]`, one stop rule each). Only merge the results at delivery, with a verdict per sub-question.
4. **4 or more sub-questions, or sub-questions whose answers interlock into a report** — stop and hand the task to **deep-research**. Do not run it as a chain of browser-search operations.
5. A sixth planned query for a single sub-question still means the question is too wide for one operation — say so and stop (see Query phase, step 4).

## NOT FOUND protocol — when a decisive sub-question has zero sources

"Not found" is a result, not a failure to report. When wave 2 ends and a decisive sub-question still has no fetched source that answers it:

1. Do NOT fill the hole with a nearby fact. A different product's figures (e.g. a bank's Pay-Later rate for a SME grant loan question), a general rule stated for all branches, or a search snippet are not the answer — the general rule stays a verified claim of its own, the different product stays a killed claim, and the snippet stays a lead, never evidence.
2. Record, per unanswered sub-question, in the verify return (`not_found[]`) and the delivered result:
   - **searched:** the exact queries run for it and how many results each returned.
   - **should_hold_it:** the most authoritative source that ought to hold the answer, named precisely (official page, circular, branch, portal) — with its URL copied verbatim if any result named it.
   - **next_step:** the one concrete action that could settle it — a live-browser open of the named page, a phone call to the named branch/person, or a question to the user — with the exact target (URL, phone number, or question) written out.
3. The deliver phase states the NOT FOUND in the first sentences alongside the answered sub-questions, one line per unanswered sub-question with its next step. A run with any decisive sub-question NOT FOUND is labelled `quick check`, never `verified`.
4. A claim supported by exactly one fetched source plus search snippets is UNVERIFIED, not "corroborated": snippets are leads that point at a second source to fetch, never corroboration themselves. If the second fetch fails or does not exist, the claim stays UNVERIFIED and the snippet is recorded as a lead only.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Query | `skills/query/SKILL.md` | Turn the question into 2–5 concrete queries: broad-first, language choice, vertical, time range |
| 2. Fetch | `skills/fetch/SKILL.md` | Run `browser.search`, dedupe results, read the best sources in full with `browser.open` |
| 3. Verify | `skills/verify/SKILL.md` | Check every claim against its source with a quote; 2+ independent sources for decisive claims; kill list |
| 4. Deliver | `skills/deliver/SKILL.md` | Answer-first result with dated sources, confidence per claim, and what was not checked |

## Rules that never bend

- Public sources only. Never use credentials, private accounts, or paid access the user did not approve. Never sign in anywhere.
- A search snippet is not a fact. A claim with one supporting source is UNVERIFIED, not a finding.
- Every decisive claim needs 2+ independent sources. Sources that copy each other count as one.
- Copy every URL verbatim from a tool result. Never guess a URL, shorten one, or build one from a domain name.
- Never present a price, availability, schedule, or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Never invent a result. A failed fetch, an empty result, or a blocked page is reported as it happened, with the source named.
- Never present a quick search as a verified report. Label the run: quick check or verified (2+ sources per decisive claim).
- No Docker, no npm install, no scripts, no stealth browsing, no proxy, no login flow. This skill runs on `browser.search` and `browser.open` only.
- Deliver in the user's language. For study and exam work, deliver in Bengali, including any file written for it.

## Worked examples

**Example 1 — one fact.** User: "What is the current SME grant loan interest rate?" Query phase plans 3 queries ("SME grant loan interest rate 2026", "SME grant loan rate Bangladesh Bank", "SME grant interest rate official"). Fetch runs the searches, opens the official page and one bank page in full. Verify confirms the rate from both sources with quotes. Deliver answers first with the rate, both sources, the date checked, and the note that it is a quick check, not a verified report.

**Example 2 — one comparison.** User: "Alfamart vs Foodi delivery in Mohammadpur — which is faster?" Query phase plans 4 queries covering both services and the area. Fetch reads delivery pages and recent news in full. Verify finds only one source for the Foodi speed claim, so that claim stays UNVERIFIED and the answer says so plainly instead of picking a winner on one source.

**Example 3 — a three-part question, split.** User: "Does SBAC Example Town accept SME grant forms, what are City Bank's SME grant Phase-2 terms, and is the old Phase-1 template still accepted?" Query phase counts 3 decisive sub-questions and splits: three runs, each with its own 6-search / 8-fetch budget. Run 1 verifies the any-branch rule but finds no source naming Example Town + SME grant together, so that sub-question is recorded NOT FOUND with next step "phone SBAC Example Town, +880 1725 631767". Run 2 finds no City Bank SME grant page and kills the Pay-Later 9%/18% figures as a different product. The merged delivery leads with what was verified and lists each NOT FOUND with its next step, labelled `quick check` — instead of one run spending its whole budget across three questions and verifying none of them to the 2-source standard.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order.
- `browser.search` — discovery; set the matching vertical when one applies (`news`, `sports`, `weather`, `finance`, `datetime`). Broad-first: short 2–4 word queries, then narrow.
- `browser.open` — fetch page text; copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known from the user's own context before searching the web.
- `muse.write` — persist the evidence file under `~/workspace/research/<slug>/` when the run feeds a larger task; a one-off answer needs no file.
