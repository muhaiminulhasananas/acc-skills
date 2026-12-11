---
name: kaggle-skill
description: "Use when the user asks to find a Kaggle dataset, read a Kaggle notebook or competition, analyse data from Kaggle, enter a Kaggle competition, or build a model from Kaggle data. Trigger phrases: 'Kaggle dataset', 'find data on Kaggle', 'Kaggle competition', 'read this Kaggle notebook', 'Titanic competition', 'download this Kaggle dataset'. Do NOT use for a dataset that is not on Kaggle, for a live leaderboard or submission-status check that needs a signed-in account, or for any download, upload, or submission that needs a Kaggle API key — those need the user to create the key himself first."
---

# Kaggle Skill (Muse)

Work with Kaggle — find datasets, read notebooks, run analyses, enter competitions — grounded in what Muse can actually do here, with no Kaggle account connected and no Kaggle API key in this workspace.

## Authentication reality — read first, never skip

- There is **no Kaggle API key here** and the `kaggle` CLI is **not authenticated** (verified 2026-11-16: the `kaggle` Python package is not installed in this VM).
- **Unauthenticated work that works:** finding datasets, competitions, notebooks, and models on public Kaggle pages with `browser.search` / `browser.open`; reading public notebook and discussion pages; analysing a dataset file the user already downloaded and uploaded here, with local Python (`muse.exec`, pandas).
- **Authenticated work that does NOT work until the user acts:** downloading a dataset or competition file through the Kaggle API / CLI, downloading a private dataset, uploading a notebook, submitting to a competition, reading a private leaderboard. Those need a Kaggle API token, created by the user himself in his Kaggle account (Settings → Account → API → Create New API Token, which downloads `kaggle.json`). the user creates it; Muse never asks for it in chat, never pastes it, never stores it in a skill file, and never claims an authenticated call ran when it did not.
- **Gate rule:** before any phase that needs the API, check for the key's presence with `ls ~/.kaggle/kaggle.json` or `kaggle datasets list` in `muse.exec`. If the check fails, stop that phase, report exactly which command failed and what the user must do, and complete every unauthenticated part first. Never retry an authentication failure more than twice, and never invent a download, a score, or a leaderboard position.

## When to use

- the user names a Kaggle dataset, competition, notebook, or model and asks for it to be found, read, summarised, or analysed.
- the user uploads a dataset file (CSV, Parquet, ZIP) and asks what is in it or what model to build from it.
- the user asks to enter a competition or prepare a submission file.

## When NOT to use

- The data is not on Kaggle — use `csv-data-summarizer` for a plain local CSV, `deep-research` for a sourced investigation, `statistical-analysis` for a statistics question with no Kaggle source.
- the user asks for a live leaderboard position, a submission score, or account state — those need his signed-in Kaggle account; report that the live check needs him, and give the exact public page to open.
- the user asks Muse to log in as him, create a Kaggle account, or paste a token — refuse that step and offer the manual steps instead.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. Phase 1 runs first on every task; phases 2–4 run only when the task needs them.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Discover | `skills/discover/SKILL.md` | Find the dataset, competition, notebook, or model on public Kaggle pages; record exact slugs, URLs, licence, size, and usability |
| 2. Profile | `skills/profile/SKILL.md` | Profile a dataset file the user supplied: schema, row counts, missing values, target distribution, leakage risks |
| 3. Analyse | `skills/analyse/SKILL.md` | Read top public notebooks, run a local baseline analysis, report findings with reproducible code |
| 4. Compete | `skills/compete/SKILL.md` | Read competition rules and evaluation, build a submission file locally, verify its format, hand the user the exact submit steps |

## Return contract (per phase)

- Discover returns: `primary` (slug, URL, licence, size), `fallback`, `auth_needed`, and the path of `discover.md`.
- Profile returns: `rows`, `columns`, `missing_top3`, `target`, `leakage`, and the path of `profile.md`.
- Analyse returns: `notebooks` (up to 5, with approach and reported score), `patterns`, `baseline`, and the paths of `analyse.md` and `baseline.py`.
- Compete returns: `metric`, `deadline`, `submission` (path, row count, header), `verified`, `auth`, `submit_steps`, and the path of `compete.md`.
- The final answer to the user repeats the primary slug, the licence, the baseline metric or submission status, and what was not checked, with the file paths.

## Budgets

- Discover: at most 6 `browser.search` queries and 6 `browser.open` reads. Stop at 6 and report what was found.
- Profile: at most 3 analysis scripts; each script reads the file once and writes its report to disk.
- Analyse: at most 5 public notebooks read in full; at most 2 baseline models.
- Compete: at most 2 submission-format verification runs; zero submissions sent by Muse — the user submits.

## Rules that never bend

- Never claim a download, a score, a leaderboard rank, or a submission happened unless a tool result in this run shows it.
- Never paste, request, or store a Kaggle API key, `kaggle.json` contents, or any password or token in chat, in a file, or in a command.
- Never upload a dataset, notebook, or submission to Kaggle, and never send an email or message on the user's behalf, without his explicit approval for that exact action.
- Respect dataset licences and competition rules: report the licence and the rules as read on the page; never use a dataset in a way its licence forbids, and never share competition test labels.
- Evidence lives on disk (`~/workspace/kaggle/<slug>/`), not in chat alone. Every phase writes its return file there before the next phase starts.
- If the user's task is study or exam work, deliver the explanation in Bengali (Bengali script), matching his standing preference for exam preparation.

## Worked examples

**Example 1 — find a dataset.** the user: "Find a Kaggle dataset on Dhaka air quality." Discover searches Kaggle's public dataset pages, opens the top 3 candidates, and returns a table with slug, rows, columns, licence, and last update, plus the exact URL of the best match. No download is attempted, because no API key exists here.

**Example 2 — analyse an uploaded file.** the user uploads `titanic-train.csv` and asks what predicts survival. Profile reports 891 rows, 12 columns, 177 missing ages, and the survival rate by sex and class, written to `~/workspace/kaggle/titanic/profile.md`. Analyse then runs one logistic-regression baseline locally and reports its cross-validated accuracy with the exact code path.

**Example 3 — enter a competition.** the user: "Enter the Titanic competition." Discover records the competition slug `titanic`, the evaluation metric (accuracy), and the submission format (`PassengerId,Survived`). Compete builds `submission.csv` locally, verifies it has 418 rows and the required header, and hands the user the exact steps to upload it on kaggle.com — Muse does not submit it.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `browser.search` — discover public Kaggle pages; short 2–4 word queries first.
- `browser.open` — read a public Kaggle page in full; copy URLs verbatim from tool results, never guess them.
- `muse.exec` — run local Python analysis on a file the user supplied; check `kaggle` CLI presence with `which kaggle` before any CLI claim.
- `muse.read` / `muse.write` — persist phase returns under `~/workspace/kaggle/<slug>/`.
- `artifact` tools — deliver the final report as a document only when the user asked for a file.
