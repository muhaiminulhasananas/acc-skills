---
name: manim-video
description: Produce precise animated explainers with Manim — graphs, algorithms, system diagrams, metric progressions — from a one-sentence thesis through storyboard, low-quality smoke render, and final MP4 plus poster frame. Use when motion should explain structure or state change, not decorate.
---

# Manim Video Explainers

Manim (Community Edition) renders programmatic animation: every object and movement is code, so diagrams stay exact and revisable. It suits concepts where *change over time* is the explanation — a graph rewiring, a distribution shifting, a pipeline filling. For talking-head or footage-based video, use an editor instead.

## Workflow

### 1. Thesis before scenes
One sentence the viewer should be able to repeat afterwards: "Pruning weak ties and adding two bridge connections shortens every path in the network." If the thesis needs "and also", it is two videos.

### 2. Storyboard on paper
Break the thesis into 3–6 scenes. For each, write: what appears, what changes, what it proves, and the narration line (even if the final video is silent — it disciplines pacing). One scene, one claim. Prefer progressive reveal: build the diagram in the order the viewer should understand it, never dump the finished figure and then explain it.

### 3. Smoke render first
```bash
manim -ql scene.py MyScene        # low quality, fast — composition check
```
Fix layout, overlaps, and timing at low quality. Only when composition is stable:
```bash
manim -qh scene.py MyScene        # high quality final
```
Check the installed version's flags (`manim --help`) — CLI options differ across releases. Confirm `ffmpeg` availability if you plan post-processing (trim, concat, captions burn-in).

### 4. Scene code conventions
- One `Scene` subclass per storyboard scene; shared colours/fonts as module constants so scenes match.
- Name mobjects by role (`bridge_node`, `stale_edge`), not by shape.
- Keep text large and sparse: titles short, labels single words where possible, nothing below readable size at final resolution.
- Animate state change, not decoration: `Transform`, `FadeOut` of what is being removed, highlight colour for what matters now, then return it to neutral.
- End each scene with a beat (`self.wait(...)`) so the claim lands before the cut.

Minimal skeleton:

```python
from manim import Scene, Text, Circle, Create, FadeIn, FadeOut, UP, DOWN, LEFT, RIGHT

INK, ACCENT, MUTED = "#E8E8E8", "#2FBF71", "#8A8A8A"

class PruneWeakTies(Scene):
    def construct(self):
        title = Text("Weak ties add noise", font_size=36).to_edge(UP)
        hub = Circle(radius=0.45, color=ACCENT).shift(LEFT * 3)
        stale = Circle(radius=0.3, color=MUTED).shift(RIGHT * 1 + UP * 1.2)
        bridge = Circle(radius=0.38, color=ACCENT).shift(RIGHT * 2.5 + DOWN * 0.6)
        self.play(FadeIn(title), Create(hub), Create(stale), Create(bridge))
        self.wait(0.5)
        self.play(FadeOut(stale))          # the claim: removal, shown
        self.wait(1)
```

### 5. Deliverables
Default package: 16:9 MP4 (vertical only if the channel demands it — decide before layout, not after), one poster/thumbnail frame that reads at small size (extract a representative frame; check text legibility shrunk), the scene source, and the storyboard. If narration/captions/composited UI are needed, hand off to the editing step with scene timings noted.

## Design rules

- **Before → after:** for optimisation stories, show the current state fully before the improved one; the contrast is the argument.
- **Colour as semantics:** one accent for "what matters", muted for background elements, consistent across scenes. Colourblind-safe pairing; never encode meaning in red/green alone.
- **No chartjunk:** axes, grids, and labels only where they carry information; direct-label lines instead of legends when space allows.
- **Pacing:** total runtime follows the thesis — most explainers land in 30–90 seconds. If a scene needs a paragraph of narration, split it.

## Verification gate

- [ ] Thesis sentence written; every scene maps to part of it.
- [ ] Low-quality render reviewed for overlaps, off-screen objects, unreadable text.
- [ ] Final render watched start-to-finish at full size and as a small embed.
- [ ] Poster frame legible at thumbnail size.
- [ ] Numbers/labels in the animation match the source data exactly.
- [ ] Source file renders cleanly from a fresh checkout (fonts/assets present or noted).

## Pitfalls

- Rendering at high quality while still iterating — minutes per tweak kills the feedback loop.
- Cramming a full architecture diagram into one scene; reveal in layers.
- Text that is readable in the editor but tiny in the delivered embed.
- Decorative motion (spinning logos, gratuitous zooms) competing with the explanation.
- Hardcoding data into scene code without noting its source — the next revision can't update it.
