---
name: systematic-debugging
description: "Find the root cause before attempting any fix. Use when encountering any bug, test failure, or unexpected behaviour - before proposing fixes. Do NOT use to guess a fix, try several fixes at once, or patch the symptom and move on."
---

# Systematic Debugging (Muse)

## Overview

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

**Violating the letter of this process is violating the spirit of debugging.**

## The iron law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to use

Use for ANY technical issue: test failures, bugs, unexpected behaviour, performance problems, build failures, integration issues.

**Use this ESPECIALLY when:** under time pressure (emergencies make guessing tempting); "just one quick fix" seems obvious; you've already tried multiple fixes; the previous fix didn't work; you don't fully understand the issue.

**Don't skip when:** the issue seems simple (simple bugs have root causes too); you're in a hurry (rushing guarantees rework); someone wants it fixed NOW (systematic is faster than thrashing).

## The four phases

Complete each phase before proceeding to the next.

### Phase 1 — Root cause investigation

Before attempting ANY fix:

1. **Read error messages carefully.** Don't skip past errors or warnings — they often contain the exact solution. Read stack traces completely. Note line numbers, file paths, error codes.
2. **Reproduce consistently.** Can you trigger it reliably? What are the exact steps? If you cannot reproduce it, you cannot verify a fix — say so and keep investigating.
3. **Narrow the scope.** What changed recently? What is the smallest input that triggers it? Which component is actually failing — and which ones are only reporting it?
4. **Read the code.** Open the failing code with `muse.read` and trace the actual execution path. Don't reason from what you remember the code doing.

### Phase 2 — Hypothesis

Form ONE hypothesis at a time: "I think X causes this because Y." Write it down. A hypothesis you cannot test is a guess — refine it until it is testable.

### Phase 3 — Test the hypothesis

Design the smallest experiment that proves or kills the hypothesis — a print, a minimal reproduction, a single changed line, a test. Run it and read the result. Record what it showed. Never try several fixes at once: if the problem goes away, you will not know which change fixed it.

- Hypothesis confirmed: proceed to the fix.
- Hypothesis killed: record it and form the next one. Killed hypotheses are progress, not wasted time.

### Phase 4 — Fix and verify

Fix the root cause, not the symptom. Then verify with test-driven-development (`skills/test-driven-development/SKILL.md`): a regression test that fails without the fix and passes with it, plus the full test suite green. Finally run verification-before-completion (`skills/verification-before-completion/SKILL.md`) before claiming the bug is fixed.

## Return

Report back: the root cause (with evidence), each hypothesis tested and its result, the fix, and the verification output. If the root cause is still unknown, say so plainly — do not dress a symptom patch up as a fix.
