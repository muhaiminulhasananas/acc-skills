---
name: startup
description: "Take a startup from idea to investor-ready: scout competitors' weak points from their own reviews, size the market (TAM/SAM/SOM with sourced inputs), build the 36-month financial model (runway, breakeven, unit economics), write the 9-section business plan, and design the 10-slide pitch deck — one shared data model, every number traced to a file. Use when the user says 'I have a startup idea', 'build my financial model', 'size my market', 'who are my competitors', 'write my business plan', 'make my pitch deck', 'how long will the money last', or before a loan or investor application. Do NOT use for investor outreach, term sheets, legal advice, or a task that is not about a startup."
---

# Startup (Muse)

One skill that takes a startup from an idea to an investor-ready pack: the competitors' weak points, the market size, the 36-month model, the business plan and the pitch deck. Every phase reads and writes the same files, so a number fixed in one place flows everywhere — and a number that disagrees between files gets flagged, never silently kept.

## The shared data model

One folder per startup, under the task folder: `<task-folder>/startup/`

| file | what |
| --- | --- |
| `config.json` | the startup (name, one-liner, sector, stage, geography, raise, instrument, currency, unit) and the founder (name, email, address) |
| `assumptions.json` | the model's inputs: price, take rate, per-order costs, customers, CAC, payroll, opex, one-offs, raise, use of funds |
| `market.json` | TAM, SAM, SOM, their sourced inputs, and cited facts |
| `competitors.json` | each rival's rating, ratings, low-review themes, weak point, pricing note |
| `reviews/<app_id>.json` | the reviews read (date, stars, title, text; no reviewer names) |
| `model.json`, `model.csv` | the 36 monthly rows, the summary, the unit economics |
| `plan.json`, `plan.md` | the nine sections (text, pitch, points, team, tagline) and the built plan |
| deck | the 10-slide deck, built with the artifact tools |

## The pipeline — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Competitor scout | `skills/competitor-scout/SKILL.md` | Rivals' weak points from their own reviews, with evidence counts |
| 2. Market sizing | `skills/market-sizing/SKILL.md` | TAM top-down, SAM bottom-up, SOM with a stated reason, sourced inputs |
| 3. Financial model | `skills/financial-model/SKILL.md` | 36-month model: runway, breakeven, peak burn, unit economics, use of funds |
| 4. Business plan | `skills/business-plan/SKILL.md` | The 9-section plan, numbers pulled from the other files, checks run |
| 5. Pitch deck | `skills/pitch-deck/SKILL.md` | The 10-slide deck from the plan, linted (35 words a slide max) |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the startup's data-folder path + full task context (subagents don't inherit context). Phases 1 and 2 run in parallel (they don't depend on each other); phases 3, 4 and 5 run in order — the plan needs the model, market and competitors files, and the deck needs a plan whose checks pass. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## First steps (coordinator)

1. Ask the founder for the basics up front: startup name, one-liner, sector, stage, geography, raise, instrument, founder name and email, currency, unit (what one order/sale is called).
2. Create `<task-folder>/startup/` and write `config.json` from those answers. Never keep an example startup's numbers — every value is the founder's own.
3. Dispatch phases 1 and 2 in parallel, then 3, 4 and 5 in order.
4. If the user only asked for one phase (just the model, just the deck), run that phase only — but it reads the files the earlier phases write, so say plainly which inputs are missing and fill them first.

## Rules that never bend

- **Every number traces to a file.** A figure in the plan or the deck must exist in `config.json`, `assumptions.json`, `market.json`, `competitors.json` or `model.json`. Never invent a number, a statistic or a review.
- **Never promise funding.** Projections come from the founder's own assumptions — say so wherever revenue or runway is shown. Not investment advice. Investors decide.
- **Never change an assumption to hit a target** without saying so and getting the founder's yes. Show the bad months as clearly as the good ones.
- **Guesses are labelled guesses.** An assumption without a source says "assumption: <why>" next to it.
- **The team lists real people** with their real roles. Never invent a co-founder or advisor.

## What this skill is not

- It does not find investors or send outreach — that is a different job (investor research and outreach).
- It does not read term sheets or give legal advice — for a loan agreement, a SAFE or a contract, use the legal-review skill.
- It does not replace the founder's judgment: the model is a plan, not a forecast, and it is only as honest as its inputs.
