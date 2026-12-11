---
name: video-db-skills
description: "Work with video through VideoDB — search inside a video or a whole library, ask a video questions with timestamps, transcribe it, cut clips and highlight reels, add subtitles and translations, compose timeline edits, or watch live streams and record meetings. Use when the user wants to find a moment in a video, transcribe or subtitle it, cut it for Shorts/Reels/TikTok, edit it with music and overlays, or record a meeting or screen session. VideoDB is not connected in Muse, so setup goes through the user's own VideoDB account and the Python SDK."
---

# VideoDB Skills (Muse)

VideoDB does video work on its servers: ingest, transcribe, understand, search, clip, subtitle, compose, stream. One request in plain language becomes server-side work — the agent never encodes video locally and never falls back to ffmpeg or moviepy for anything VideoDB supports.

This skill is a Muse-native rebuild of the VideoDB team's own skills (`video-db/skills` on GitHub, read in full 2026-11-16: `video-search`, `video-clips`, `video-subtitles`, `video-edit`, `video-live`, and the `videodb` setup/SDK skill). It keeps their method — the fast-path vs index-path split, the transcript traps, the poll-until-done rule — and fixes what they lack: they assume Claude Code with a plugin, slash commands, and an agent that asks the user to paste an API key in chat. None of that exists here.

## What is different in Muse — read this first

- **No VideoDB connector exists in Muse.** There is no `upload_media` / `search_video` tool here. Everything runs through the Python SDK (`videodb>=0.5.0`) via `muse.exec`, or not at all. If the SDK is not set up, say so in one line and send the user to the setup phase — never pretend a connector call happened.
- **Never ask the user for his VideoDB API key in chat, and never save a key he pastes in chat.** He creates the key himself at https://console.videodb.io and puts it in the project's `.env` himself (or through the secure setup flow). Aho verifies setup with a smoke test that never prints the key. A key in chat is a secret in chat — it does not happen.
- **No `${CLAUDE_PLUGIN_ROOT}`, no slash commands (`/videodb:setup`), no `claude mcp add`.** Any of those in a plan means the plan was copied from the GitHub original, not written for Muse. The setup phase replaces them with `muse.exec` + workspace files.
- **VideoDB is a paid service after the free credits.** A free account comes with $20 of credits, no card. Indexing, understanding, streams, and sandbox compute consume credits, and live streams bill while they run. Confirm before any costly run, and stop streams and sandboxes when done.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files, ids, and links on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Setup | `skills/setup/SKILL.md` | Install the SDK, verify the key (user-side), smoke-test the connection, start the video registry |
| 2. Search | `skills/search/SKILL.md` | Fast path (transcript) vs index path (understand → index → retrieve), ask, count, filter, deepsearch |
| 3. Produce | `skills/produce/SKILL.md` | Clips, highlight reels, supercuts, vertical/square reframes, thumbnails, MP4s, transcripts, subtitles, translation |
| 4. Edit | `skills/edit/SKILL.md` | Timeline compositions (music, overlays, captions), AI generation, dubbing, sandbox compute |
| 5. Live | `skills/live/SKILL.md` | Cameras and live streams with alerts, meeting recording, desktop capture, export |

Route by job, not by tool name. "Find where they talk about pricing" is Search. "Cut 1:10–1:40 vertical for Shorts" is Produce. "Add quiet music and a title card" is Edit. "Record this meeting" is Live. "Set up VideoDB" is Setup. A request that spans jobs runs the phases in order (Setup → Search → Produce is the common chain: find the moments, then cut them).

## Shared rules — every phase follows these

### The video registry (never re-upload a video)

Every run records its videos in `~/workspace/video-db/registry.md` (created by Setup): title, source URL or file, `m-` id, length in seconds, what was transcribed/indexed, and every output `player_url` / `stream_url`. Before any upload, check the registry and `coll.get_videos()` for the title first. Re-uploading a video the account already has wastes credits and is the most common avoidable cost.

### Poll budget — long jobs, no endless waiting

Every upload, understand, index, clip, render, and reframe job returns `status: processing` with an `output_url` and a poll tool (`poll_with`, or `retry_with` on older servers). Rules:

- Poll with the named tool and the `output_url` until `done`. Several `processing` replies in a row are normal (a 10-minute YouTube upload takes about five polls).
- **Budget: max 20 polls, 30 seconds apart (~10 minutes).** A `done` reply with an empty result means poll once more, then stop. Never re-run the write — that starts a second job and a second charge.
- Budget exhausted: report the job as still processing with the `output_url` and the last status, and what to try next. Never claim it finished.
- SDK path: poll analyzers directly (see Search); a run ending `partial` is not terminal — `wait_until_complete()` would poll to `TimeoutError`.

### Cost guardrails

