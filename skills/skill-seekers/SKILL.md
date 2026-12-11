---
name: skill-seekers
description: "Use when a task needs a skill that is not already local, when the user asks to find a skill for a job, compare candidate skills, or adopt the best skill for a task — seek candidate skills locally and on GitHub, score them on a fixed rubric, detect conflicts with skills already installed, and adopt the winner as a Muse-native skill. Do NOT use when the task already names its skill, when a local skill already covers the job, or for a trivial one-line question with no reusable workflow behind it."
---

# Skill Seekers (Muse)

Seek out, evaluate, and adopt skills for a task — find the candidates, compare them on evidence, pick the best, and turn the winner into a Muse-native skill. The method adapts the GitHub original `yusufkaraaslan/Skill_Seekers` (15,324 stars, v3.9.0, read 2026-11-16): that tool converts documentation sites, GitHub repos, and PDFs into skills with automatic conflict detection, across 18 source types and 22 export targets. This skill keeps its seek → read → conflict-check → build spine and rebuilds it for Muse: no CLI to install, no pip package, no API key, no export target — the output is one validated local skill, grounded in Muse's real tools.

## When to use

- A task needs a skill and no local skill covers the job.
- The user asks "find a skill for X", "which skill should I use for X", or "is there a skill that does X".
- Two or more candidate skills exist and the best one must be chosen on evidence, not on star count.
- A skill found elsewhere must be checked against the local inventory for duplicates and trigger collisions before it is adopted.

## When NOT to use

- The task already names its skill — load that skill instead.
- A local skill already covers the job — use it; seeking adds nothing.
- A trivial one-line question, a single search, or a single file read — answer directly.
- Routing a whole multi-part task to skills and apps — that is skill-router's job; skill-seekers is the seek-and-adopt engine skill-router calls when a part has no local skill.

## Boundaries — read before dispatching

- **vs find-skills:** find-skills is the user-facing finder — it answers "find a skill for X" by searching local first, then the ecosystem (skills.sh, `npx skills find`, GitHub), vetting on a fixed rubric, and presenting a shortlist of at most 3 for the user to approve before anything is acquired. Skill-seekers is the task-driven engine behind a skill gap: it is usually called by skill-router, not by the user browsing. It adds what find-skills does not do — a head-to-head comparison with one deciding criterion, conflict detection in four classes (exact duplicate, partial overlap, trigger collision, dependency gap), and a four-way decision (ADOPT / USE-LOCAL / BUILD-FROM-SCRATCH / DEFER) that adopts without an approval round-trip. Rule of thumb: the user asking to find a skill → find-skills; a task that needs a missing skill adopted so the work can proceed → skill-seekers.
- **vs skill-router:** skill-router orchestrates a whole task — it splits the task into parts, routes each part, checks apps, and hands the work over. Skill-seekers handles one part's skill gap: seek, evaluate, compare, adopt. Skill-router calls skill-seekers; skill-seekers never routes a task, never checks app connections, never runs the task itself.
- **vs skill-creator:** skill-creator is the build rulebook (how a skill file is written and validated). Skill-seekers decides *which* skill to build and *why*; the adopt phase then follows skill-creator's rules to build it.
- **vs skill-scanner:** skill-scanner audits skills already installed for safety and quality. Skill-seekers evaluates candidates *before* adoption. A candidate that fails this skill's safety gate never reaches skill-scanner's queue.

## The loop

1. **Seek** — local inventory first, then GitHub and the web. At most 5 candidates reach evaluation.
2. **Evaluate** — read the top 2 candidates' SKILL.md in full, score every candidate on the fixed rubric.
3. **Compare** — head-to-head pick, conflict detection against the local inventory, adopt decision.
4. **Adopt** — build the winner as a Muse-native skill per skill-creator's rules, validate it, check discoverability.
5. **Hand over** — report the pick, the score, the validation result, and the next step for the task in one line each.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. Do not poll for results — results arrive as handoffs.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Seek | `skills/seek/SKILL.md` | Local-first search, then GitHub + web; at most 5 candidates with real star counts |
| 2. Evaluate | `skills/evaluate/SKILL.md` | Read top 2 in full, safety-scan, score every candidate on the fixed rubric |
| 3. Compare | `skills/compare/SKILL.md` | Head-to-head pick, conflict detection, adopt / use-local / build-from-scratch / defer |
| 4. Adopt | `skills/adopt/SKILL.md` | Build the Muse-native version, validate, discoverability check |
| 5. Hand over | `skills/handover/SKILL.md` | One-line pick + score + validation report, next step for the task |

## Fixed budgets — no phase exceeds these

- GitHub search: at most 3 queries per task. Web search: at most 3 queries per task.
- Candidates carried to evaluation: at most 5. Candidates read in full: top 2 only; the rest are scored from README + frontmatter and marked as read-partial.
- HTTP 429 / rate limit: hard stop for that provider at that moment. Back off 2–4 minutes, retry once or twice. Still unreadable → report PENDING RE-RESEARCH with the exact calls tried and the exact errors, and stop. A skill adopted without its original read in full is never reported as complete.
- Token discipline: never pad the candidate list, never score a file that was not read, never claim a result that was not run or seen.

