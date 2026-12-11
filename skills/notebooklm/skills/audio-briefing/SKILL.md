---
name: notebooklm-audio-briefing
description: "Turn a source-grounded summary into a narrated audio briefing with the generate_podcast skill — the NotebookLM audio-overview equivalent, built from the user's own documents. Use when the user wants to listen to a spoken summary of a paper, notes or document instead of reading it."
---

# Audio Briefing

A narrated audio overview of the material — built from the user's own documents, not from NotebookLM's live service (which Muse cannot reach).

## Script first, then narrate

- Write the spoken script from the source-grounded summary (study-outputs agent) before any audio is made.
- The script covers: what the paper is about, its key findings, and what matters most — in the user's language, in plain spoken words, not written prose read aloud.
- Keep it to the length the user asked for; a briefing that rambles is not a briefing.

## Stay faithful

- Every claim in the script traces to a real section or page of a source. Narration must not add facts the summary didn't have.
- Say plainly in the script when the sources leave something open — don't smooth over a gap with confident-sounding filler.

## Deliver

- Use the generate_podcast skill to produce the audio from the script.
- Hand back the audio plus the written script, so the user can read along or check a claim.

## Honest scope

- This is a narration of a summary of the user's documents. It is not NotebookLM's audio overview and cannot use NotebookLM's voices, dialogue format or live notebook content.

## Return contract

Hand back the audio and its script. A script with an untraceable claim is re-written before recording, not recorded and apologised for later.
