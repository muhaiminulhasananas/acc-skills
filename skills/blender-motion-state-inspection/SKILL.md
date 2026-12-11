---
name: blender-motion-state-inspection
description: Diagnose Blender character, rig, pose, retargeting, ground-contact, and facing problems from measured scene state — bones, bounds, axes, and sampled frames — instead of screenshots alone. Use when an animated avatar looks twisted, mirrored, flattened, offset, or foot-sliding, or when model-versus-motion alignment must be verified.
---

# Blender Motion State Inspection

A screenshot shows that something looks wrong; it cannot tell you whether the cause is axis convention, bone roll, inherited scale, or a proxy mesh you mistook for the character. Extract structured state first, then use renders to confirm what the numbers imply.

## Workflow

### 1. Inventory before judging
List meshes, armatures, empties, cameras, lights, modifiers, parents, and hidden objects. Separate character geometry from helpers/proxies before forming any opinion about "the avatar". Record object-space and world-space bounding boxes, and note scene unit scale (assume metres unless told otherwise).

### 2. Identify the skeleton semantically
Capture armature name, pose bones with head/tail positions, roll, parent chains, constraints, and rest-pose axes. Map meaning to names — hips/pelvis, spine, neck, head, shoulders, elbows, wrists, thighs, knees, ankles, toes — and flag missing left/right pairs or naming schemes that suggest a broken import.

### 3. Establish axes from several landmarks
Determine forward/up/side from pelvis, shoulders, head/face direction, and toe direction together; no single normal is trustworthy. Compare armature-local axes with world axes and with the source convention (glTF is Y-up, Blender Z-up). If face and toes point one way while root motion travels the opposite way, suspect a backwards or mirrored import before touching animation curves.

### 4. Sample frames that expose errors
At minimum: first frame, a mid-action frame, contact frames, airborne frames, and extremes. Sample densely around landings, turns, flips, and collisions. Per frame record root position/heading, pelvis height, torso lean, limb directions, foot clearance, and mesh bounds.

### 5. Check the model before blaming the motion
Verify the clean baseline shape (rest or frame-1 pose) and preserve original mesh, materials, armature, and skinning unless repair was explicitly requested. Blobs, giant proxies, or crushed bodies are import/selection problems until proven otherwise. Never bake away the baseline before recording it, and never reshape body proportions to force a pose match unless mesh repair is the task.

### 6. Diagnose by measurement
- **Ground penetration** — lowest foot/shoe vertices vs floor height per frame; >1–2 cm is visible on hard floors.
- **Foot sliding** — world position of a planted foot across its contact frames; movement while planted is skating, whatever the camera angle suggests.
- **Leg crossover** — left/right ordering of thigh, knee, ankle; a side-order flip even during airborne inversion is a risk flag.
- **Twist damage** — separate limb swing direction from roll around the limb axis.
- **Scale drift** — animated bounds vs baseline bounds; a sudden >5% change points at rig/constraint/inherited-transform trouble.
- **Heading snaps** — root heading jumps >30°/frame are suspicious unless the source motion has a snap turn.

## Getting the data

Prefer an exporter that emits JSON (meshes, armatures, pose bones, materials, bounds, sampled frames). Without one, run a small script through Blender's own interpreter — `bpy` does not exist in system Python:

```bash
blender --background scene.blend --python collect_motion_state.py
```

Keep the inspection read-only: collect and report; modify only when asked.

## Report shape

```markdown
## Motion inspection — <asset>
Scene: character candidates / armatures / helpers / cameras
Orientation: world up · character forward · root heading · mirror risk
Baseline: clean bounds vs animated bounds · materials/skin intact?
| Frame | Finding | Evidence (object/bone, coordinates, threshold) |
Verdict: pass/fail · required fix · render-ready?
```

Separate confirmed facts from visual suspicions, and attach screenshots only after the numbers say what to look at.

## Worked examples

**Foot sliding.** Walk cycle looks like skating from the front camera. Frames 18–30 sampled: at 18 the left foot is planted (`min_z ≈ 0.004`, heel and toe down); by 24 it has moved 0.07 m in x while still planted, pelvis advancing throughout. Verdict: contact failure — needs foot-lock cleanup or retarget constraint review; proportions are innocent.

**Backwards import.** Still frame looks fine, travel looks wrong. Frame 1: face/toes resolve to world −Y. Frame 72: root has displaced +2.8 m in Y. Verdict: forward-axis mismatch at import/retarget; fix axis mapping, not keyframes.

## Pitfalls

Judging from one camera; assuming facing is ±Y without checking head, toes, torso, and root together; deleting helper objects before recording why they aren't the character; treating thresholds as laws on stylised/soft-floor work — state when you relax them.
