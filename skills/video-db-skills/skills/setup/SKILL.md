---
name: setup
description: "Set up VideoDB for Muse: install the Python SDK, verify the user's own VideoDB account and key without ever handling the key in chat, smoke-test the connection, and start the video registry. Use when VideoDB is not set up yet, when 'setup videodb' is asked, or when any VideoDB job fails at connection time."
---

# Setup (VideoDB Skills, Phase 1)

Your job: get VideoDB usable from this machine, prove it works with a smoke test, and leave a registry so no later phase re-uploads a video. You write no video-processing code and you run no search, clip, or edit job. You return a setup verdict the orchestrator can trust.

## What you receive

The user's request plus whatever the orchestrator already knows (usually: nothing yet, or a failed connection from a later phase).

## The one fact that shapes this phase

There is no VideoDB connector in Muse and no VideoDB plugin. The only path is the Python SDK (`videodb>=0.5.0`) run through `muse.exec`. The GitHub original's setup (`/videodb:setup`, `${CLAUDE_PLUGIN_ROOT}`, `claude mcp add`, "paste your key and I'll save it to .env") does not exist here. Do not mention those paths to the user, and do not follow them.

## Steps

### 1. Check what is already set up

- Run `python3 -c "import videodb; print(videodb.__version__)"` in the project directory. If it imports, the SDK is installed — skip to step 3.
- Check whether a `.env` file exists in the project directory (`ls -la`, never `cat` it — a `.env` may hold secrets and is never printed, logged, or pasted anywhere).
- Check whether `~/workspace/video-db/registry.md` exists. If it does, read it: the account may already be set up and the videos already known.

### 2. Install the SDK (only if the import failed)

```bash
pip install "videodb[capture]>=0.5.0" python-dotenv
```

- If the `[capture]` extra fails on Linux, fall back to `pip install "videodb>=0.5.0" python-dotenv` and note that desktop capture is unavailable until the extra installs.
- The `>=0.5.0` pin matters — the understand/index/ask/aggregate APIs do not exist in earlier versions. Verify the installed version after installing; if it is older, stop and report that.
- Never install anything else, and never write a key anywhere in this step.

### 3. The API key — the user sets it himself, always

- **Never ask the user to paste his VideoDB API key in chat. Never save a key he pastes in chat to any file.** A key in chat is a secret in chat. This is the standing rule and it overrides the GitHub original, which tells the agent to do exactly that.
- If no key is configured, tell him in one line: create a free account at https://console.videodb.io (free $20 of credits, no card), copy the API key from the console, and put it in the project `.env` himself as `VIDEO_DB_API_KEY=<redacted>` — or through the secure setup flow. Then stop and wait. Do not proceed to the smoke test until he says it is set.
- If he says the key is set, verify by behaviour only (step 4). Never ask him to show it, and never read the `.env` contents.

### 4. Smoke test (proves the connection, prints no secret)

Run from the project directory, so `load_dotenv(".env")` finds the key:

```bash
cd <project-dir>
python << 'EOF'
from dotenv import load_dotenv
load_dotenv(".env")
import videodb
conn = videodb.connect()
coll = conn.get_collection()
print("connected; videos in collection:", len(coll.get_videos()))
EOF
```

- Success: connection works and the video count prints. Record the count in your return (it tells later phases whether the library is empty).
- `AuthenticationError`: the key is missing or wrong. Report that in one line and stop — do not retry with a different key, do not ask him to paste one. Tell him to check the key in his `.env` and say when it is fixed.
- Any other error: report the exact error message and stop. Do not guess a fix that touches credentials.

### 5. Start (or verify) the registry

Create `~/workspace/video-db/registry.md` if it does not exist:

```markdown
# VideoDB registry — the user's videos (m- ids, so nothing is uploaded twice)

| title | source | m-id | length_s | transcribed | indexed | outputs |
| --- | --- | --- | --- | --- | --- | --- |
```

- If it exists, leave its rows untouched. Later phases append rows; this phase only creates the file.
- If the smoke test showed videos already in the collection, list their titles and ids in your return so the orchestrator can add them to the registry instead of re-uploading.

## Return contract

Return exactly this, nothing else:

- **phase:** setup.
- **sdk:** installed version, or "already installed (version)".
- **key_status:** "set by user — verified" / "not set — waiting on user" / "set but authentication failed". Never include the key or any part of it.
- **smoke_test:** passed/failed, with the video count on success or the exact error on failure.
- **registry:** created / already existed, at `~/workspace/video-db/registry.md`.
- **existing_videos:** titles + `m-` ids already in the collection (or "none").
- **blocked:** what is needed next (usually: "the user to set the key in .env", or nothing).

## Rules

- No key in chat, in a file you write from chat, in a log, or in a command you echo. Ever.
- No video work in this phase — no upload, no transcript, no search. That is the next phase's job.
- A setup that was not smoke-tested is not setup. Say "not verified" rather than "done".
- If the user does not have a VideoDB account yet, the setup ends at step 3 with the console link and the free-credits note. That is a complete, honest result — not a failure.
