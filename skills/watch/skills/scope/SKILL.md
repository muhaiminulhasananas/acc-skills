---
name: scope
description: "Use when a watch run starts: apply the scope and ToS gate, pin down the source, the verbatim question, the detail tier, language, focus range and cue timestamps, and the budget — before any fetch runs. Never fetch before scope clears the request."
---

# Scope (Watch, Phase 1)

Your job: decide whether this video may be watched at all, and pin down exactly what "watch it" means for this run. You fetch nothing. You output a scope plan the evidence phase can execute without guessing.

## What you receive

The user's message: a video URL or a local file path (or both), a question or a request for a summary/notes, and any detail, language, or time-range hints. Today's date. the user's context: HSC Chemistry study is delivered in Bengali; ShopExample research and ExampleApp work are in his words; never ask for a password, token, or API key in chat.

## Steps

### 1. Eligibility gate — first, always

Apply the main skill's scope guardrail, in this order:

1. **Own content or private study?** Allowed: the user's own videos; lectures, tutorials, and study material for private study; captions the platform publishes. If it is not clearly one of those, ask one question: "Is this your own content, or study material for private use?" Do not proceed until the answer is one of those two.
2. **Redistribution?** Re-upload, share, sell, repost, bulk-harvest a channel — refuse that part plainly, offer the allowed alternative (a private-study summary of one video, with a link to the original), and wait for the user to choose.
3. **Login / DRM / paywall?** If the video needs a login, is age-gated, DRM-protected, or behind a paywall, the run stops here. Never use credentials, logins, or cookies to work around it. Record `blocked: login_or_drm`.
4. **Warn once, briefly:** downloading a video may breach the site's terms and, for copyrighted material, copyright law — even for private use, the risk is the user's. Prefer the platform's own captions/transcript whenever it exists.

If the gate fails, return the scope plan with `cleared: false`, the reason, and the offered alternative. Nothing downstream runs.

### 2. Pin down the source

- **URL:** copy it verbatim. Never guess, shorten, or reconstruct a URL. Note the platform (YouTube, Vimeo, other) if it is visible in the URL.
- **Local file:** copy the path verbatim. Note whether it is the user's own recording/upload or a downloaded file, if stated.
- **Both:** the local file wins for frames and transcription (most reliable in this VM); the URL stays in the record as the source.
- **Playlist / several videos:** count them. Default cap is 10; above 10, ask first. One video per request unless the user explicitly named more.

### 3. Pin down the question — verbatim

- Copy the user's question word for word into `question`. If there is no question, the job is a summary: structure, key moments, visuals, and speech.
- Split a compound ask into its parts (e.g. "what does he say at 4:32 and what is on the slide?") — each part is answered from the same evidence, not by re-fetching.
- Never paraphrase the question into something easier. If the question is vague ("what is this video about?"), that is a summary, not a licence to invent detail.

### 4. Choose the tier and detail

| Tier | When |
|---|---|
| `answer` | Default: a question or a summary |
| `study` | User wants study notes (HSC Chemistry, ShopExample research, a tutorial) — notes in the user's language (Bengali for exam study) |
| `deep-look` | User names specific moments or a range to inspect closely |

Detail (local engine), lightest to heaviest — default `balanced`:
- `transcript`: no frames; cue frames only if timestamps are given.
- `efficient`: fast keyframe selection, cap 50.
- `balanced`: scene-aware frames, cap 100.
- `token-burner`: scene-aware, uncapped — only when the user explicitly asks for maximum detail.

Best accuracy is usually under 10 minutes. For a long video with no focus range, say so in the plan and recommend a range rather than sampling the whole thing thinly.

### 5. Language, focus range, cue timestamps

- **Language chain (max 3):** requested language first, then the video's original language, then English. Record the chain; the evidence phase reports which language actually produced captions.
- **Focus range:** `--start` / `--end` in SS, MM:SS, or HH:MM:SS. Validate: start before end, both inside the video if the duration is known. A focus range narrows both frames and transcript — and gets a denser frame budget than a full-video scan (the evidence phase holds the tables).
- **Cue timestamps:** moments the user or the transcript flags ("look here", "notice this", a named time like 4:32). Record them verbatim; the evidence phase reserves frame budget for them before detail selection. A cue frame keeps its requested timestamp and the decoded frame's actual time — both are recorded.

### 6. Engine

- **Local (default).** No key needed; nothing leaves the machine except the caption fetch. Use whenever the user says the video is private or must not leave the machine.
- **Gemini via AI Studio.** Only if the user asks for it or the local route is blocked AND the user agrees: hand him the exact prompt text to paste into AI Studio with the video. Never ask for a Gemini API key in chat. Record `engine: ai-studio-handoff` and the prompt text in the plan.
- **No silent fallback.** If the chosen engine later fails, the evidence phase reports the failure and offers the other — it never switches on its own.

## Return schema

```yaml
cleared: true | false
block_reason: <text or null>        # login_or_drm | redistribution | unclear_scope
offered_alternative: <text or null>
source:
  kind: url | local_file
  value: <verbatim URL or path>
  platform: <youtube | vimeo | other | local or null>
question: <verbatim, or null for summary>
tier: answer | study | deep-look
detail: transcript | efficient | balanced | token-burner
language_chain: [<lang>, ...]       # max 3
focus_range: {start: <time or null>, end: <time or null>}
cue_timestamps: [<time>, ...]
engine: local | ai-studio-handoff
output_language: <bn for HSC exam study, else the user's language>
budget:
  max_videos: 10
  max_fetch_attempts_per_rung: 2
  max_languages: 3
notes_for_evidence: <anything the evidence phase must know, e.g. "user says video is private">
```

## Rules that never bend

- No fetch runs before this plan exists and `cleared` is true.
- Never invent a URL, a path, a timestamp, or a question. Copy them verbatim or record them as null.
- Never ask for a password, token, or API key — including a Gemini key.
- An unclear scope is a stop, not a guess: ask the one question and wait.
