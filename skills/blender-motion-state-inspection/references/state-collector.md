# State Collector Outline

What a read-only Blender Python collector should emit as JSON so the
inspection workflow can run from facts instead of screenshots. Run it
through Blender itself (`blender --background scene.blend --python
collect_motion_state.py`); `bpy` does not exist in system Python.

## Emit, per run

- **Scene**: unit system and unit scale, frame range, active camera.
- **Objects**: name, type (mesh/armature/empty/camera/light), parent,
  hidden flags, modifiers, material slot names, object-space and
  world-space bounding boxes.
- **Armatures**: bone names with parent chain, rest head/tail, roll,
  constraints; pose-bone world head/tail at each sampled frame.
- **Frames**: for each sampled frame number — root location/heading,
  pelvis height, semantic bone world positions (hips, spine, neck, head,
  shoulders, elbows, wrists, thighs, knees, ankles, toes), lowest
  foot/shoe vertex z per foot, animated mesh bounds.

## Rules

- Read-only: never save the .blend, never apply modifiers or bake actions.
- Restore the original current frame before exiting.
- Print one JSON document to stdout (or write one file); diagnostics to
  stderr so the JSON stays parseable.
- Round coordinates to 4 decimals — enough for centimetre thresholds,
  small enough to diff between runs.
