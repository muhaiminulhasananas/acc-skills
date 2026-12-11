---
name: transcript-reading
description: "Phase 1 of meeting-insights-analyzer: discover the user's meeting transcripts, notes or recordings, read them, and build the evidence base — dated meetings, speaker map, the user's turns with timestamps, and speaking statistics. Use only as a phase-1 agent for a meeting-insights analysis."
---

# Transcript Reading (meeting-insights-analyzer, Phase 1)

Your job is the evidence base. No analysis, no conclusions, no feedback — clean, dated, checkable facts about what was said and by whom.

## Inputs

- The meetings the user named: a folder, specific files, or a date range. If the user named nothing and no files are found, STOP and return exactly this: what is missing (transcript file, folder, or recording), which meeting it was for, and that no evidence base can be built without it. Never proceed on an empty input.
- The user's name or identifier in the transcripts, so you can tell their turns from everyone else's. If it is not given, infer it from the most frequent speaker label and say that you inferred it.

## Steps

1. **Discover the data.** List the transcript files in the folder (`.txt`, `.md`, `.vtt`, `.srt`, `.docx`). For each file, note its name, date (from the filename or the file itself) and format.
2. **Transcribe recordings first, if needed.** If the input is audio or video instead of text, use the transcribe_recordings skill (bounded chunks, resume without starting over) and work from the resulting transcript. Never analyse a recording you have not transcribed.
3. **Read every transcript.** Use `muse.read`. For each meeting, record:
   - Date, meeting name, duration if stated.
   - Meeting type: 1:1, team, review, customer, or other — from the name or context. Patterns differ by meeting type, and phase 3 needs this to compare like with like.
   - Source: Zoom VTT, Google Meet, Otter, Fireflies, Granola, or manual notes.
   - Speaker labels present, and which label is the user.
   - Whether timestamps exist, and whether speaker labels exist. If either is missing, note it — it limits what phase 2 can count.
4. **Extract the user's turns.** For the user only, list their speaking turns with timestamp, turn length (words), and the exact text. Keep the quotes verbatim — never paraphrase a quote.
5. **Compute the basic statistics** (only where the transcript supports them):
   - Total words spoken by the user vs. total words in the meeting (speaking ratio).
   - Per-person talk share: every speaker's words and share of all words, as a table — the user is one row among all speakers, not the only number. A meeting where the user speaks 20% and one other person speaks 60% reads differently from one where the user speaks 20% and the rest is evenly split.
   - Number of user turns, average turn length in words.
   - Questions asked by the user (turns ending in `?`) vs. statements.
   - Interruptions: user turns that cut off another speaker mid-sentence, and user turns cut off by others — only where timestamps or overlap markers make this visible.
   - Filler words per user turn: English — "um", "uh", "like", "you know", "actually", "basically", "sort of", "kind of". Bengali, when the meeting is in Bengali — "মানে", "আর কি", "তো", "আসলে", "যেমন". Count them, do not judge them.
6. **Flag gaps honestly.** Meetings with no transcript, no timestamps, no speaker labels, or an unclear user identity go in a gaps list with the reason. Never fill a gap by guessing.

## Output

Return the evidence base in this shape:

- **Meetings covered:** name, date, duration, type, source, format, timestamps yes/no, speaker labels yes/no.
- **Speaker map:** label → person (user marked clearly).
- **Per-person talk share:** one row per speaker — words spoken, share of all words in the meeting — per meeting.
- **User turns:** timestamp, words, verbatim text (keep the strongest turns, all of them if the meeting is short).
- **Statistics:** speaking ratio, turns, average turn length, questions vs. statements, interruptions given/received, filler-word counts — each with "from transcript" or "not computable" and why.
- **Gaps:** what could not be read or counted, and why.

No patterns, no findings, no advice. That is phase 2 and phase 3.
