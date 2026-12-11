---
name: growth-log
description: Capture lessons from finished work as reusable patterns — root cause, a transferable rule, and the signal that should trigger it next time — instead of diary entries. Use after a hard bug, a surprising failure, or any task that taught something worth keeping.
---

# Growth Log

A growth log is not a journal. Its only job is to make a future situation
go better than this one did. If an entry would not change your behavior
next time, it does not belong in the log.

## When an entry earns its place

Write one after: a bug that took far longer than expected, a failure with
a non-obvious cause, a technique that worked surprisingly well, or a
decision you would make differently with hindsight. Skip routine work —
an entry per commit turns the log into noise nobody rereads. Failures
teach more than successes; log them first and in more detail.

## From event to pattern

Work through these moves before writing anything:

1. **State the event in one sentence.** "The deploy broke because the
   config file was cached." If you need three sentences, you are narrating.
2. **Ask why until the mechanism appears.** Why was it cached? The CDN
   respected a stale header. Why? Our deploy script set max-age on every
   file. Root cause is the script's blanket header, not "caching is hard".
3. **Name the class of problem.** Not "this CDN" but "build outputs that
   mix immutable assets with mutable config under one cache policy".
4. **Write the rule as a trigger and an action:** "Next time a deploy
   changes config but not code, I will verify cache headers on the config
   path before blaming the application."
5. **Name the recognizable signal** — the observable that tells future-you
   this pattern is active: "new code runs but behaves like the old config".

Search existing entries before writing. If the pattern already exists,
strengthen that entry with the new example instead of creating a near
duplicate under a different title; one strong entry beats five fragments.

## Entry shape (4–8 sentences total)

```markdown
## Mutable config under an immutable cache policy

Context: A config-only deploy appeared to have no effect; the app kept
behaving as before for two hours.
Root cause: The deploy script applied a one-year cache header to every
file, including the runtime config the app fetches at startup.
Pattern: Next time behavior lags a deploy, I will check cache headers on
config and entry-point files before debugging application code.
Signal: New code is live but settings act stale, and a hard refresh or
cache-busting query string "fixes" it.
Related: [cache-busting-assets](../2026-09-14.md)
```

The title names the pattern, never the event ("Fixed the deploy" teaches
nothing). Shorter than four sentences usually means the root cause is
missing; longer than eight means narration crept back in.

## Reviewing the log

Periodically reread recent entries looking for repeats: three entries
about stale caches mean the rule needs to become a checklist item, a lint
rule, or an automated check — a lesson that keeps recurring has not yet
been converted into a system. Retire entries whose context no longer
exists, and merge overlapping ones.

## Storage

Keep entries wherever they will actually be searched: a `growth-log/`
folder with one file per day (`YYYY-MM-DD.md`), a notes app, or a section
of project docs. Consistency of naming matters more than the tool; the
search-before-writing step only works if entries are findable.

## Verification gate

- [ ] Title states a pattern, not an event or a ticket number
- [ ] Root cause is a mechanism, distinguishable from the symptom
- [ ] A "next time I see X, I will Y" sentence exists, with a concrete signal
- [ ] Existing entries were searched; duplicates merged, related ones linked
- [ ] Entry is 4–8 sentences and contains no copied commit messages or logs

## Pitfalls

- **Diary drift:** recounting who said what in the incident channel. Extract
  the rule; link the postmortem if detail matters.
- **Vague rules:** "be more careful with caching" changes nothing. The
  trigger and action must be specific enough to execute under pressure.
- **Success-only logging:** wins feel good to record but rarely generalize;
  the expensive lessons live in failures.
- **Logging instead of fixing:** if the pattern can be prevented by a test,
  a guardrail, or a template change, do that and let the entry point to it.
