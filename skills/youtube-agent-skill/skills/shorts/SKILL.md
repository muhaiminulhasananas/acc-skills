---
name: youtube-agent-skill-shorts
description: "Use when the youtube-agent-skill needs its Shorts phase — finding the Shorts already hiding inside a long video and writing each one, using the transcript to pick self-contained moments. Triggers inside the skill only, when the ask is 'cut this into Shorts', 'clip this', 'repurpose this video', or 'what should I clip'. Do NOT use for a Short written from scratch with no long video behind it (run the script phase), for publishing or scheduling a Short (use youtube-automation phases 5-6), or for clipping a moment that only makes sense inside the long video."
---

# Shorts (youtube-agent-skill phase 4)

A Short cut out of a long video is not a clip of the best moment. It is a moment that survives without the video around it, which is a much smaller set.

## Inputs

- The long video's transcript (`.srt`, `.vtt`, or whisper `.json`) with timecodes.
- The long video's approved script, so the Short keeps the facts the long video sourced.

## Steps

1. Read the transcript and find spans of 20–55 seconds where all three are true: it opens on a complete thought (when the first sentence needs the previous minute, it is not a Short); there is a turn in it — a claim, then something that complicates or proves it; it ends on a line, not a trail-off.
2. Rank the candidates and show the user the top five with their timecodes and first line, so they can reject one without reading the whole transcript.
3. For each chosen Short, write a NEW first line. The long video's line assumes context this viewer does not have. Score the new first line with `scripts/hookscore.py` (English) or by hand against the five properties (Bengali — the scorer's patterns are English).
4. Write on-screen text for the first two seconds, in different words from the spoken line.
5. Write a loop point: what the last line sets up so the first line answers it.
6. Add a vertical framing note: what gets cropped out of a 16:9 frame and whether that matters.

## Return contract

- `candidates`: top five spans with timecodes, first line, and the turn in each.
- `shorts.md`: one entry per chosen Short — new first line with its hook score, on-screen text for the first two seconds, loop point, vertical framing note, source timecodes.

## Rules that never bend

- Never cut a Short from an unapproved video. The long video's facts must be sourced first.
- Never reuse the long video's first line as the Short's first line. The Short's viewer has no context.
- Never pick a span that needs the previous minute. A Short that needs context is not a Short.
- Never invent a number, a result, or a source in a Short's new first line.

## Example

Input: transcript of the 60 s ShopExample video. Output: five candidates; top three chosen — 0:08–0:38 "10 minute-e delivery sombhob, kintu ashol khoroch koto?" (The Question, verdict 82 STRONG), 0:38–0:52 rider-pay turn (new first line "Rider proti order-e pay 40 taka — ar tumi dao koto?", verdict 78 STRONG), 0:52–1:00 COD turn (new first line "Dhakar 87% manush delivery-te cash dey — keno?", verdict 74 STRONG); each with on-screen text different from the spoken line, a loop point, and a vertical framing note (rider's bike crops out on the right — reframe to centre).
