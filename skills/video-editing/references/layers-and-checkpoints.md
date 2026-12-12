
# Layers, Checkpoints, and Generated Assets in Depth

## Layer discipline

The stack — capture (Screen Studio / raw camera / desktop capture with
real-time context) → organisation (transcribe, label topics, plan structure,
find dead sections, write the EDL, scaffold commands/compositions) →
deterministic cuts (FFmpeg) → programmable composition (Remotion) →
generated assets (ElevenLabs / fal.ai) → human polish (Descript/CapCut) —
works because each layer has one job. Don't skip layers on complex work and
don't make one tool do everything. The organising layer is structure, not
final taste: a good brief to it reads "here is the transcript of a 4-hour
recording; identify the 8 strongest segments for a 24-minute vlog and give
FFmpeg cut commands for each." For measured, reference-driven work, chain a
taste-distillation pass into a taste-application pass, then return here for
editor and final-output review; those passes can run on existing footage —
generation is optional. Compression, not generation, is the value: AI
compresses, structures, and augments real footage.

## Checkpoint and state discipline (editors and DAWs)

Before live editor/DAW changes, save a versioned project checkpoint and
verify the file exists; save and verify another after the changes. An API
readback proves in-memory state, not that anything was saved. Keep rendered
media, editable projects, and creative approval as three separate states in
every handoff — "rendered" is not "approved", "approved" is not "saved".
Check a bridge's capability handshake before invoking newer commands, and
never enable upload or training-data telemetry as a side effect of a
creative task; use a supported local control path when consent or capability
is absent.

MIDI-driven audio: verify pitches against the receiving rack's note mapping
and audition the result — successful clip creation can still produce
silence. Reconstructed projects: validate through native load *and* save,
sort events in timeline order, verify sample links and mute states, then
check and audition the exact exported audio for unintended silence. XML
parsing alone proves neither that the DAW accepted every clip nor that the
output is audible.

## Deterministic-cut recipes (exact forms)

```bash
ffmpeg -i raw.mp4 -ss 00:12:30 -to 00:15:45 -c copy segment_01.mp4
while IFS=, read -r start end label; do   # cuts.txt: start,end,label
  ffmpeg -i raw.mp4 -ss "$start" -to "$end" -c copy "segments/${label}.mp4"
done < cuts.txt
for f in segments/*.mp4; do echo "file '$f'"; done > concat.txt
ffmpeg -f concat -safe 0 -i concat.txt -c copy assembled.mp4
ffmpeg -i raw.mp4 -vf "scale=960:-2" -c:v libx264 -preset ultrafast -crf 28 proxy.mp4
ffmpeg -i raw.mp4 -vn -acodec pcm_s16le -ar 16000 audio.wav
ffmpeg -i segment.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy normalized.mp4
ffmpeg -i input.mp4 -vf "select='gt(scene,0.3)',showinfo" -vsync vfr -f null - 2>&1 | grep showinfo
ffmpeg -i input.mp4 -af silencedetect=noise=-30dB:d=2 -f null - 2>&1 | grep silence
```

Scene threshold 0.3 is moderate sensitivity; silence at -30 dB for 2 s finds
dead air. Highlight extraction combines transcript with scene timestamps:
ask for the 5 most engaging 30-second clips, then verify each stands alone.

## Composition and generated assets

Remotion earns its place for overlays (text, branding, lower thirds), data
visualisation (charts, animated numbers), motion graphics/transitions,
reusable scene templates, and annotated product demos. A composition is
`Sequence`s of `Video` and overlay `AbsoluteFill`s on a frame timeline
(`useCurrentFrame`), rendered with
`npx remotion render src/index.ts <CompositionId> output.mp4`; see
remotion.dev/docs for the API. Generate only missing assets. ElevenLabs
voiceover: POST to `api.elevenlabs.io/v1/text-to-speech/<voice_id>` with the
key in an `xi-api-key` header from the environment, a model such as
`eleven_turbo_v2_5`, and voice settings (stability ~0.5, similarity boost
~0.75) as starting values. fal.ai covers background music, sound effects
(e.g. a video-to-audio model such as ThinkSound), transition sounds, insert
shots, thumbnails, and b-roll that doesn't exist. VideoDB, when configured,
can generate voice, music (prompt + duration), and sound effects inside its
collection API, and its smart reframe does AI-guided subject tracking for
vertical targets (`video.reframe(..., target="vertical", mode=smart)`).

## Platform formats and tool strengths

| Platform | Aspect | Resolution |
|---|---|---|
| YouTube | 16:9 | 1920x1080 |
| TikTok / Reels | 9:16 | 1080x1920 |
| Instagram feed | 1:1 | 1080x1080 |
| X / Twitter | 16:9 or 1:1 | 1280x720 or 720x720 |

Centre-crop reframes: `crop=ih*9/16:ih,scale=1080:1920` (vertical),
`crop=ih:ih,scale=1080:1080` (square) — only when the subject stays centred.
Tool strengths/weaknesses: organisation/planning/code generation (not taste);
FFmpeg deterministic batch work (no visual UI); Remotion repeatable
templates (learning curve); Screen Studio polished capture (screen only);
ElevenLabs voice/music/SFX (not the workflow centre); Descript/CapCut final
pacing/captions/polish (manual, not automatable). Final polish is human:
pacing, cleaned auto-captions, colour, final mix, platform export. Related:
`fal-ai-media`, `videodb`, `content-engine` for distribution.

## Fusion preset bundles: what the evidence does and doesn't say

Two preserved bundles illustrate provenance discipline. A restrained
"production v1" set — highlight bloom (threshold 0.70, gain 0.12, 6 px, 22%
blend, no exposure/colour-gain node), opposing red/blue fringe (normalised
offsets ∓0.001 ≈ ∓1.92 px at 1920 wide, original green/alpha routing,
duplicated edge pixels), and a Sobel/luminance-mask halo (2 px, gain 0.10,
25% blend, mask recomputed per frame, no image translation, no object
detection/tracking) — passed two-source still review, native import,
parameter/connection readback, save/reopen, six 30-frame 1920x1080 renders,
and an idempotent Lua installer run that left earlier bundles untouched.
Wiring is explicit per preset (e.g. bloom: MediaIn → bloom input → MediaOut;
fringe: MediaIn feeds both offsets and the red copy's background, blue copy
to MediaOut; halo: MediaIn feeds contour and halo inputs). Alpha claims rest
on node routing/disabled alpha processing only — H.264 proof renders carry
no alpha. An older "V28" set is preserved as technical compatibility
examples, explicitly not production defaults: bloom blows highlights, the
RGB graph remaps channels (selectors 4/3/2 via the registered
`ChannelBoolean` node with Background/Foreground inputs — an earlier file
used an unavailable registry ID and invalid input name) with slight scale
and smear plus a strong green tint rather than true spatial displacement,
and the halo is a static rectangular mask with a translated full-frame
border. Installers (macOS `fuscript -l lua <absolute path>`, settings beside
the installer, user Fusion/Macros folder) preflight sources, refuse
conflicting installed bytes, verify readback, allow identical reruns, and
never replace prior versions. Import route is
`TimelineItem.ImportFusionComp` with the installed path into a new
composition or duplicated clip, adding MediaIn/MediaOut boundaries around
the serialized graph. Provenance files record shipped hashes and sanitised
verification summaries (evidence hashes retained separately); bundles ship
no source footage, native project, or proof renders, and packaging does not
rerun the native app. Lesson: technical compatibility ≠ visual approval;
starting values always need shot-specific review.
