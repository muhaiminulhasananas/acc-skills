---
name: jules-brief
description: "Phase 1 of jules — use when a Jules task is about to be briefed: decide whether Jules fits the task at all, detect the GitHub repository and branch, gather repository context, write a tight task brief, pick the CLI or API access path, and get the user's approval before any session is created. Do NOT use to create a session — this phase ends at approval."
---

# Brief (Jules, Phase 1)

Turn "have Jules do X" into a brief that Jules can execute without guessing — or stop here with a plain reason when Jules does not fit.

## Inputs

- The user's task in their own words.
- The working directory, if the task names a local repository.

## Steps

1. **Run the fit check first.** Refuse Jules and say why when any of these holds: the repository is not on GitHub; the user wants the work now in this chat; the task needs live discussion while it runs; the task touches secrets, credentials, production data, or deployment settings. Offer the direct alternative in the same reply (do the work here, or use a coding skill).
2. **Detect the repository and branch.** Run `git remote get-url origin` and `git branch --show-current` in the working directory. Parse `owner/repo` from the remote URL. When the directory is not a git repository, or the remote is not GitHub, ask the user for `--repo owner/repo` and the branch instead of guessing.
3. **Confirm the repository is connected.** Run `jules remote list --repo` when the CLI is installed, or ask the user to confirm the repository shows as connected at https://jules.google.com. When it is not connected, stop and tell the user to connect it there — the skill cannot connect a repository by itself.
4. **Check memory for project context.** Run `muse.memory_search` for the repository name and the task area. Carry forward what the user already decided: for ExampleApp, Kotlin, streaks and badges, prayer tracking, Simple Mode blocking as default; for ShopExample, the example-city-first rollout and the fashion → medicine → gadget-accessories order. Memory outranks a web guess.
5. **Gather repository context for the brief.** Collect: the current branch, the files the task touches (list them by path), the last 5 commit messages (`git log --oneline -5`), the files changed in the last 3 commits (`git diff --name-only HEAD~3`), and the `AGENTS.md` in the repository root when one exists. When no `AGENTS.md` exists, note that gap in the brief instead of inventing project conventions.
6. **Decide the access path.** Use the CLI when it is installed and logged in. Use the API when the run is headless or the CLI is absent. When neither path is ready, tell the user exactly which step is missing: install the CLI (`npm install -g @google/jules`, with their approval) and run `jules login`, or supply a Jules API key through the secure credential flow. Never ask the user to paste a key in chat.
7. **Decide the automation mode and plan approval.** Default to manual pull (no auto PR) and `requirePlanApproval: true` for any task that changes app logic, data handling, or user-facing behaviour. Use `AUTO_CREATE_PR` only when the user asked Jules to open a PR. Use plan approval `false` only for mechanical tasks (docs, comments, lint fixes) the user named as mechanical.
8. **Write the task brief.** Keep it under 300 words: goal in one sentence, the exact files or area, the behaviour that must hold after the change, the tests or checks that prove it, and the explicit exclusions (files and behaviours Jules must leave alone). Put repository context on separate lines: `branch=`, `recently modified=`, `recent commits=`. Save the brief to `~/workspace/jules-sessions/<slug>-brief.md`.
9. **Get approval before dispatch.** Show the user the brief, the repository, the branch, the automation mode, and the plan-approval setting. Create nothing until the user approves that exact text.

## Return contract

Return to the coordinator:

- `fit:` yes or no, with the one-line reason when no.
- `repo:` `owner/repo`, `branch:` the branch name.
- `access_path:` cli or api, and what is missing when neither is ready.
- `automation_mode:` manual or AUTO_CREATE_PR; `plan_approval:` true or false, with the reason.
- `brief_file:` the path of the saved brief.
- `brief_text:` the full brief text as approved.

## Rules

- Never invent a repository, branch, or file path. A value that was not read from git, the CLI, or the user is marked unknown, never filled in.
- Never include a secret, token, password, or production value in the brief.
- Never dispatch from this phase. This phase ends at approval.
