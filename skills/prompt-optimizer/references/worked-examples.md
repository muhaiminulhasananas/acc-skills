# Worked Examples and Edge Cases

Detail tables live in `references/matching-tables.md`. This file shows the
full output shape applied, plus judgement calls the tables don't settle.

## Example A: vague draft, project detected (reply in user's language)

Draft (Chinese): "帮我写一个用户登录页面" — detected: Next.js 15 + TypeScript +
Tailwind from `package.json`.

Diagnosis highlights: no auth method, no validation approach, no error/loading
states, no security requirements, no acceptance criteria, no non-goals — six
missing items, but stack and conventions are auto-detected, so ask at most
three questions (auth mechanism if none exists, post-login destination,
remember-me?) or state defaults explicitly in the prompt.

Optimized prompt (full) must contain, in the user's language: existing stack
and component/routing conventions; reuse the project's validation library
(check for Zod/Yup before adding one); reuse existing auth or default to JWT
and say so; email/password form with validation, error display, loading
state, responsive layout; workflow spine plan → tests (form unit tests +
auth-flow integration tests) → implement → review → verify; security block
(no plaintext password transport, rate limiting against brute force, XSS
protection, CSRF token); acceptance criteria (tests pass, coverage target
such as 80%+, renders on mobile and desktop, success redirects to dashboard,
failure shows an error); non-goals (no registration page, no forgot-password,
no routing restructure).

Lesson: defaults stated in the prompt beat questions when the default is
cheap to change; ask only where a wrong guess is expensive.

## Example B: moderate draft, Go service

Draft: "Add a REST API endpoint for user profile updates with validation" —
detected Go 1.22 + Chi. The optimized version pins `PATCH /api/users/:id`,
fields (name, email, avatar_url, bio), auth (valid token, own profile only),
status contract (200 updated user, 400 field errors, 401/403 auth failures,
404), existing handler patterns, table-driven tests for success/validation/
auth/not-found written first, review step, full-suite verification, and
non-goals (no schema change, no other endpoints, no new dependencies without
checking existing ones via search-first).

## Example C: epic draft

Draft: "Migrate our monolith to microservices." Do not produce one mega
prompt. Produce a blueprint-skill prompt that forces answers first: domain
boundaries in the monolith; lowest-coupling service to extract first;
communication pattern (REST, gRPC, or event-driven via Kafka/RabbitMQ);
database strategy (shared initially vs database-per-service); deployment
target (Kubernetes, Docker Compose, serverless). Phases: domain map →
infrastructure (gateway, service mesh, per-service CI/CD) → extract first
service (strangler fig) → integration-verify → repeat → decommission. One PR
per phase, verification gates between phases, save/resume between sessions,
worktrees for parallel extraction, stronger model for blueprint, standard
model for execution.

## Output contract (exact sections)

1. **Diagnosis** — strengths; issues table (issue → impact → fix);
   clarification questions, or detected answers stated instead of asked.
2. **Recommended components** — table of type/component/purpose, including
   model recommendation for the scope.
3. **Optimized prompt, full** — one fenced, self-contained, paste-ready block:
   context, stack, workflow invocations at the right stages, acceptance
   criteria, verification steps, non-goals. Blueprint is invoked as a skill
   ("use the blueprint skill to…"), never as a slash command.
4. **Optimized prompt, quick** — compact pattern for experienced users.
5. **Rationale** — enhancement → reason table.
6. **Footer** — invite adjustments, or a normal task request for execution.

Respond in the same language as the user's input throughout, including the
optimized prompt itself.

## Missing-context checklist (score every draft)

Tech stack · target scope (files/modules) · acceptance criteria · error
handling/edge cases · security requirements · testing expectations ·
performance constraints · UI/UX and accessibility (frontend) · database
changes/migrations/indexes (data layer) · existing patterns to follow ·
scope boundaries (what NOT to do). Three or more critical gaps that detection
cannot fill → ask up to three questions before generating; fewer → state
assumptions inside the prompt and proceed.

## Edge cases and judgement

- **Draft already good:** say so, make surgical edits, don't inflate. A
  trivial prompt optimized into an epic workflow is a failure.
- **Two intents in one draft** (e.g. fix + refactor): name the primary, split
  into two prompts if the secondary changes the risk profile.
- **User pastes a huge spec:** diagnose structure, don't rewrite wholesale;
  offer section-level prompts.
- **Unknown ecosystem:** if no commands/skills can be verified, write the
  workflow in plain verbs; invented `/commands` destroy trust.
- **Sensitive content in draft** (secrets, personal data): flag it, redact in
  your output, never echo credentials into the optimized prompt.
- **"Just do it" mid-skill:** do not switch modes; explain the skill only
  produces prompts and invite a normal request. (直接做 likewise.)
- **Related routing:** setup questions → configure skill; inventory questions
  → stocktake skill; long-session context → strategic-compact; token cost →
  cost-aware pipeline guidance. Reference, don't absorb, those jobs.

## Verification gate (before sending)

- [ ] Nothing executed; no code/files/commands produced.
- [ ] Detected facts used, unknowns flagged, ≤3 questions asked.
- [ ] Full prompt self-contained and paste-ready; quick version present.
- [ ] Acceptance criteria checkable; non-goals explicit.
- [ ] Every named component verified to exist, or phrased by function.
- [ ] Language matches the user's; rationale explains each addition.
