---
name: web-artifacts-builder-deliver
description: Phase 4 of web-artifacts-builder — hand over the artifact through its card with its VERIFIED or DRAFT ONLY label, share publicly only when the user asks, and list what the user still needs to do. Use last, after verification.
---

# Deliver (Web Artifacts Builder, Phase 4)

Hand the artifact over plainly: what it is, whether it is proven, and what is still open. Delivery never upgrades the verdict.

## Inputs

- The artifact slug and kind from the build phase.
- The verify phase return: render route, checklist, label (VERIFIED or DRAFT ONLY), open items.
- The spec file, for the one-line description of the job.

## Steps

1. Get the card: when the artifact tools exist, `artifact.status` with the slug returns the `card.widget_id`; pass it to `widget.present` so the user receives the artifact through its card. **Standalone-file fallback:** when no artifact object exists, there is no card — hand over the HTML file path instead, state plainly that it is a standalone file (no artifact object, no public link), and note that a browser-capable agent can rebuild it as an artifact for a card and a shareable link.
2. Tell the user which kind they have — private Muse app, public page, hosted deployment, or standalone file — and whether it is a preview or the published version.
3. State the label exactly as verification gave it: **VERIFIED** with the five checks passed, or **DRAFT ONLY** with the open items listed. Never soften a DRAFT ONLY into "ready" or "finished".
4. Share publicly only when the user asks for a public link in so many words: run `artifact.share` and give them the exact URL it returns. Sharing needs a static artifact — a fullstack app has no public link, and a shared page serves a static snapshot, so an app's saved data never leaves. Every publish and every later update needs a fresh one-tap approval; approvals never persist.
5. List anything the user still needs to do: connecting an account, adding a domain, approving a publish, supplying missing content.
6. Warn before any deletion: deleting an artifact is permanent — it removes the artifact and its data, tears down hosting, and revokes any public share. Never delete without the user's explicit say-so for that artifact.

## Rules

- Never present the card, a page address copied from the page, or any other URL as the public link — only the exact URL `artifact.share` returns opens for other people.
- Never share, email, message, or post the artifact on the strength of a hint ("so investors can see it") — only on an explicit ask for a public link.
- Never claim a hosted deployment is live until the deployment status was checked and the main flow was run on the returned URL.

## Return contract

Return to the coordinator: `card_presented:` yes / no (no, with the file path, on the standalone-file fallback), `label:` VERIFIED or DRAFT ONLY restated, `public_url:` the exact URL from `artifact.share`, or none, and `still_to_do:` the list from step 5.