- Confirm with the user before any understand/index run on a video longer than 30 minutes, before any sandbox, and before starting any live stream. State the cost driver in one line ("indexing a 45-minute video uses credits; the free $20 covers it, but say so first" is not a quote — say the cost is uncertain and ask).
- Stop live streams (`set_rtstream_status(..., action="stop")`) and sandboxes (`sandbox.stop()`) as soon as the job ends. Streams bill while they run; provisioning/active/alert sandboxes all count toward the tier limit.
- Never run the same write twice. Never upload the same video twice.

### Approval gates — outward or privacy-sensitive actions need an explicit yes

- **Meeting recording:** a recorder bot joins someone else's meeting. Only after the user confirms the meeting, the host's consent, and the bot name. Never record a meeting unannounced.
- **Camera/stream alerts:** an alert POSTs to a webhook URL. Only with a callback URL the user supplies, and only for his own camera or a stream he controls.
- **Desktop capture:** records his screen and audio. Only after he explicitly asks for that session, and only for the session he names.
- **Uploads of other people's videos:** only his own videos, his study material, or videos he has the right to use (see Scope below).

### Scope — what this skill is for, and what it is not

- **In scope:** the user's own videos and study material — HSC Chemistry lecture videos (transcribe, search, subtitle in Bengali), ShopExample promo clips and reels, ExampleApp demo videos, his meeting recordings, his own camera streams.
- **Copyright / ToS:** downloading or re-cutting someone else's YouTube video to redistribute it is out of scope. Finding a moment in a public video he links, or quoting a timestamped transcript excerpt, is fine; producing an MP4 of someone else's video for re-upload is not. Say so in one line when it comes up, then offer the in-scope alternative (timestamps + quotes, or a clip of his own footage).
- **Out of scope:** local video encoding (ffmpeg/moviepy) when VideoDB supports the operation; speed changes, crop/zoom, colour grading, keyframe animation (VideoDB does not do these — say so rather than faking it with a local tool).

### Talking to the user

- Never write "index", "indexed", or "indexing" in a reply. Say "searchable" ("it is now searchable by what was said and what is shown") and "transcribe" rather than naming a job. One line of status at a time, then the result.
- Timestamps the user gives as mm:ss are converted to seconds before any call. Deliver moments as `mm:ss–mm:ss` with the words that matched (quote the transcript, or the `text` of each search hit) and the `player_url` of each clip.
- Study and exam work is delivered in Bengali, including transcripts and subtitles of Chemistry lectures when he asks for Bengali. ShopExample and app work is delivered in the language he asked in.
- **Never claim what was not run or seen.** No moment without a timestamped quote, no clip without a `player_url` returned by the job, no "done" without a `done` status. A claim with one weak source is unverified — say so.

## Return contract (every phase)

Each phase returns exactly this to the orchestrator:

- **phase:** name.
- **video_id:** the `m-` id used (or "none — no video yet").
- **what_was_done:** 2–4 bullet lines, each with the call made and its result.
- **outputs:** every `player_url` / `stream_url` / file path produced, verbatim.
- **registry_updated:** yes/no, and the registry line added.
- **cost_notes:** credits-affecting runs started, streams/sandboxes still running (or "none running").
- **not_checked / blocked:** anything the phase could not verify, and what is needed next.

## Worked examples

**Example 1 — Chemistry lecture, Bengali.** the user: "এই কেমিস্ট্রি লেকচার ভিডিওতে পর্যায় সারণি নিয়ে কোথায় বলেছে?" Setup is done, so Search runs the fast path: transcript, sentence segments, scan for the moments, return `mm:ss` ranges with Bengali quotes and a clip of the matches via Produce. If he will keep asking about the same lecture, Search switches to the index path once and records it in the registry.

**Example 2 — ShopExample reel.** the user: "ShopExample-র জন্য এই ভিডিও থেকে ৩০ সেকেন্ডের vertical reel বানাও, সাবটাইটেল সহ।" Produce: reframe the chosen range to vertical (short segment only — reframe is slow), then transcript on the new `m-` id, then subtitles (white text on a black box), then the MP4. Edit only if he asks for music or a title card on top.

**Example 3 — Meeting.** the user: "Record tomorrow's meeting and give me the transcript." Live: confirm the meeting URL, host consent, and bot name first (approval gate), then record, poll until `done`, then Search fast path for the transcript.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; sequential phases wait for the handoff.
- `muse.exec` — run the Python SDK (`python << 'EOF'` heredoc for anything over ~3 statements; `cd` to the project directory first so `load_dotenv(".env")` finds the key).
- `muse.read` / `muse.write` — the registry at `~/workspace/video-db/registry.md`, scripts under `~/workspace/video-db/`.
- `browser.search` / `browser.open` — VideoDB docs at https://docs.videodb.io when the SDK errors are unclear; copy URLs verbatim, never guess them.
- Artifact tools — deliver a transcript, a timestamped moment list, or a clip plan as a document when the user asked for a file.
