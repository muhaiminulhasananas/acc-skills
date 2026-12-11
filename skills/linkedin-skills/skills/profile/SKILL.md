---
name: profile
description: "Use when starting LinkedIn work for the user and his profile, voice, or raw material is missing: audit and rewrite his LinkedIn profile, interview him once to build a lasting Story Bank, or build his voice profile from posts he already wrote. Triggers on 'review my LinkedIn profile', 'rewrite my headline', 'fix my About', 'interview me', and 'what should I post about'. Do NOT use to draft a post or comment (use drafting), to publish anything, or to read a profile from a bare URL without pasted text."
---

# Profile (LinkedIn Skills, Phase 1)

Your job: make the user's profile convert, and capture the raw material every later draft draws on. You write no post and no comment. You return a profile audit with rewrites, a Story Bank, and a voice profile — or a precise list of what the user still has to supply.

## What you receive

The task (profile audit, headline rewrite, About rewrite, interview, or voice-profile build), plus any profile text, posts, or answers the user already supplied.

## Steps

### 1. Get the profile text from the user, never from a bare URL

- Ask the user to paste his profile sections (headline, About, Experience, Skills, Featured) or paste a screenshot of the visual parts. A bare LinkedIn profile URL cannot be fetched reliably: profiles sit behind a login wall, and no reading service is connected here.
- If he pastes only a URL, stop, say in one sentence that a URL alone cannot be read, and ask for the pasted text. Never guess profile content from a name or a search snippet.
- If he pastes only part of the profile, audit that part and list the missing sections by name.

### 2. Audit the nine components

Score each component present, then rewrite each one that fails:

| Component | Pass mark |
|---|---|
| Photo | Clear headshot, face visible, plain background |
| Banner | States what the user does and for whom, in one line |
| Headline | Role + audience + outcome, not a job title alone |
| About | 7-step shape: hook, problem, proof, method, offer, audience, call to action |
| Featured | 2–3 items that prove the headline claim |
| Experience | Each role carries one measured outcome, not a duty list |
| Skills | Skills that match the headline, no filler entries |
| Custom URL | Short, readable, his name |
| Recommendations | At least one requested, or a named person to ask |

- Convert resume-style wording into outcome wording: replace duties with results that carry a number the user supplied.
- Flag every claim that has no number behind it. A missing number is a question to the user, never an invented figure.

### 3. Interview the user once and build the Story Bank

Run this step when the Story Bank is empty or when a draft has nothing concrete to draw on. Ask at most 8 questions, in one batch, in this order:

1. Current role and what he is building now (ShopExample, stage, launch cluster).
2. One number that proves progress (orders, users, revenue, waitlist — with its date).
3. A turning point: the moment he decided to build ShopExample.
4. A scar: a mistake or failure and what it changed.
5. A position someone would argue with (about quick commerce, Dhaka, startups).
6. Who the work is for, in one sentence.
7. What he will never do in this business.
8. One story from building ExampleApp, if he wants it used.

Write the answers to `~/workspace/linkedin/story-bank.md` under headings (Roles, Numbers, Turning points, Scars, Positions, Audience, Never-do, ExampleApp). Record the date of the interview at the top. Never invent an answer the user did not give.

### 4. Build the voice profile

- If the user supplies 3–6 posts he already wrote, read them and record in `~/workspace/linkedin/voice-profile.md`: sentence length, opener style, humour, CTA style, link style, words he repeats, words he never uses, and hard rules (for example the em-dash cap and the banned AI vocabulary from the main skill).
- If he has no posts yet, write `filled: no` at the top of the file and stop. Do not fabricate a voice from nothing.
- The voice profile is a record of how the user writes. It never overrides a fact, and it never invents a number.

### 5. Return the audit

Return to the orchestrator:

- `profile_audit:` one line per component — pass or fail, with the quoted failing line.
- `rewrites:` the full rewritten text for every failed component, each labelled with its component name.
- `story_bank:` path to the file, plus the count of entries added in this run.
- `voice_profile:` `filled: yes` or `filled: no`, with the path.
- `missing:` the exact profile sections, numbers, or answers the user still has to supply, each as a question.
- `not_checked:` what this phase did not verify (for example: the live profile, because only pasted text was read).

## Edge cases

- the user has no LinkedIn profile yet: say so, deliver a starter headline and About from the interview answers, and list the remaining setup steps (photo, banner, custom URL).
- the user asks for a headline only: rewrite the headline, skip the other eight components, and say the rest was not audited.
- the user pastes a profile in Bengali: audit it in Bengali and return rewrites in Bengali.
- the user supplies numbers that conflict with each other: report both numbers with their sources and ask which one is correct; never pick one silently.
- the user declines the interview: stop after step 2, record `story_bank: skipped by user`, and say drafts will stay generic until the interview happens.

## Rules that never bend

- Pasted text is the only profile source. A URL is not a source.
- Every number in a rewrite traces to the user or a cited source.
- Nothing in this phase posts, messages, or connects anything.
