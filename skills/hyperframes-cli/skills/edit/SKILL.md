---
name: hyperframes-cli-edit
description: "Use when a HyperFrames composition needs changing — move, trim, split, or delete a clip, set a clip's edges, duplicate a clip, apply several edits at once, add a music beat grid, or reuse a block from the registry. Do NOT use to verify or render — edit only changes, then check re-runs. Phase 3 of hyperframes-cli — runs when the user asks for a change, after the check phase has verified the current state."
---

# Edit (HyperFrames CLI, Phase 3)

Make the edits Studio itself makes, so the result stays in Studio's shape. Preview each edit before applying it, keep the receipt, and never hand-edit back what `history undo` can revert.

## Steps

1. **Read the timeline before editing.** Run `npx hyperframes timeline --json` and read the rows: `id`, `kind`, `trackKind`, `absStart`, `absEnd`, `file`, `trackIndex`, `src`, `volume`, `nested`, `host`. Compare clips across nesting with `absStart`/`absEnd` and `file`, never with local `start`/`end`. Use the jq one-liners from the timeline reference to answer "what plays at time T", "find a clip by id or src", and "gaps and overlaps within a kind". Run `timeline ids` to stamp missing ids — edit commands take the `#id` ref.
2. **Preview each edit with `--plan`, then run it for real.** Run `npx hyperframes timeline move|trim|split|set|duplicate|delete <ref> … --plan --json` to preview one edit, then run it again without `--plan`. `--start`, `--end`, and `--duration` set one edge or the length. An edit is refused when the clip would overlap a neighbour (pass `--overwrite`, or move the neighbour first) or end past its composition — raise the root's `data-duration` first, because no command changes `data-duration`.
3. **Apply several edits at once with a plan file.** Write a JSON file such as `[{"verb": "move", "ref": "#outro", "time": "9"}]`, then run `npx hyperframes timeline apply plan.json --json`. Each run prints a `receipt`; save it — `npx hyperframes timeline undo receipt.json` reverts it.
4. **Use project history for undo, never hand-editing back.** At the start of a turn, run `npx hyperframes history begin --who <you> --label "<plan>"`, then `history --since mine --who <you>` to see what the user changed, and build on their edits. A check failed or the user says it got worse: `npx hyperframes history undo --who <you>`. End the turn with `history end`. Every write is kept and can be undone.
5. **Add a music beat grid with `beats` when the video is cut to music.** Run `npx hyperframes beats ./my-video --json`. The project must contain a local music `<audio>` source marked `data-timeline-role="music"` (an id containing `music`, `bgm`, or `soundtrack` is also recognized). It decodes the file with FFmpeg, tracks its beats, and writes `beats/<audio-relative-path>.json`. If the track has no steady beat it fails and writes nothing; if FFmpeg is missing, run `doctor`. For a whole video cut to a music track, route to the `hyperframes` skill's film reference.
6. **Reuse blocks from the registry with `catalog` and `add`.** Run `npx hyperframes catalog` to list reusable blocks and components, and `npx hyperframes add <block>` to add one (the `hyperframes-registry` skill owns the registry itself). Never hand-copy a block's files into the project — `add` sets up the structure.
7. **Route media and sound work to the `media-use` skill.** `media-treatment`, `grade-compare`, `remove-background`, `tts`, `transcribe`, `beats`, and `normalize-audio` produce assets (narration audio, transcripts, transparent video, grades) that get dropped into a composition. This skill calls them and reads their outputs; voice selection, Whisper model rules, and the TTS → transcript → captions chain belong to `media-use`. `captions` is not a command: run `transcribe`, then read the `hyperframes` skill's captions reference.

## Example

**Input:** "Move the outro to 9 seconds and trim the intro to 2 seconds."

**Output:** `timeline --json` read first (`#outro` at 11.5 s, `#intro` 0–3 s); `timeline move #outro --start 9 --plan --json` previewed, then run; `timeline trim #intro --end 2 --plan --json` previewed, then run; the receipt saved; `check` re-run to verify nothing now overlaps.

**Input:** "I changed the headline in Studio — build on that."

**Output:** `history begin` run at the turn's start, `history --since mine` read to see the user's edit, the new work built on top of it — the user's change never overwritten, never hand-edited back.

## Return contract

Return to the coordinator: the timeline read (clips touched, with `absStart`/`absEnd` before and after), each edit's `--plan` preview and its result, the receipt path for any `apply`, the `history` label used, and the `check` re-run verdict after the edits. If an edit was refused, return the refusal reason and the fix (move the neighbour first, or raise `data-duration`).

## Rules that never bend

- **Preview with `--plan` before applying.** No blind timeline edits.
- **Never hand-edit back a change.** `history undo` is the revert path.
- **No command changes `data-duration`.** Raise it in the HTML first.
- **Never hand-copy registry blocks.** Use `add`.
- **Preserve user changes.** Build on their Studio edits; never overwrite them.
