---
name: tdd-slicing
description: Phase 1 of tdd — split the work into vertical slices, one user-visible behaviour each, and agree the test seams with the user before any test is written.
---

# Slicing (TDD, Phase 1)

Before any test exists, decide what gets tested, in what order, and at which boundary. A slice is one user-visible behaviour — the smallest behaviour that proves something real works end to end. Work in vertical slices, not horizontal layers: one test → one implementation → repeat, each test a tracer bullet that responds to what the last cycle taught you.

## Inputs

- The task, in the user's own words — the feature, the bug, or the behaviour change.
- The codebase: where the code lives, how tests are laid out, what already exists.

## Steps

1. **Read the area first.** Find where the behaviour will live and where tests for it already live. Read `GLOSSARY.md` if it exists, so test names and interface vocabulary match the project's domain language. Respect ADRs in the area you are touching — a test that contradicts a recorded decision is a wrong test.
2. **Split into vertical slices.** Each slice is one behaviour a user or caller can observe, smallest first. The first slice is the tracer bullet: the thinnest path that proves the whole thing can work. A slice is never "write the model, then the API, then the UI" — that is horizontal slicing, and it tests imagined behaviour.
3. **Name the seams.** For each slice, write down the seam under test: the public boundary where behaviour is observed without reaching inside. Give each proposed seam a one-line note on what it catches and what it misses. You cannot test everything — the seams decide where the effort lands: critical paths and complex logic first.
4. **Confirm the seams with the user.** No test is written at an unconfirmed seam. Ask: "What's the public interface, and which seams should we test?" Present the slices and seams plainly, with the one-line notes. If the shape of the interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), stop and ask — do not invent the seam. There is no codebase-design skill here to consult; the user (or superpowers' brainstorming, for a whole feature) decides.
5. **Order the slices.** Smallest, riskiest, or most load-bearing first — whichever teaches the most the earliest. Each slice must be buildable without the next one.

## Return contract

Return to the coordinator, in a few lines:

- `slices:` the ordered list — one line per slice: the behaviour, the seam, and the test file it will live in.
- `seams:` each agreed seam with its one-line note (what it catches, what it misses).
- `assumptions:` anything about the interface that is still open — otherwise nothing.

## Rules

- One slice = one seam, one test, one implementation. If a slice needs two seams, it is two slices.
- Never write a test for a slice whose seam the user has not confirmed.
- A slice that cannot be observed through a public interface is not a slice — re-cut it until it is.
