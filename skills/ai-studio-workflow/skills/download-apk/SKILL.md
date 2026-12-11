---
name: ai-studio-workflow-download-apk
description: "Use when downloading the ExampleApp APK from GitHub through a browser task, because direct download without auth fails — phase 3 of ai-studio-workflow. Use when a push is verified and the APK is needed. Do NOT use to verify a push (phase 2), to hash-check a file (phase 4), or to curl a private-repo file (it 404s)."
---

# Download APK (AI Studio Workflow, Phase 3)

Get the APK file onto this machine — through the live browser, the only route that works for this private repo.

## Inputs

- The verified commit SHA from phase 2.
- The APK path in the repo (from `get_file_contents` — the blob SHA is also needed later, so record it now).
- The expected file name: `ExampleApp-<version>.apk`.

## Steps

1. **Write the browser brief.** Exact, plain-language steps for the parent agent's live browser task:
   - Open the file page at the commit URL on GitHub (repo `ExampleApp`, account `example-owner`, commit `<SHA>`, file = the APK path).
   - The cloud browser is signed into GitHub — do not sign in again, do not ask for a password.
   - Click "Download raw file".
   - Report the local path the file landed at.
2. **Hand the brief to the coordinator.** The coordinator runs the live browser task. Subagents cannot drive a live browser themselves — never claim to have clicked anything.
3. **Confirm the file arrived.** The downloaded file lands under `~/workspace/browser_downloads/sess-*/`. Check it exists on disk and record its exact path and size in bytes.
4. **Hand over to phase 4.** Pass the local path + the expected blob SHA (from phase 2's `get_file_contents`) to the verify-deliver phase.

## Example

**Input:** "Push verified at `9c53829b` — get the v1.3.8 APK."

**Output:** brief handed to the coordinator (file page at the commit URL, "Download raw file", cloud browser already signed in). File lands at `~/workspace/browser_downloads/sess-2095738580/ExampleApp-1.3.8.apk`, 34,089,935 bytes. `expected_blob_sha:` `825e90b8e4de491bb68bc53f08555498d3d77d5d` passed to phase 4.

**Input:** "The browser task says the file page did not load."

**Output:** `browser_notes:` page did not load on first try; brief updated with a reload step and the exact commit URL; second run landed the file. The failure and the fix are both reported — the step is never retried unchanged.

## Rules

- **Direct curl 404s without auth.** Never `curl` a private-repo file. The browser-task route is the only download route.
- **Never ask the user for a GitHub password or token** to download the file. The cloud browser is already signed in.
- **A download is not a delivery.** The file on disk proves nothing until phase 4 hash-checks it. Never tell the user "here is the APK" at this phase.
- **Record the exact path.** `~/workspace/browser_downloads/sess-*/` holds many sessions — the wrong session's file is the wrong APK. The brief must name the commit SHA so the right file is picked.
- **If the browser task fails, say which step failed** (page did not load, button not found, file did not land) — never retry the same failed step unchanged without new information.

## Return contract

Return to the coordinator:

- `local_path:` the exact path of the downloaded file.
- `size_bytes:` the file size on disk.
- `expected_blob_sha:` the blob SHA from `get_file_contents` (for phase 4).
- `version:` the version the APK should be.
- `browser_notes:` anything the browser task reported (e.g. the button label differed, the page needed a reload).
