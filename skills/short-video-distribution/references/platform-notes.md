# Platform Notes (short-video-distribution reference)

Limits and API behaviors change; verify against current platform docs or the
connected tool at run time. This file records what to verify and the shape of
each path, not eternal numbers.

## Per-platform metadata shapes
| Platform | Fields | What to verify live |
| --- | --- | --- |
| TikTok | caption (hook first line), hashtags, privacy, duet/stitch/comment toggles, branded-content toggle | caption cap, account duration cap, disclosure UI/API fields |
| YouTube Shorts | title, description, privacy (public/unlisted/private), paid-promotion flag, altered-content disclosure, audience (made-for-kids) | Shorts duration/aspect eligibility, title cap |
| Instagram Reels | caption, hashtags, cover frame, branded-content label, collaborators | caption cap, hashtag cap, professional-account requirements |

Historical reference points (re-verify): captions around 2,200 characters on
TikTok/Reels; YouTube titles 100, descriptions 5,000; Reels hashtags capped
around 30; Shorts eligibility historically under 60s, later extended to
3 minutes for vertical/square. Treat all as stale until checked.

## File preparation
```bash
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json "$VIDEO"
# Reframe to 9:16 center crop, re-encode H.264 + AAC
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:v libx264 -c:a aac out.mp4
# Loudness-normalize toward platform expectations (verify target)
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out.mp4
```
Safe zones: keep captions/faces out of roughly the top 10% and bottom 20%
(platform UI overlays). Burned-in captions must survive those overlays and
remain legible at phone size; provide caption files where supported.

## Publishing paths in detail
1. **Connected publishing tool / scheduler MCP:** OAuth already done by the
   user; respect plan limits and approval states; confirm the tool reports
   per-platform post IDs and final status, not just queue acceptance.
2. **Official APIs (user's own developer apps):**
   - YouTube Data API `videos.insert`: quota costs per upload; unverified
     API projects upload as private until audit — surface before promising.
   - TikTok Content Posting API: unaudited clients restricted to private;
     query creator info for allowed privacy levels and max duration first.
   - Instagram Graph API: professional account; create REELS container from
     public video URL or resumable upload for local files; poll container
     status until FINISHED, then publish; errors surface at container stage.
3. **Manual upload sheet:** file path + per-platform text/privacy/disclosure/
   time. The right answer when nothing is connected; do not improvise a
   browser-login upload instead.

## Scheduling and verification
- Confirm timezone once, store with offset, report back in the user's zone.
- Scheduled = tool confirms queued with time; report immediately, no polling.
- Immediate uploads process asynchronously (TikTok/Reels especially): poll
  status briefly, then report processing state with how to check later.
- Never re-upload on a processing response; duplicates split engagement and
  can trip spam systems. Ambiguous timeout: query status by idempotency key
  or recent posts before any retry.
- Rights/music claims can mute or block after upload; final status check
  includes claim state where the tool exposes it.

## Caption craft checklist
Hook in first line (curiosity or payoff, honestly delivered); searchable
plain words over cleverness; one call to action maximum; hashtags specific
(3–5 TikTok, relevant set on Reels, minimal on Shorts title); no "link in
bio" unless true; no fabricated metrics/testimonials; disclosure language
where required even when using platform toggles.
