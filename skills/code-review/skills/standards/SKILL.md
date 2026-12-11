---
name: code-review-standards
description: Phase 2 of code-review (Standards axis) — review the diff against the repo's documented coding standards plus the 12-smell baseline. Runs in parallel with the Spec axis. Report breaches with citations; smells are always judgement calls.
---

# Standards (Code Review, Phase 2)

Does the diff follow how this repo writes code? The repo's own documentation is the primary source — and the repo always overrides the baseline below.

## Inputs

- The diff command (or PR files) and commit list, from pinning.
- The standards-source files found in the repo (below).
- The smell baseline below, pasted in full — you have no other access to it.

## Steps

1. **Collect the repo's standards.** Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list. Also check `README.md`, `docs/` style guides, and linter configs for stated rules (a linter config states a rule only if the repo documents it as one). Read each file with `muse.read` (local) or the GitHub connector's `get_file_contents` (remote).
2. **Check the diff against those standards, file by file.** For every breach, cite the standards file and the rule. A documented-standard breach can be a hard violation.
3. **Check the diff against the smell baseline below.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Quote the hunk for each one you spot, and state the fix.
4. **Apply the overrides.** Where a documented repo standard endorses something the baseline would flag, suppress the smell. Skip anything tooling already enforces (linter, formatter, type checker) — if a machine checks it, you don't need to.
5. **Report under 400 words** (the coordinator aggregates; keep it tight).

## The smell baseline (Fowler, _Refactoring_ ch. 3 — rewritten for Muse)

- **Mysterious Name** — a function, variable, or type whose name doesn't reveal what it does or holds. → Rename it; if no honest name comes to mind, the design itself is murky.
- **Duplicated Code** — the same logic shape appears in more than one hunk or file in the change. → Extract the shared shape, call it from both places.
- **Feature Envy** — a method that reaches into another object's data more than its own. → Move the method onto the data it envies.
- **Data Clumps** — the same few fields or parameters keep travelling together, a type wanting to be born. → Bundle them into one type and pass that.
- **Primitive Obsession** — a primitive or string standing in for a domain concept that deserves its own type. → Give the concept its own small type.
- **Repeated Switches** — the same `switch` / `if`-cascade on the same type recurs across the change. → Replace with polymorphism, or one map both sites share.
- **Shotgun Surgery** — one logical change forces scattered edits across many files in the diff. → Gather what changes together into one module.
- **Divergent Change** — one file or module is edited for several unrelated reasons. → Split so each module changes for one reason.
- **Speculative Generality** — abstraction, parameters, or hooks added for needs the spec doesn't have. → Delete it; inline back until a real need shows up.
- **Message Chains** — long `a.b().c().d()` navigation the caller shouldn't depend on. → Hide the walk behind one method on the first object.
- **Middle Man** — a class or function that mostly just delegates onward. → Cut it and call the real target directly.
- **Refused Bequest** — a subclass or implementer that ignores or overrides most of what it inherits. → Drop the inheritance, use composition.

## Rules

- **Do not invoke code-review again or spawn additional agents: perform this review directly.** (Recursion guard — a reviewer that re-invokes the skill fans out without bound.)
- A finding without a citation is not a finding: cite the standards file + rule, or the named smell + quoted hunk.
- Documented breaches can be hard; baseline smells are always judgement calls — label them as such, never as violations.
- The repo's documented standards win over the baseline, always.
- Skip anything tooling enforces. Do not flag what the linter already flags.
- This axis does not judge whether the code does the right thing — that is the Spec axis. A change can pass here and fail there.

## Return

Return to the coordinator, in a few lines:

- `breaches:` each documented-standard breach — file, hunk, the standard file + rule it breaks.
- `smells:` each smell spotted — name, hunk quoted, suggested fix, labelled as a judgement call.
- `suppressed:` smells you saw but suppressed because a repo standard endorses them (one line each, so the user knows they were considered).
- `worst:` the single worst issue in this axis, if any.
