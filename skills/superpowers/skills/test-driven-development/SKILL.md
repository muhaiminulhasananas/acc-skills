---
name: test-driven-development
description: "Write the test first, watch it fail, then write the minimum code to pass. Use when implementing any feature or bugfix, before writing implementation code. Do NOT use for throwaway prototypes, generated code, or configuration files - and even then, ask first."
---

# Test-Driven Development (Muse)

Write the test first. Watch it fail. Write minimal code to pass.

**Core principle:** If you didn't watch the test fail, you don't know if it tests the right thing.

**Violating the letter of the rules is violating the spirit of the rules.**

## When to use

**Always:** new features, bug fixes, refactoring, behaviour changes.

**Exceptions (ask your human partner first):** throwaway prototypes, generated code, configuration files.

Thinking "skip TDD just this once"? Stop. That's rationalisation.

## The iron law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Write code before the test? Delete it. Start over. No exceptions: don't keep it as "reference", don't "adapt" it while writing tests, don't look at it. Delete means delete. Implement fresh from tests. Period.

## Red–Green–Refactor

### RED — write a failing test

Write one minimal test showing what should happen. Clear name, tests real behaviour, one thing per test. Test behaviour, not implementation: a test that mocks everything it claims to test proves nothing.

- Run it with `muse.exec` and read the full output. It must fail — and it must fail for the right reason (the feature is missing, not a typo in the test). If it fails the wrong way, fix the test.
- If it passes immediately, the test is wrong: it does not cover the new behaviour. Rewrite it until it fails.

### GREEN — minimal code

Write the smallest code that makes the test pass. Nothing speculative, nothing "while I'm here". Resist the urge to build the general solution — the next test will ask for it if it is needed.

- Run the full test suite, not just the new test. Everything must be green.

### REFACTOR — clean up, stay green

Clean up the code you just wrote — duplication, unclear names, awkward structure — and re-run the tests after every change. Refactoring that breaks a test is not refactoring; revert it.

## For non-code work

The same cycle applies: a checkable expectation first, then the work, then the check. A document's "test" is a read-back against the spec (every claim sourced, every number matching). A deck's "test" is opening it and reading every slide. An app's "test" is using it the way the user will. The rule never changes: state what success looks like before you build, then prove it.

## Return

Report back: which tests were written (and watched fail), what was implemented, and the final test output. A test that was never watched fail is not evidence.
