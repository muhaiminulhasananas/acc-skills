---
name: jules-review
description: "Phase 4 of jules — use when a Jules session reports Completed: pull the session's diff without applying it, review it line by line for correctness, scope, security, and tests, run the project's build and tests against it in a throwaway checkout, and return a verdict of accept, accept-with-changes, or reject. Do NOT use to apply the diff — review reads, integration applies."
---

# Review (Jules, Phase 4)

Jules finished. Nothing it wrote is trusted yet. This phase decides what survives, and the verdict is written down before any file is applied.

## Inputs

- The session record at `~/workspace/jules-sessions/<session-id>.md`.
- The session state `Completed` from phase 3.

## Steps

1. **Confirm the session completed.** Read the state from the CLI or API once more. When the state is not Completed, stop: review runs only on a completed session.
2. **Pull the diff without applying it.** Run `jules remote pull --session <session-id>` (view only, no `--apply`). Save the full diff to `~/workspace/jules-sessions/<session-id>.diff`. When Jules opened a pull request itself (`AUTO_CREATE_PR`), read the PR through the GitHub connector instead: files changed, additions, deletions, and the PR body.
3. **Check scope first.** List every file the diff touches and compare it against the approved brief. Flag each file outside the brief as scope creep. Flag each file the brief required that the diff leaves untouched as missing work. A diff that changes files the brief excluded fails scope on its own.
4. **Review the diff line by line.** Check: does the change do what the brief asked; does it break the behaviour the brief said must hold; are there logic errors, swallowed errors, or dead code; does it follow the repository's existing conventions (for ExampleApp: Kotlin style, the existing package layout, no new dependency without a reason stated in the diff); does it introduce a secret, a hardcoded credential, a new network call, or a new permission. Record each finding with file path and line number.
5. **Check the tests.** Confirm the diff adds or updates tests for the behaviour it changes, and that the tests assert the behaviour the brief named. A behaviour change with no test is a finding, not a pass. When Jules added tests, read them: a test that cannot fail is not a test.
6. **Run the project's checks against the diff.** Apply the diff to a throwaway checkout or worktree — never to the user's working branch — then run the project's build and test commands from its `AGENTS.md` or README (for ExampleApp, the Gradle build and unit tests). Record the exact commands run and their pass or fail result. A check that was not run is reported as not run, never as passed.
7. **Return the verdict.** One of three: `accept` (apply as-is), `accept-with-changes` (list the exact edits to make first, each with file and line), or `reject` (list the reasons, each with file and line). Save the verdict and all findings to `~/workspace/jules-sessions/<session-id>-review.md` and show it to the user. Integration starts only on `accept` or `accept-with-changes` with the user's approval.

## Return contract

Return to the coordinator:

- `session_id:` the session id.
- `verdict:` accept, accept-with-changes, or reject.
- `files_changed:` the count and the list of paths.
- `scope:` in-scope, scope-creep (with the files), or missing-work (with the files).
- `findings:` each finding with file path and line number, or `none`.
- `checks_run:` each build or test command run and its pass or fail result, or `not run` with the reason.
- `review_file:` the path of the saved verdict.

## Rules

- Never apply the diff to the user's working branch in this phase. Review reads; integration applies.
- Never report a check as passed when it was not run. An unrun check is a gap in the verdict, stated as one.
- Never approve a diff that adds a secret, a credential, a new permission, or a network call to an unknown host. That finding alone is a reject.
- Never soften a scope-creep finding. An unrelated change Jules made is listed even when the change looks good on its own.
