---
name: blender-motion-state-inspection
description: Diagnose Blender character, rig, pose, retargeting, ground-contact, and facing problems from measured scene state — bones, bounds, axes, and sampled frames — instead of screenshots alone. Use when an animated avatar looks twisted, mirrored, flattened, offset, or foot-sliding, or when model-versus-motion alignment must be verified.
---

# Blender Motion State Inspection

A screenshot shows that something looks wrong; it cannot tell you whether the cause is axis convention, bone roll, inherited scale, or a proxy mesh you mistook for the character. Screenshots hide axis conventions, bone names, object scale, local transforms, parented meshes, material slots, and frame-by-frame contact state. Extract structured Blender state first, then use viewport screenshots or renders to confirm what the facts imply.

Use this when: a character looks twisted, mirrored, flattened, offset, or foot-sliding; someone asks whether an imported avatar, armature, or retargeted motion matches an expected pose; rendered evidence must be compared with structured facts (bones, bounding boxes, contacts, facing vectors); or a workflow depends on deciding whether a model is a character, prop, proxy mesh, control rig, or broken import.

The loop, in five moves: establish the clean scene and asset baseline before judging motion; extract structured facts via an exporter or Blender Python inside Blender's own interpreter; sample the frames most likely to expose contact, orientation, scale, and retargeting errors; compare measured facts against the expected pose, direction, ground plane, and render goal; return a concise report separating confirmed facts, likely causes, and required fixes.

## Workflow

### 1. Inventory the scene before judging

