---
name: growth-log
description: Capture lessons from finished work as reusable patterns — root cause, a transferable rule, and the signal that should trigger it next time — instead of diary entries. Use after a hard bug, a surprising failure, or any task that taught something worth keeping.
---

# Growth Log

Most people write "fixed a bug in X" as a learning log. That's a diary entry, not a learning artifact. A real growth log extracts the *pattern* so you recognize it next time — its only job is to make a future situation go better than this one did. If an entry would not change your behaviour next time, it does not belong in the log. This works with any note-taking system — Markdown files, Notion, Obsidian, plain text; templates are generic, adapt them to your setup.

## When to activate

- After completing a complex task (multi-file, new feature, architecture change).
- After a failure, mistake, rollback, or "that was harder than expected" moment.
- When reviewing what you've learned over a period.
- When a delivery gate asks what was learned.

**When not to:** trivial changes — typo fixes, single-line tweaks, config value changes with no debugging. The threshold question: *did this task involve debugging, redoing, rollback, or a non-obvious decision?* Yes → write an entry. No → skip. An entry per commit turns the log into noise nobody rereads.

## The three rules

### Rule 1: Failures > achievements

A failure is nutritionally denser than a success. One bug that took two hours to find teaches more than three features that worked first try. Log failures first and in more detail; success-only logging feels good but rarely generalizes.

- **Bad:** "Successfully implemented the login flow."
- **Good (web dev):** "Login flow: session token wasn't persisting because the cookie `SameSite` defaulted to `Lax` in Chrome 128+. Pattern: always explicitly set `SameSite=None; Secure` when cross-origin. Signal: auth breaks after a browser upgrade or when crossing origin boundaries."
- **Good (data pipeline):** "CSV import failed silently on empty rows because `pandas.read_csv(dropna=False)` keeps zero-width rows that `len()` counts as valid. Pattern: always `df.dropna(how='all', inplace=True)` before row-count validation."

### Rule 2: The Bole Principle (伯乐原则) — merge, don't duplicate

Before writing a new entry, ask: *"Is this fundamentally the same as something I already recorded?"* Same root cause, different symptom → **merge**, don't duplicate. New root cause → new entry.

How to check: search existing entries for keywords from your root cause before writing. On a match, add the new symptom as an additional example under the existing entry rather than creating a duplicate. Example: "Forgot to update the output index after creating a file" and "Forgot to update skill ratings after a task" share one root cause — no automatic capture trigger — so they merge into a single entry about post-task capture gaps. One strong entry beats five fragments, and the search-before-writing step only works if entries are findable (see Storage).

### Rule 3: Must be transferable

Every entry must answer: *"Next time I face a similar situation, what do I do differently?"* If you can't write that sentence, you haven't extracted the pattern yet — and skipping the transferable sentence is non-negotiable, because without it the entry is just a diary.

How to extract a pattern from a concrete event:

1. State what happened in one sentence. If you need three, you are narrating.
2. Ask "why?" iteratively until you reach the root-cause mechanism (usually 3–5 whys). Example chain: deploy had no effect → config was cached → CDN respected a stale header → deploy script set max-age on every file. Root cause is the script's blanket header, not "caching is hard".
3. Generalize: "What class of problem is this?" — not "Chrome 128 bug" but "browser default change breaking existing behaviour"; not "this CDN" but "build outputs mixing immutable assets with mutable config under one cache policy".
4. Formulate as: "Next time I see [signal], I will [action]."
5. Name the signal: the specific observable that tells you this pattern is active ("new code runs but behaves like the old config; a cache-busting query string 'fixes' it").

Vague rules ("be more careful with caching") change nothing; trigger and action must be specific enough to execute under pressure.

## Entry template

Scope: one entry per distinct root cause. Typical length 4–8 sentences. If it takes over two minutes to write, you're narrating events; under thirty seconds, you haven't gone deep enough. Shorter than four sentences usually means the root cause is missing; longer than eight means narration crept back in.

