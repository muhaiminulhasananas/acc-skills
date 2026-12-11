---
name: ai-studio-workflow-verify-push
description: "Use when verifying a ExampleApp push on GitHub with read tools only, reading the changed code and quoting it — phase 2 of ai-studio-workflow. Use when the user says AI Studio pushed, pastes an AI Studio reply, or asks whether a version is on GitHub. Do NOT use to write a prompt (phase 1), to download an APK (phase 3), or to trust AI Studio's word without reading the code."
---

# Verify Push (AI Studio Workflow, Phase 2)

Confirm the push landed on GitHub — by reading the code, never by trusting the reply.

## Inputs

- The version the user expects (e.g. v1.3.8, versionCode 30).
- The files the prompt was supposed to change.
- The GitHub read tools: `/opt/hatch/bin/github call-read-tool --name <tool> --arguments-json '<json>'`.

## Steps

1. **Find the HEAD commit.** `list_commits` on repo `ExampleApp` (owner `example-owner`). Record the HEAD SHA and its message.
2. **Check the version bump.** `get_file_contents` on the app's `build.gradle` / `build.gradle.kts`. Confirm versionName and versionCode match the expected new version. A push without the bump is not the new version.
3. **Read each changed file.** `get_file_contents` on every file the prompt touched. Confirm the fix is present in the code and quote the exact lines. Confirm nothing on the "Do NOT change" list was altered.
4. **Check the gaps.** If a promised fix is missing or partial, record it as a GAP with the file and the missing behaviour — in the same report as the passes.
5. **Report the verdict.** VERIFIED (all checks pass, quoted) or NOT VERIFIED / PARTIAL (with the gaps listed). Include the commit SHA, versionName/versionCode, and the files checked.

## Example

**Input:** "v1.3.5's first push — is the Home Partner Email fix in?"

**Output:** `verdict:` PARTIAL. `commit:` `4e7904be`. `version:` 1.3.5 / code 27. `checked:` the three reported bugs — two fixed and quoted, one GAP: the Home Partner Email row still navigates instead of working inline. Follow-up push `a8ba78bb` later fixed it and was verified in a second run.

**Input:** "Is v1.3.7 on GitHub?"

**Output:** `verdict:` VERIFIED. `commit:` `f7615f6b…`. `version:` 1.3.7 / code 29. `checked:` Home 4th row "App PIN", guard scoped only to ExampleApp — quoted from the code. `not_checked:` none. `gaps:` none.

## Tool notes (from real use — do not guess these)

- `get_file_contents` works on directories too; for text files it returns a resource item with the text. A leading text item saying "successfully downloaded text file" is NOT a failure signal.
- Large files may return a download URL with a redacted token instead of text — note that and read the file another way; do not call the partial read a verification.
- `search_code` takes the argument name `query`, not `q`. Its index lags — prefer directory listing + `get_file_contents` over search when the push is fresh.
- There is no `get_commit` in the read set. Use `list_commits` for the SHA and message.
- The git CLI cannot reach this private repo without auth — never use it for the repo. Read tools only.

## Rules

- **AI Studio saying "pushed" proves nothing.** Only `list_commits` + `get_file_contents` verify a push.
- **Quote the fix, don't summarise it.** A verdict without quoted lines is a guess.
- **Report gaps in the same message as passes.** Never report "everything works" from a partial check. A real example from this repo's history: v1.3.5's first push `4e7904be` had a GAP (Home Partner Email row still navigated) — it was reported honestly and fixed by follow-up push `a8ba78bb`.
- **Never claim a file was checked when it was not.** Files not read go in a "not checked" list, never in the pass list.
- **Never paste a secret.** No token or password in any tool argument, file, or report.

## Return contract

Return to the coordinator:

- `verdict:` VERIFIED / PARTIAL / NOT VERIFIED.
- `commit:` HEAD SHA + message.
- `version:` versionName + versionCode read from the build file.
- `checked:` each file read, with the quoted lines proving the fix — or the GAP.
- `not_checked:` files the prompt touched that were not read, with why.
- `gaps:` every missing or partial fix, with file + behaviour.
