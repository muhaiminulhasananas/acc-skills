# Editing Workflow Examples

## Long recording → shorts

Input: 90-min podcast video. Transcribe → search transcript for quotable claims, stories, disagreements → mark 8 candidate moments (30–60s) → cut 5 via EDL/FFmpeg frame-accurate → reframe vertical subject-aware → word captions → hook line first 2s → loudness normalize → export 1080×1920 + captions burned. QC each on phone. Titles from the claim, not "Podcast clip #3".

## Tutorial from screen capture

Capture at 1080p+ with clean desktop, cursor highlights. EDL from script/outline; cut mistakes/dead air (silence detection + review); zoom/pan to relevant UI regions (crop+scale segments); callout overlays for key steps; chapter markers; captions sidecar + burned variant. Speed-ramp boring waits (installs, renders) with on-screen note.

## Vlog structure

Hook (best moment/tease) → context → journey beats with b-roll cutaways → payoff → outro/CTA. Organize selects by beat before timeline; music bed ducked under dialogue; ambient audio kept for place feel; color match mixed cameras/phones.

## Demo/product video

Script to story (problem → action → result), rehearse/record app flow cleanly (see ui-demo skill for Playwright capture), voiceover script timed to actions, lower thirds for features, end card CTA. No real customer data on screen.

## Highlight extraction heuristics

Energy peaks (volume/laughter), topic shifts (transcript), quotable one-liners, visual variety. Candidate scoring: standalone comprehensibility > novelty > brevity. A short needing prior context fails; add 2s context setup or drop.

## Edit decision list example

```csv
start,end,label,purpose
00:03:12,00:03:48,hook,strongest claim cold open
00:00:05,00:00:40,intro,who/where/context
00:12:20,00:15:02,story,main anecdote
00:41:10,00:41:55,payoff,conclusion line
```

EDL is the contract: FFmpeg batch cuts, timeline assembly, and review all read the same table. Version it with the project.