```markdown
## [Title: the pattern, not the event]

### Context
- What was I trying to do?
- What went wrong / what worked surprisingly well?

### Root Cause / Core Insight
- The underlying mechanism, not just the symptom

### The Pattern (transferable)
- Next time [similar situation], I will [specific action].
- Signal to recognize: [what observable tells me this pattern is active?]

### Related
- [entry-name](../path/to/related-entry.md)
```

Worked example, compressed form:

```markdown
## Mutable config under an immutable cache policy

Context: A config-only deploy appeared to have no effect; the app kept
behaving as before for two hours.
Root cause: The deploy script applied a one-year cache header to every
file, including the runtime config the app fetches at startup.
Pattern: Next time behaviour lags a deploy, I will check cache headers on
config and entry-point files before debugging application code.
Signal: New code is live but settings act stale, and a hard refresh or
cache-busting query string "fixes" it.
Related: [cache-busting-assets](../2026-09-14.md)
```

The title names the pattern, never the event ("Fixed the deploy" teaches nothing).

## Entry types

All four types use the template above; the type determines which sections carry the most weight:

| Type | When to use | Emphasis | Example title |
|---|---|---|---|
| **Failure** | Something broke, needed debugging, or required rework | Root Cause | "Config inheritance ≠ behavior inheritance across sessions" |
| **Methodology** | A repeatable process emerged from the work | Context / Pattern | "PPT → open-book exam study guide: three-layer structure" |
| **Pattern Discovery** | A reusable insight about tools, systems, or thinking | Pattern section | "PR description template: describe the gap, not the feature" |
| **Capability Change** | A measurable skill improvement | Context (before vs after) | "Git: from clone/push to independent PR with 12 commits" |

## Reviewing the log

Periodically reread recent entries looking for repeats: three entries about stale caches mean the rule needs to become a checklist item, a lint rule, or an automated check — a lesson that keeps recurring has not yet been converted into a system. If a pattern can be prevented by a test, a guardrail, or a template change, do that and let the entry point to it; logging instead of fixing is a pitfall. Retire entries whose context no longer exists, and merge overlapping ones (Rule 2 applied retrospectively).

## Storage

Store entries wherever you keep notes; searchability matters more than format. Common patterns:

- Markdown files in a `growth-log/` directory, one file per day (`YYYY-MM-DD.md`)
- A dedicated section in Notion, Obsidian, or your note-taking app
- Plain text files with a consistent naming convention

Pick one convention and stick to it.

## If you use a delivery gate

The `delivery-gate` Stop hook checks that learning files were modified today via filesystem timestamps. This skill teaches *what to write*, so the file the gate checks contains useful patterns rather than empty timestamps:

```
Task completes → delivery-gate checks: was the learning file touched today?
  → Stale (no file modified): block — "what did you learn?"
  → Fresh (file touched): pass — this skill ensures the content is useful
```

Enforcement without methodology produces empty entries; methodology without enforcement produces forgotten captures. Each is independently useful; together they close the loop.

## Quality checklist

Before finalizing an entry:

- [ ] Title names the *pattern*, not the event or a ticket number
- [ ] A "Next time I will..." sentence exists
- [ ] "Signal to recognize" is specific enough to trigger the pattern next time
- [ ] Existing entries searched for duplicates before writing (Bole Principle); related ones cross-linked
- [ ] Root cause is a mechanism, distinguished from the symptom
- [ ] Entry is 4–8 sentences, with no copied commit messages or logs

## Anti-patterns

- "Fixed bug in payment module" — event, not pattern.
- Copying the git commit message verbatim — commits describe what changed; logs extract why it matters.
- Writing an entry for every commit — only when a pattern emerges.
- Skipping the transferable sentence — without it, it's a diary.
- Duplicating the same pattern under different titles — search before writing.
- Diary drift: recounting who said what in the incident channel. Extract the rule; link the postmortem if detail matters.
- Success-only logging, and logging instead of fixing.
