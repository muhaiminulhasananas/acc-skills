---
name: startup-business-plan
description: Phase 4 of startup — turn the idea into a business plan investors can read: the nine sections (executive summary, problem, solution, market, competition, business model, go-to-market, financial plan, use of funds), written with the founder, with the numbers pulled from the market, competitor and model files. Computes the unit economics and flags empty sections and numbers that disagree between files. Writes plan.json and plan.md.
---

# Business Plan (Startup, Phase 4)

Turn an idea into the document behind a raise. Set up the startup's shared config, lay out the nine sections every investor expects, and — once the founder and the agent have written them — stitch in the numbers the other phases found: the market size, the competitors' weak points, the model's revenue, breakeven and runway. Work out the unit economics and check the whole thing for holes: an empty section, a raise that is one figure in one file and another elsewhere, a use of funds that does not add up, a market share bigger than the market. A plan is a way to think clearly, not a promise of funding: the pack does the work, investors decide.

## Inputs

- `config.json`, `market.json`, `competitors.json`, `model.json` in the data folder. If any of the last three are missing, run the phase that writes them first — the plan's numbers come from files, not from memory.
- The data folder path (`<task-folder>/startup/`).

## The nine sections

Executive summary, problem, solution, market, competition, business model, go-to-market, financial plan, use of funds.

## The unit economics (computed from the model, exactly)

Revenue per order = price x take rate. Contribution per order = revenue per order minus the costs of one order. CAC payback = CAC / (contribution per order x orders per customer a month), in months. LTV = contribution per customer a month / monthly churn. LTV:CAC = LTV / CAC.

## The checks

- **Flags (fix before anyone reads it):** an empty section; a missing market, model or competitors file; a raise that disagrees between `config.json` and the model; a use of funds that does not add up to the raise; a SOM above the SAM or a SAM above the TAM; year 3 GMV above the SOM (the model sells more than the market you said you could win); a `model.json` that no longer matches its own assumptions; a contribution at or below 0.
- **Notes (worth a look):** a number in a section's text that is in none of the files (years and counts of 10 or less are skipped); LTV:CAC under 3x; CAC payback over 12 months; cash that runs out inside 36 months; no breakeven; no tagline, no team, an empty pitch line.

## Steps

1. Write `config.json` if it is missing: startup (name, one-liner, sector, stage, geography, raise, instrument), founder (name, email, company address), brand colours. The founder's email is the founder's own work address — never anyone else's.
2. Write the nine sections into `plan.json` with the founder, one at a time. Plain words, short paragraphs. Give each section a `pitch` (one line, a slide's worth — the deck allows 35 words a slide) and the solution and go-to-market up to 3 `points` each. Add the `team` (real people only) and a `tagline`.
3. Every number written should exist in one of the files; if the founder gives a new number, add it to the right file first (the market inputs, the assumptions).
4. Build the plan: add the computed numbers, the flags and the notes to `plan.json`, and write `plan.md` with the documents skill (key-numbers table, the checks, the nine sections with their tables).
5. Read back the key numbers and every flag and note. Fix the flags (in the file the flag names), then build again until every check passes. Never change a number to silence a check without the founder's yes.
6. Hand off to the pitch-deck phase to turn the plan into the 10-slide deck.

## Rules

- Never promise funding, in the plan or in the chat. Raising money depends on the business; investors decide.
- Projections come from the founder's own assumptions. Say so wherever the plan shows revenue or runway. Not investment advice.
- No invented numbers: every figure traces to a file, and every market input carries its source.
- The team section lists real people with their real roles.

## Return contract

Return to the coordinator: sections written (x of 9), the key numbers, every flag and note (and whether all checks passed), and the `plan.json` / `plan.md` paths.
