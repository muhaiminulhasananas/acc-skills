# YouTube Policy Honesty (youtube-automation)

Read this before any video is published. The skill enforces these rules; the user is responsible for the channel.

## Automated and faceless content

- YouTube allows AI-assisted content, but fully automated faceless channels face extra scrutiny: reused or repetitive content can be demonetized, and inauthentic behaviour can lead to channel action. The skill reduces the risk (original scripts, real narration, real value per video, human approval on every video) but cannot remove it. The user decides whether to run a faceless channel with this risk known.
- Every video the pipeline makes is original: generated script, generated or licensed visuals, the channel's own narration. No re-uploaded content, ever.

## Synthetic media disclosure

- When narration, visuals, or voice are AI-generated, the upload declares it (`containsSyntheticMedia: true` in `metadata.json`, passed to the upload). YouTube requires disclosure for realistic synthetic media. The phase-5 review checks the flag is set correctly.

## Misleading metadata

- Titles, descriptions, and thumbnails must describe what the video actually contains. No clickbait, no "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no power-word stuffing, no placeholder links, no invented statistics. The phase-4 package rules and the phase-5 review enforce this.

## Made for kids

- The upload defaults to `selfDeclaredMadeForKids: false`. When a video is directed at children, the user must say so at approval time and the flag is set to true — the skill never guesses. A kids-directed video uploaded as not-made-for-kids violates YouTube policy.

## Comments and engagement

- Comment replies are drafts only until the user approves each one (phase 7). No auto-replies, no spam, no links in replies, and a daily cap the user sets. Spam, scam, and toxic comments are quarantined, never replied to.

## What the skill never does

- Never downloads, re-cuts, or re-uploads another creator's video.
- Never buys views, subscribers, or engagement.
- Never uses misleading thumbnails or metadata to gain clicks.
- Never publishes without the user's explicit approval of the exact video and metadata.
