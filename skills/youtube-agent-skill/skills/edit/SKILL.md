---
name: youtube-agent-skill-edit
description: "Use when the youtube-agent-skill needs its edit phase — turning a raw recording's transcript into an edit decision list, or reading a YouTube Studio audience-retention export to find where viewers actually leave and what to change. Triggers inside the skill only, when the ask is 'tighten this video', 'cut the dead space', 'why do people stop watching', a pasted retention chart or CSV, or 'fix my pacing'. Do NOT use for cutting media itself (use claude-code-video-toolkit), for a transcript that does not exist yet (get one first with video-transcript-downloader or whisper), or for guessing timings without a transcript."
---

# Edit (youtube-agent-skill phase 3)

Two reads of the same video: what to cut, and where people left. Both end in one change, not a list of twenty.

## Inputs

- A timestamped transcript (`.srt`, `.vtt`, or whisper `.json`) for the edit decision list.
- A YouTube Studio audience-retention export (CSV, two columns: position and percentage still watching) for the retention read, plus the transcript when the tool should name what was being said at each drop.
- No transcript yet: ask for one, or produce one first — `whisper`, `faster-whisper`, or the caption track YouTube generates on an unlisted upload all work. Never guess at timings.

## Steps

1. Run `scripts/deadair.py` on the transcript (default dead-air floor 0.45 s). It finds three things: DEAD gaps longer than the floor, trimmed from the middle so both sides keep a breath (cutting flush against speech makes a tightened take sound gasping); FILLER cues that are nothing but "um", "so yeah", "basically"; REPEAT sentences restarted, compared against the last cue that was actually speech, not the literal previous cue, because most retakes have an "um" between the two attempts.
2. Check the report against the footage before trusting its runtime: a 40% cut on the report is a 40% cut of speech, and a video with a long silent demo makes that number wrong.
3. Run `scripts/retention.py` on the export (with `--duration` in seconds, and `--transcript` to name what was said at each drop). It reports three different problems with three different fixes: HOOK LEAK — what is lost in the first 30 seconds (under 25% is healthy; always the first thing to fix, and always the first fifteen seconds of script, never the edit); CLIFFS — single steep drops, a topic change with no signposting, a sponsor read, a long setup; SLIDE — the steady bleed across the middle (a flat slide is pacing, and the fix is cutting, not rewriting).
4. Name the single biggest leak and one change for it. Then, only when asked, the rest.
5. When the hook leak is healthy and the slide is flat, say the video is fine and the problem is packaging — send the user to the package phase.

## Return contract

- `edl.md`: edit decision list with timecodes (kind, start, end, seconds, reason), total seconds removed, and the runtime the video lands on.
- `retention.md`: hook leak percentage with the healthy/leaking/severe verdict, cliffs with timecodes and what was being said there, slide rate across the middle.
- `one fix`: the single biggest leak and the one change for it, named first.

## Rules that never bend

- Never cut media. This phase prints an edit decision list; the user applies it in their editor.
- Never guess at timings. No transcript, no edit decision list.
- Never present the cut percentage as the cut of the whole video when the video has silent sections — check it against the footage first.
- Never hand back five fixes. One leak, one change, then the rest only when asked.

## Example

Input: transcript `shop-example-10min.srt` (44 s, 31 cues) plus retention CSV from Studio. Output: `edl.md` — 4 cuts (1 DEAD 0.8 s gap at 12.3 s, 2 FILLER "um" cues, 1 REPEAT restart at 28.1 s), 2.1 s removed, 41.9 s out (4.8% shorter); `retention.md` — hook leak 18% (healthy), one cliff −3.4% at 31 s ("rider pay" section, no signpost before the number), slide 0.12% per unit; one fix — signpost the rider-pay number before saying it ("rider koto pay, seta bolchi — age dekho khoroch ta kothay jay").
