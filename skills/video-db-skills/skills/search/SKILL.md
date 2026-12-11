---
name: search
description: "Find a moment in a video or ask a video a question through VideoDB: fast transcript path for one-off questions about what was said, index path (understand, index, retrieve) for what is shown, counts, filters, and repeat questions across a library. Use when the user wants to search inside a video, get an answer with timestamps, count what appears, or search a whole collection."
---

# Search (VideoDB Skills, Phase 2)

Your job: answer a question about a video with timestamped evidence, or say plainly that nothing matches. You run no clip, subtitle, or edit job — but you hand Produce the exact ranges if a clip is wanted next. You return moments with quotes, not claims.

## What you receive

The user's question, the video (YouTube link, public URL, local file, or a title/`m-` id already in the account), and the setup verdict (SDK working, registry path).

## Steps

### 1. Get the video — reuse before you upload

- Check `~/workspace/video-db/registry.md` and `coll.get_videos()` for the title first. Reuse the `m-` id if it is already in the account.
- Not there: upload it. YouTube link or public URL with `coll.upload(url=...)`; local file with `coll.upload(file_path=...)`. Poll until `done` (main skill poll budget: max 20 polls, 30s apart). Note the `m-` id and the `length` in seconds, and append the registry row now — before any further work, so a later failure does not lose the id.
- Scope check: only the user's own videos, his study material, or videos he has the right to use. A public video he links for a timestamped answer is fine; do not build a searchable copy of someone else's video for redistribution.
- A video longer than 30 minutes: confirm with the user before the index path (step 3) — it costs credits. The fast path needs no confirmation.

### 2. Pick the fast path or the index path

**Fast path — the default for a one-off question about what was said.** Read the transcript yourself and find the moments:

```python
video.generate_transcript()   # a job; poll until done (instant if already transcribed)
# then read it back timestamped, with sentence segments (see the traps below)
```

In SDK terms: generate the transcript, then read it timestamped with `segmenter="sentence"`. Two traps from the original, kept verbatim because they cost real retries:

- The transcript job's `done` result includes text and a word list, but the list is truncated — always read the transcript back with the timestamped read.
- The default segmenter is one segment per word, capped at 2000 segments. Pass `segmenter="sentence"` (a couple of hours of speech fit) or a `start`/`end` window. A video the tool still truncates, or one the user will keep asking about, is a sign to use the index path.

Scan the segments for the moments described, note their start and end, and go to step 4. No index needed.

**Index path — use it when the question is about what is shown rather than said, when the user wants counts or exact filters, when he will ask many questions about the same video or library, or when the transcript is too long to read.** Check the registry and the video's existing indexes first — never run understand twice on the same video; if nothing is ready:

```python
u = video.understand(analyzers=[
    {"type": "spoken_words", "name": "transcript"},
    {"type": "vlm", "name": "scene",
     "config": {"prompt": "Describe the scene and any on-screen text."}},
], segmentation={"type": "shot", "threshold": 30})
```

- Poll the analyzers directly (not `wait_until_complete()` — a run ending `partial` is not terminal and would poll to `TimeoutError`). Guard the loop with `analyzers and` — a refresh can transiently return an empty list, and `all([])` is `True`, which would exit the loop while the run is still going. Deadline: 60 minutes, 15-second sleeps.
- Index each analyzer that succeeded: `video.index(source=analyzer, name=analyzer.name).wait_until_complete()`.
- Only speech matters (a podcast, a call): run just the `spoken_words` analyzer. Objects and counts ("how many cars"): add `{"type": "object_detection"}` or `{"type": "activity_recognition"}`. Other analyzer types: `ocr`, `brand_detection`, `activity_recognition`, `location_detection`, `faces`, `audio_event_detection`. They are plain strings — there is no SDK enum.
- Record in the registry which analyzers were indexed, so the next question reuses them.

### 3. Retrieve (index path)

| the user wants | Call |
|---|---|
| Moments with timestamps | `video.search(query)` — it plans retrieval and picks the indexes itself |
| A written answer with sources | `video.ask(question, include_sources=True)` |
| Across a whole library | collection-level search/ask over all videos |
| Counts and groups ("which objects appear most") | `video.aggregate(index_name="objects", group_by="frames.detections.label", metric="count")` — returns the raw server payload, not a search result |
| Exact filters ("scenes with label = car") | `video.query(index_name="objects", filter=[{"field": "frames.detections.label", "op": "contains", "value": "car"}])` |
| Target a specific index, with a relevance floor | `video.semantic_search(query, index_names=["scene"], score_threshold=0.7)` |
| A deeper investigation with follow-ups | deepsearch mode, then pass the `session_id` on the next call |

Pitfalls, from the original's error table — check before you blame the query:

- `search(score_threshold=)` searches the wrong indexes: `score_threshold` does not route. Use `semantic_search(score_threshold=)`.
- A search with no matches returns an empty `SearchResponse` in v2 — check `len(response)`; only the legacy search raises "No results found".
- `response.compile()` gives the stream URL of the matches — but only when `response_type` is `shots` or `deepsearch` and the response is non-empty; otherwise it raises. Guard the call.
- Legacy v1 videos (indexed with `index_spoken_words` / `index_scenes`) need the legacy search calls.

### 4. Deliver — moments with evidence, or an honest no-match

- Give the moments as `mm:ss–mm:ss` with the words that matched (quote the transcript, or the `text` of each search hit), and the `player_url` of each clip when one was produced.
- **Nothing matches: say so plainly and do not stretch a loose match into the thing asked for.** A YouTube upload can be an excerpt of a longer talk. Offer the nearest moment, clearly labelled as such, or ask for another video.
- If a clip of the matches is wanted, hand Produce the ranges (seconds, with a few seconds of padding on each side — it reads better) and the `m-` id. Do not cut it yourself.
- Bengali: for Chemistry lectures and study material, deliver the moments and quotes in Bengali when the user asked in Bengali. Translate a quote only by labelling it as a translation of the timestamped original.

## Return contract

Return exactly this, nothing else:

- **phase:** search.
- **video_id:** the `m-` id used.
- **path:** fast / index, with one line why.
- **moments[]:** each with `start_s`, `end_s`, `mm:ss range`, `quote` (transcript text or search-hit text), and `player_url` if a clip exists.
- **answer:** the written answer (if `ask` was used), with the moments it came from.
- **counts_or_filters:** aggregate/query results, if any — raw numbers, labelled.
- **no_match:** true/false; if true, the nearest moment offered (labelled) or "none offered".
- **registry_updated:** yes/no.
- **not_checked / blocked:** anything unverified, and what is needed next.

## Rules

- Never claim a moment without a timestamped quote behind it. A claim with one weak source is unverified — say so.
- Never re-run a write job. Never upload a video the registry already has.
- Never present a price, availability, or account state as current — this phase reads videos, not live state.
- If the transcript is in a language the user did not expect, say which language it is before translating anything.
