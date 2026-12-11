---
name: google-workspace-drive
description: "Use when the task is about finding a file in Google Drive, organising Drive, sharing a file with someone, or removing a file; when the user names a Drive folder or asks where a file lives; and when another agent needs a fileId before it can edit a Google file. Do NOT use to read a Google Doc, Sheet or Slides file's contents (use that app's sub-skill instead)."
---

# Google Drive — find, organise, share, remove

## Find

- Search by title or contents before concluding a file is missing: `drive files list --params '{"q":"name contains '"'"'<words>'"'"' and trashed=false","pageSize":20}'`. `fullText contains '<text>'` searches inside files. Follow page tokens when the task needs complete results.
- A note or notebook the user mentions may be an ordinary Google Doc — search its title and likely words first.
- Metadata: `drive files get --params '{"fileId":"<id>","fields":"id,name,mimeType,parents,webViewLink,modifiedTime,owners"}'`
- Never read a Google-native file's contents through Drive (`drive files export` or pulling contents through Drive) — hand the file ID to that app's sub-skill.

## Organise

- New folder: `drive files create --params '{"ignoreDefaultVisibility":true}' --json '{"name":"<name>","mimeType":"application/vnd.google-apps.folder","parents":["<parent_id>"]}'` (`"root"` for top level).
- Rename: `drive files update --params '{"fileId":"<id>"}' --json '{"name":"<new name>"}'`.
- Move: read the current parent with `files get` first, then `drive files update --params '{"fileId":"<id>","addParents":"<dest>","removeParents":"<current>"}'`.
- Copy: `drive files copy --params '{"fileId":"<id>","ignoreDefaultVisibility":true}' --json '{"name":"Copy of <name>","parents":["root"]}'` — always give a copy an explicit destination.
- Upload a new local file: `drive +upload <absolute-path>` with `--parent <folder_id>` and `--name <name>`; the path must be absolute and inside the home directory (`/tmp` and relative paths fail). Confirm the local path exists first.
- Replace a file's content keeping its ID and link: `drive files update --params '{"fileId":"<id>"}' --upload <absolute-path>`.

## Share

- Share with `drive permissions create --params '{"fileId":"<id>"}' --json '{"type":"user","role":"reader","emailAddress":"<email>"}'` — `reader` for viewing, `writer` only when the user asks for edit access.
- Sharing exposes the file to someone else. Before sharing, tell the user who will get which access and wait for their yes, even when they asked you not to check.
- Creating or copying without a verified private destination asks the user on an approval card by default, because the new file may be shared — and so does every `+upload`. Confirm before creating in a shared folder.

## Remove

- Prefer trash (`drive files update --params '{"fileId":"<id>"}' --json '{"trashed":true}'`, restorable — tell the user it can be restored). Permanent deletion (`drive files delete`) cannot be undone — use it only when the user clearly wants the item gone for good, say plainly it cannot be recovered, and wait for their yes. For a folder, also say it removes the user's own files and folders inside it.

## Rules

- Only one Google account is connected to Drive. If the user names another Drive ("my work Drive"), say only one account can be connected rather than guessing.
- Never ask for credentials, never write credential files, never run raw `gws auth`.
- Never upload a local preview built in dry-run mode. A dry-run artifact is uploaded only when the user approves the spec and says so explicitly.

## Return contract

Return `fileId`, `name`, `mimeType`, `webViewLink`, and whether the file is shared, for every file found, created, moved, copied or shared.