List meshes, armatures, empties, cameras, lights, modifiers, parent relationships, and hidden objects. Separate character meshes from helper/proxy geometry before forming any opinion about "the avatar" — and do not delete helper objects until you have recorded why they are not part of the character. Record object-space and world-space bounding boxes for character candidates, and note scene unit scale (assume Blender's default metre scale unless the scene unit scale says otherwise).

### 2. Identify the skeleton semantically

Capture armature names, pose bones, bone heads/tails, roll, parent chains, constraints, and rest-pose axes. Map meaning to names — hips/pelvis, spine, neck, head, shoulders, elbows, hands/wrists, thighs, knees, ankles, feet/toes — and flag missing left/right pairs or unusual naming schemes that suggest a broken or partial import. The semantic map is what every later measurement refers to; write it down explicitly (e.g. semantic feet = `foot.L`/`foot.R`, hips = `pelvis`, root = `root`).

### 3. Determine forward, up, and side axes

Use pelvis, spine, shoulders, hips, head/face direction, and feet/toe direction together; do not rely on a single mesh normal, and never assume an avatar faces +Y, −Y, +X, or −X without checking head, feet, torso, and root motion together. Compare local armature axes with world axes and with imported-file conventions such as glTF Y-up vs Blender Z-up. Mark likely mirrored or backwards imports when face/head/feet direction conflicts with root-motion direction — that conflict is an import/retarget axis problem, and fixing it comes before editing any animation curves.

### 4. Sample animation frames

Inspect first, middle, contact, airborne, and extreme frames at minimum. For long or fast motion, sample more densely around flips, landings, turns, collisions, and floor contacts — the frames where contact and orientation errors actually occur. Per sampled frame record: root location, root heading, pelvis height, torso lean, limb directions, foot clearance, and mesh bounds. Frame numbers go in the report; "midway through" is not evidence.

### 5. Check model integrity before retargeting blame

Confirm the clean baseline shape before applying animation, and preserve original mesh, materials, armature, and skinning unless the user explicitly asks for repair. Treat unexplained sphere-like blobs, giant proxy meshes, or crushed bodies as import/selection issues until proven otherwise. Do not bake away the clean baseline before recording it, and do not modify body proportions to force pose matching unless the task is explicitly mesh repair.

### 6. Diagnose contact and motion issues by measurement

- **Ground penetration** — compare lowest foot or shoe vertices with floor height per frame. Above 1–2 cm is visible, unless the floor is soft or intentionally stylised (state when you relax the threshold).
- **Foot sliding** — compare foot world positions across planted frames; movement while planted is skating, whatever the camera angle suggests.
- **Leg crossover** — compare left/right thigh, knee, ankle, and foot side ordering. Treat left/right ankle side-order flips during airborne inverted motion as crossover risk even if it recovers later.
- **Twist damage** — compare bone swing direction separately from roll/twist around the limb axis; a correct swing with wrong roll still reads as a broken limb.
- **Scale drift** — compare animated mesh bounds against clean baseline bounds. A sudden scale change above 5% is a likely rig, constraint, or transform-inheritance problem.
- **Heading snaps** — root heading jumps above 30 degrees per frame are suspicious unless the source motion includes a snap turn.

### 7. Report facts before opinions

Include frame numbers, object names, bone names, world coordinates, and the thresholds applied. Separate confirmed failures from visual suspicions. Attach screenshots only after the structured state explains what to look for — one rendered camera angle is never proof that a pose is correct.

## Recommended report shape

```markdown
## Blender Motion Inspection

### Scene Inventory
- Character candidates:
- Armatures:
- Helper/proxy objects:
- Cameras/lights:

### Orientation
- World up:
- Character forward:
- Root heading:
- Mirrored/backwards risk:

### Baseline Integrity
- Clean mesh bounds:
- Animated mesh bounds:
- Materials/skin preserved:
- Suspicious non-character meshes:

### Frame Findings
| Frame | Finding | Evidence |
| --- | --- | --- |
| 1 | Clean baseline pose | hips/spine/feet aligned |
| 96 | Foot penetrates floor | left_foot min_z = -0.04 |

### Verdict
- Pass/fail:
- Required fix:
- Render readiness:
```

## Worked examples

### Walk cycle with foot sliding

Scenario: a retargeted character appears to skate during a walk cycle, but the front camera angle makes foot contact hard to judge.

- Inventory: character mesh `HeroBody`, armature `HeroRig`, ground plane `Floor`, no hidden proxy meshes.
- Skeleton: semantic feet `foot.L` and `foot.R`; hips `pelvis`; root bone `root`.
- Sample frames 1, 18, 24, 30, 42, 48 around planted-foot moments.
- Diagnose by comparing world-space foot locations during planted frames.

| Frame | Fact | Evidence |
|---|---|---|
| 18 | Left foot is planted | `foot.L min_z = 0.004`, toe and heel both near floor |
| 24 | Left foot slides while planted | `foot.L x = 0.21 -> 0.28` over six frames |
| 30 | Pelvis keeps moving forward | `pelvis y = 1.14 -> 1.31` |

Verdict: fail for render readiness. The motion needs foot-lock cleanup or retargeting-constraint review; the body mesh does not need proportion changes.

### Backwards imported character

Scenario: a character looks correct in a still frame, but the animation moves opposite the expected travel direction.

- Determine axes by comparing head, chest, feet, and root motion.
- Sample frame 1 and the midpoint of the travel path.
- Report root heading and model-facing direction separately.

| Frame | Fact | Evidence |
|---|---|---|
| 1 | Character face points toward world `-Y` | head/chest vector from `neck` to `head` resolves to `-Y` |
| 72 | Root motion travels toward world `+Y` | `root y = 0.0 -> 2.8` |
| 72 | Feet remain forward-facing opposite travel | toe bones point `-Y` while displacement is `+Y` |

Verdict: likely backwards import or retargeting forward-axis mismatch. Fix the import/retarget axis mapping before editing animation curves.

## Practical thresholds (summary)

| Check | Threshold | Reading |
|---|---|---|
| Units | Metres unless scene unit scale says otherwise | Confirm before quoting centimetres |
| Ground penetration | >1–2 cm | Visible on hard floors |
| Sudden scale change | >5% vs baseline | Rig / constraint / transform inheritance |
| Ankle side-order flip | Any, even airborne-inverted | Leg-crossover risk |
| Root heading jump | >30°/frame | Suspicious unless snap turn in source |

Thresholds are defaults for realistic work; on stylised or soft-floor pieces, state the relaxed values you used instead of silently ignoring the checks.

## Tooling notes

If a Blender state exporter is available, prefer JSON that includes meshes, armatures, pose bones, materials, contacts, bounding boxes, and sampled animation frames. If no exporter exists, run a small Blender Python script through Blender itself — `bpy` is not available in a normal system Python interpreter:

```bash
blender --background scene.blend --python collect_motion_state.py
```

Keep inspection read-only: collect and report; modify the scene only when asked. A collector outline (what to emit, in what shape) is in `references/state-collector.md`.

## Anti-patterns

- Modifying body proportions to force pose matching when the task is not mesh repair.
- Baking away the clean baseline before recording it.
- Using one rendered camera angle as proof a pose is correct.
- Deleting helper objects before recording why they are not part of the character.
- Assuming facing is ±Y/±X without checking head, feet, torso, and root motion together.
- Blaming retargeting before verifying the baseline model, or editing keyframes for what is actually an axis-mapping error.

## Verification gate

- [ ] Inventory separates character, helpers/proxies, cameras/lights; bounds recorded
- [ ] Semantic bone map written down; missing pairs flagged
- [ ] Axes established from multiple landmarks, compared with world and source convention
- [ ] Frames sampled at contacts/extremes, with numbers and coordinates in the report
- [ ] Baseline integrity checked before motion blame; original assets preserved
- [ ] Verdict separates confirmed facts, likely causes, required fix, render readiness
