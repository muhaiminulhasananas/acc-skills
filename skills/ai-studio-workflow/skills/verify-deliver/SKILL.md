---
name: ai-studio-workflow-verify-deliver
description: "Use when hash-verifying the downloaded APK byte-for-byte, copying it to the goal files dir, uploading it for a Muse storage link, and reporting it — phase 4 of ai-studio-workflow. Use when the APK is downloaded and needs delivering. Do NOT use to verify a push (phase 2), to download the file (phase 3), or to report delivery before the hash matches."
---

# Verify & Deliver (AI Studio Workflow, Phase 4)

Prove the APK is byte-for-byte the file on GitHub, then deliver it with a link.

## Inputs

- The downloaded file's local path (from phase 3).
- The expected blob SHA (from phase 2's `get_file_contents`).
- The version (e.g. v1.3.8).

## Steps

1. **Hash the file.** Run `git hash-object <local_path>`. Compare the output to the expected blob SHA.
   - Match → the file is the GitHub file. Continue.
   - Mismatch → STOP. The file is wrong (wrong session, wrong version, partial download). Report the mismatch with both hashes and do not deliver anything. Go back to phase 3 with the correct commit SHA.
2. **Copy to the goal files dir.** Copy to `~/workspace/goals/example-app-app/files/ExampleApp-<version>.apk`. Confirm the copy's size in bytes matches the download.
3. **Upload for a Muse storage link.** Run `/opt/hatch/bin/remote-storage upload-file --path <goal files path>`. Record the returned `url` and `expires_at`.
4. **Report to the user.** One message: version + versionCode, commit SHA, what was verified in phase 2 (one line per check), the Muse storage link, and its expiry. Ask him to test it on his phone.

## Example

**Input:** "Downloaded v1.3.8 APK, blob should be `825e90b8…`."

**Output:** `git hash-object` returns `825e90b8e4de491bb68bc53f08555498d3d77d5d` — match. Copied to `~/workspace/goals/example-app-app/files/ExampleApp-1.3.8.apk` (34,089,935 bytes). Uploaded: Muse storage link + `expires_at` 16 Nov 2026 21:28 Dhaka. User message reports version, commit `9c53829b`, checks, link, expiry, and asks for the phone test.

**Input:** "Hash does not match the blob SHA."

**Output:** `hash_match:` false, both hashes quoted. No copy, no upload, no delivery message. Report states the mismatch and sends the work back to phase 3 with the correct commit SHA.

## Rules

- **Hash match or no delivery.** There is no "close enough". A mismatch is a failed delivery, reported as one.
- **Links expire — say so.** Muse storage links expire (e.g. v1.3.8's link expired 16 Nov 2026 21:28 Dhaka). Always give `expires_at` next to the URL. Expiry is friction, not loss: the local file in the goal files dir survives.
- **Never report delivery before the hash matches.** "Downloaded" is not "delivered". "Uploaded" without a hash match is not "delivered".
- **Never paste a secret.** No token or password in any command, file, or report.
- **Keep the local file.** Never delete the goal-files copy after uploading — it is the only copy that does not expire.

## Return contract

Return to the coordinator:

- `hash_match:` true/false, with both hashes.
- `goal_path:` the copied file's path + size in bytes.
- `link:` the Muse storage URL + `expires_at`.
- `report:` the exact message for the user (version, commit, checks, link, expiry, test request).
