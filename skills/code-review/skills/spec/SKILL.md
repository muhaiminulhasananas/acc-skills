---
name: code-review-spec
description: Phase 3 of code-review (Spec axis) — find the originating issue or spec, then review the diff against it: missing requirements, scope creep, requirements implemented wrongly. Runs in parallel with the Standards axis. If no spec exists, report that and stop.
---

# Spec (Code Review, Phase 3)

Does the diff do what was asked for? The spec is the authority here — and if there is no spec, this axis reports that instead of inventing requirements from the code.

## Inputs

- The diff command (or PR files) and commit list, from pinning.
- A spec path the user passed, if any.

## Steps

1. **Find the spec, in this order:**
   1. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`) — fetch the issue with the GitHub connector's `get_issue` (or `search_issues` if the number alone doesn't resolve).
   2. A path the user passed as an argument — read it with `muse.read` (local) or `get_file_contents` (remote).
   3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
   4. If nothing is found, ask the user where the spec is.
2. **If there is no spec, stop.** Report `no spec available` and return — do not infer requirements from the code and do not review against imagined requirements. The coordinator will note this in the final report.
3. **Check the diff against the spec, requirement by requirement:**
   - (a) Requirements the spec asked for that are missing or only partial.
   - (b) Behaviour in the diff that wasn't asked for — scope creep.
   - (c) Requirements that look implemented but where the implementation looks wrong.
4. **Quote the spec line for each finding.** A Spec finding without a quoted spec line is not a finding.
5. **Report under 400 words** (the coordinator aggregates; keep it tight).

## Rules

- **Do not invoke code-review again or spawn additional agents: perform this review directly.** (Recursion guard — a reviewer that re-invokes the skill fans out without bound.)
- The spec is the authority. Code that contradicts the spec is wrong even if it looks reasonable on its own — and code the spec never asked for is scope creep, not a bonus.
- A vague spec makes this axis vague: if a requirement is genuinely ambiguous, say which reading you checked against instead of silently picking one.
- This axis does not judge style or conventions — that is the Standards axis. A change can pass here and fail there.
- Never present an inferred requirement as if the spec stated it. If you inferred it, label it as inferred and keep it out of the findings.

## Return

Return to the coordinator, in a few lines:

- `missing:` requirements asked for but missing or partial — spec line quoted for each.
- `creep:` behaviour in the diff the spec never asked for — spec silence noted, hunk quoted.
- `wrong:` requirements that look implemented but wrongly — spec line + hunk quoted for each.
- `spec_source:` where the spec came from (issue number, file path, or `no spec available`).
- `worst:` the single worst issue in this axis, if any.
