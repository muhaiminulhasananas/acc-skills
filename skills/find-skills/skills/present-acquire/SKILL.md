---
name: find-skills-present-acquire
description: Phase 4 of find-skills — present the ranked shortlist to the user, enforce the approval gate, then acquire the chosen skill the Muse-native way (or take the no-match path). Runs last on every find-skills task.
---

# Present & Acquire (Find Skills, Phase 4)

Present the shortlist, wait for the user to choose, then acquire — the
Muse-native way. Nothing is installed, built, or added until the user
approves the specific skill.

## Inputs

- The ranked shortlist (max 3) and the killed list from vet-rank.
- Whether the pick is local (already installed) or external (needs
  acquiring).

## Steps

1. **Present the shortlist — one line per skill, plus the facts.**
   For each skill: name, what it does (one line), score, install count
   and stars with the check date, source, and what happens next
   (use it / build a Muse-native version / already installed).
   Include a link to learn more at skills.sh for external skills
   (copied verbatim). Present at most 3. If a popular-looking candidate
   was killed as a copycat or by the scanner, say so in one line —
   that protects the user. Do not narrate the search queries or the
   full killed list.
2. **Local pick: use it directly.** If the chosen skill is already local,
   say so in one line ("already installed — using it") and hand the
   task to that skill (or to skill-router if the task has several parts).
   No install step, no ceremony.
3. **Approval gate — no exceptions.** Ask the user to pick one (or
   none). Never install, build, or add anything before they choose.
   No `-y`, no silent `-g` install, no background acquisition. A "yes"
   to one skill approves exactly that skill — it does not approve the
   rest of the shortlist.
4. **Acquire an external pick the Muse-native way.** Never copy a
   Claude Code skill into `~/.claude/skills/` — its tools do
   not exist in Muse. Hand the pick to skill-creator's rules: read the
   original on GitHub in full, safety-scan it (skill-scanner already
   ran in vet-rank — a fresh scan is needed only if the source
   changed), then build the user's own better Muse-native version
   (main skill + one sub-skill per phase, validated with
   `quick_validate.py` until it says "Skill is valid!"). Report the
   build in one line (name + what it does + validated), then do the
   actual work with it. The skill is never the deliverable; the task
   result is.
5. **If the user declines everything: stop.** No fallback install, no
   "closest alternative" pushed. Offer to do the task directly with
   general capabilities instead.
6. **No-match path.** If the shortlist is empty (nothing scored 5+):
   - Acknowledge in one line that no existing skill was found, and name
     what was searched (local + ecosystem, with dates).
   - Offer to help with the task directly using general capabilities.
   - If this is something the user does often, offer to create their own
     skill: `npx skills init` is the Claude Code way — in Muse, that
     means building one with skill-creator. Say which path applies,
     don't mix them.
   - Never present a below-threshold skill as a consolation pick. A
     4/10 skill presented as "close enough" is a wrong skill.

## Return contract

Return to the coordinator:

- `presented:` the shortlist as shown to the user.
- `chosen:` the skill the user picked (or `none` / `declined`).
- `acquired:` what was done — `already-local`, `built-muse-native
  (validated)`, or `nothing (declined / no match)`.
- `next:` what happens now — the task runs with the chosen skill, or
  the task is done directly.

## Rules

- Never install silently. No `-y`, no `-g` without the user saying so.
- Never copy an external skill into Muse as-is. Research-only on
  GitHub; build the Muse-native version.
- Never connect an app yourself, never sign in as the user, never ask
  for a password or token.
- The user connects apps himself; if the chosen skill needs an app
  that is not connected, show which app, why, and the connect link —
  and do the unblocked work first.
- One line per decision. The user sees the result, not the plumbing.
- Bengali for study/exam work; plain language everywhere else.