## Scoring rubric — 0–5 per criterion, 30 total

| # | Criterion | 5 means |
|---|---|---|
| 1 | Fit | Covers the task's job and names its triggers; no unrelated jobs bundled in |
| 2 | Method | Deterministic steps, checklists, verification gates, structured return schemas |
| 3 | Muse fit | Grounded in Muse's real tools; no Claude Code-only mechanics (`claude -p`, hooks, slash commands) |
| 4 | Maintenance | Updated in the last 12 months; stars and forks are a tiebreak only, never the score |
| 5 | Safety | No credentials, tokens, network exfiltration, deletion, or obfuscation in the files read |
| 6 | Conflict | No duplicate of a local skill; any overlap is named with a fix (rename triggers, split scope) |

A candidate scoring 0 on Safety is rejected outright, whatever its total. The winner is the highest total; a tie goes to the higher Muse-fit score, then to the more recently updated repo.

## Conflict classes (from the original's conflict detection)

- **Exact duplicate** — same job as a local skill → reject the candidate, use the local skill.
- **Partial overlap** — shared triggers or a shared sub-job → adopt only the non-overlapping part, or narrow the new skill's scope in writing.
- **Trigger collision** — same trigger phrase, different job → rewrite the new skill's description triggers before adoption.
- **Dependency gap** — needs an app, key, or paid access the user lacks → record the gap, decide DEFER, never promise the skill works without it.

## Worked examples

**Example 1 — a missing skill, clear winner.** Task: "build a dashboard from my CSV file". Seek finds no local skill that turns a CSV into a dashboard (`csv-data-summarizer` covers summarising, not dashboards). GitHub returns two dashboard skills; evaluate reads both SKILL.md files in full and scores them 26 and 19. Compare picks the 26-point skill — no conflict with any local skill, no missing dependency. Adopt builds it Muse-native, validates, and hands over: "Adopted csv-dashboard (26/30, Skill is valid!), ranked #1 for 'dashboard from CSV' — ready to run on your file."

**Example 2 — no usable original.** Task: "find a skill that watches my fridge and orders milk". Seek returns 3 candidates; all three score below 12, two need paid APIs the user lacks, one is a job-board skill misread by the search. Compare decides BUILD-FROM-SCRATCH is wrong too — the job is a one-off with no reusable workflow — so the decision is DEFER with a plain-language note: no skill fits, the work is done directly with the tools at hand, and nothing is built to fill a gap that is not there.

## Rules that never bend

- **Local first.** Always check `~/.claude/skills/` on disk plus `muse.skill_search` before looking anywhere else. The inventory is live: re-read it at run time, never trust a cached list.
- **GitHub is research-only.** Read through the GitHub connector, or clone to /tmp for reading and delete the clone after. Never install a package, never copy a file from GitHub into `~/.claude/skills/`, never run the original's CLI or its `--agent-cmd` with an arbitrary command. The original's `.env.example` shows it expects API keys for LLM enhancement; this skill needs none and never asks for one.
- **Safety scan before adopting.** Read the candidate's files; scan for credentials, tokens, network calls, deletion, exfiltration, obfuscation. Suspicious → STOP, report what looked off and where, adopt nothing.
- **Never claim what was not run or seen.** A star count comes from the search result in front of you; a score comes from a file you read; a validation comes from `quick_validate.py` output. A claim with no source behind it is marked UNVERIFIED, never stated as fact.
- **No performance number is claimed for this skill.** It is stronger by method — fixed budgets, a scored rubric, conflict detection, verification gates — not by a measured multiple. The original's "99% faster" and "3,900+ tests" claims are its own marketing; this skill repeats neither.
- **Approval before any outward action.** Seeking and evaluating send no email, message, or post and connect no app. If adoption needs the user to connect an app or provide a key, say so and stop at the gap — never connect it, never ask for a password or token in chat.
- **Best output is the goal.** The skill is a means to a better task result, never the deliverable. When a candidate is adopted, report it in one line, then the task proceeds.

## Tool map (Muse)

- `muse.skill_search` — local inventory search; `muse.exec` with `ls ~/.claude/skills/` — the live inventory on disk.
- GitHub connector (`/opt/hatch/bin/github call-read-tool`, tools `search_repositories`, `search_code`, `get_file_contents`) — candidate search and full reads, read-only.
- `browser.search` / `browser.open` — web discovery when GitHub search returns nothing usable; copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known about the task and the user's stack before seeking outside it.
- `subagent.spawn` — one agent per phase, brief = the sub-skill file path + full task context.
- `muse.write` / `muse.edit` — the adopt phase writes the new skill files; `python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py` — validation gate.

## Communicating with the user

Explain in plain language, in the user's language — Bengali script in chat for the user. Report one pick at a time: name, score, what it does, validation result. Never narrate the candidate list, the search queries, or the scores of rejected candidates unless asked. The user sees the pick, not the plumbing.
