---
name: invoice-filing
description: Phase 4 of invoice-organizer — execute the user-approved plan: create the folders and copy the files into place, then verify the result. Only runs after the user said yes to the plan.
---

# Filing (Invoice Organizer, Phase 4)

Execute the plan the user approved. This phase ONLY runs after the coordinator confirmed the user's yes — if there is no approval, stop and say so.

## Inputs

- The approved plan from phase 3 (folder tree + before/after table).
- Whether the user said "copy" (default) or "move".

## Steps

1. **Create the folders:** `mkdir -p` for every folder in the plan.
2. **Copy each file** (`cp`) from its old path to its new path and name. Copy is the default — originals stay where they were.
   - Move (`mv`) ONLY if the user explicitly said to move.
   - If the target name already exists, add a suffix (`-2`) and note it — never overwrite.
3. **Hash-verify every copy:** after copying each file, compare `sha256sum` of the source and the destination. If they differ, copy once more; if they still differ, stop that file, leave it out, and report it as failed. A copy that was not hash-checked does not count as filed.
4. **Verify by re-listing:** count the files in the new structure and compare with the plan. Every file in the plan must be present at its new path with a matching hash; report any miss immediately.
5. **Return to the coordinator:** the filed list (new paths), verification counts (files copied, hashes matched, failures), and any file that failed to copy and why.

## Rules

- Never run without the user's approval of the plan.
- Never overwrite an existing file.
- Never delete an original. If the user asks to remove originals after filing, use `trash.put` (recoverable) and say so — never `rm`.
- If a copy fails (permissions, missing file, bad name), stop that file, note it, and continue with the rest — then report the failure plainly.
- Work only inside `~/workspace/` and the paths the user named.
