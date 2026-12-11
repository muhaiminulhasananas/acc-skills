# Platform Policy Honesty (social-auto-upload)

Read this before any video is published. The skill enforces these rules; the user is responsible for each account.

## Automated posting

- YouTube allows AI-assisted content, but fully automated faceless channels face extra scrutiny: reused or repetitive content can be demonetized, and inauthentic behaviour can lead to channel action. See youtube-automation `references/policy.md`.
- TikTok prohibits inauthentic behaviour and spam: bulk automated uploads, repetitive re-uploads of the same video across many accounts, and misleading engagement can lead to removal or account action. One video published once per account, with a human approval per platform, stays inside the normal creator flow; a schedule that posts the same video to many accounts at once does not.
- Douyin, Bilibili, Xiaohongshu, Kuaishou, WeChat Channels, and Weibo each run their own originality and review checks. Re-uploaded, watermarked, or lightly re-edited copies of other creators' videos are removed, and repeat violations restrict the account. This skill publishes only the user's own original video.
- This skill never hides automation from a platform (no stealth scripts, no automation-detection evasion). A platform that detects automated browser driving may restrict the account — the skill publishes through the platform's own route or stops at the gate.

## Synthetic media disclosure

- When narration, visuals, or voice are AI-generated, the upload declares it where the platform asks: YouTube `containsSyntheticMedia`, TikTok's AI-generated content label in TikTok Studio, and the equivalent label on other platforms. The phase-3 approval shows the disclosure flag per platform, and phase 4 sets it. A video whose synthetic-media flag is wrong never passes approval.
- The ShopExample test video is AI-narrated (Bengali narration generated from the approved script) — its packages carry `containsSyntheticMedia: true`.

## Misleading metadata

- Titles, descriptions, captions, and covers must describe what the video actually contains. No clickbait, no "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no power-word stuffing, no placeholder links, no invented statistics. The prepare phase and the approve phase enforce this per platform.

## Made for kids

- The upload defaults to not-made-for-kids on every platform that asks. When a video is directed at children, the user must say so at approval time for that platform and the flag is set — the skill never guesses.

## What the skill never does

- Never downloads, re-cuts, or re-uploads another creator's video.
- Never buys views, followers, or engagement.
- Never uses misleading thumbnails, covers, or metadata to gain clicks.
- Never publishes without the user's explicit approval of the exact video and metadata for that platform.
- Never posts to Instagram or Facebook.
