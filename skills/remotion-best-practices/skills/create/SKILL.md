---
name: remotion-best-practices-create
description: Use when starting a Remotion video from scratch or adding a composition to an existing project — Phase 1 of remotion-best-practices: scaffold the project, design the video (scenes, aspect, layout), register compositions and stills in Root.tsx, parameterize with Zod schemas, and derive duration and props with calculateMetadata. Do NOT use to animate anything (use the animate phase) or to render (use the render phase).
---

# Create (Remotion Best Practices, Phase 1)

Scaffold the project (or use the one that exists), design the video, and register every composition. Everything later — animation, media, rendering — reads these registrations first.

## Inputs

- The video brief from the user: what it is for, how long, which aspect (landscape 1920x1080, vertical 1080x1920 for Reels/Shorts, square 1080x1080), and the audience.
- Whether a Remotion project already exists in the folder. Inspect the current folder, including hidden files, before choosing where to scaffold.
- Any assets the user already has (logo, photos, audio, fonts). Missing assets are flagged `[NEED: ...]`, never invented.

## Steps

1. **Scaffold only if no project exists.** Check for `package.json` with a `remotion` dependency and a `src/Root.tsx`. If one exists, skip scaffolding entirely. If the folder is empty (or holds only disposable OS metadata such as `.DS_Store`), run `npx create-video@latest --yes --blank --no-tailwind .` in it. If the folder holds meaningful contents and no project exists, scaffold into a new subfolder named for the video (`npx create-video@latest --yes --blank --no-tailwind my-video`) and `cd` into it. Never scaffold inside an existing web app — the video is its own small project with its own dependencies, next to the app, not inside it.
2. **Open the preview before building.** As soon as the project can run, start Remotion Studio and open its preview in the browser before writing or changing the composition. Keep Studio running while you work so the user can see changes as they appear and steer. (The render phase owns the exact Studio commands; this phase requires the preview to be open before editing starts.)
3. **Design the video before writing code.** Write a scene list: one line per scene with its start and end in seconds, what appears, and what leaves. Decide the aspect first — it fixes width, height, and the layout grid for everything after. Keep text inside safe margins (at least 5% of the frame on every side) and size type for the smallest screen the video will be watched on. If the video is a timeline of clips, give every clip that should be edited independently its own authored JSX node. If it has multiple subsequent scenes, plan each scene as its own component.
4. **Register compositions in `src/Root.tsx`.** One `<Composition>` per video with a unique `id` (the id is what the render CLI takes), `component`, `durationInFrames` expressed as `fps * seconds`, `fps`, `width`, `height`, and `defaultProps`. Use `<Still>` for single-frame outputs (thumbnails, OG images). Never use magic frame counts — `durationInFrames={30 * 10}` for 10 seconds at 30 fps, not `300`.
5. **Parameterize with a Zod schema.** Define the props with `z.object(...)`, export the schema and the inferred type, pass `schema` and `defaultProps` to the composition. Props passed at render time shallow-merge over `defaultProps`. Keep data props small — fetch big payloads in `calculateMetadata`, never inside components.
6. **Derive duration and props with `calculateMetadata` when the video is data-driven.** Fetch the data once in `calculateMetadata` and return `{ props, durationInFrames }` (for example, duration from an audio track length or a list length). Do not fetch inside components per frame — it runs once per render instance and divergent responses across parallel browser tabs cause flicker.

## Return contract

Return to the coordinator:

- `project:` the project path and whether it was scaffolded or already existed.
- `compositions:` each registered composition id, aspect, fps, duration in seconds and frames, and its Zod schema name.
- `scene_list:` the scene plan (scene, start/end in seconds, what appears/leaves).
- `needs:` any `[NEED: ...]` assets the user must supply.
- `studio_open:` whether the Studio preview is open and its URL.

## Rules

- Never scaffold into a folder that holds meaningful contents — use a subfolder.
- Never register a composition with a magic frame count; every duration is `fps * seconds`.
- Never fetch data inside a component when `calculateMetadata` can do it once.
- Never invent an asset, a tagline, or a scene the user did not ask for. A missing asset is flagged `[NEED: ...]`.
- Do not animate anything in this phase. Animation belongs to the animate phase; this phase produces structure and registrations only.
