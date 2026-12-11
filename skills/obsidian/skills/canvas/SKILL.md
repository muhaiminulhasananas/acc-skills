---
name: canvas
description: Build visual canvases — mind maps, flowcharts and boards — as JSON Canvas (.canvas) files with text, file, link and group nodes, edges, colours and layout. Use whenever the user asks for a mind map, flowchart, canvas, or visual overview of notes or an idea. Do NOT use for a table or list of notes (use bases-views) or for a single written note (use note-writing).
---

# Canvas (Obsidian)

A `.canvas` file is JSON with `nodes` and `edges` (spec: https://jsoncanvas.org/spec/1.0/). Write it here; the user opens it in Obsidian to see it. Save as `<name>.canvas` next to the notes it maps.

## File structure

```json
{
  "nodes": [
    {"id": "6f0ad84f44ce9c17", "type": "text", "x": 0, "y": 0, "width": 250, "height": 100, "text": "ShopExample"},
    {"id": "a1b2c3d4e5f60718", "type": "file", "x": 300, "y": 0, "width": 250, "height": 100, "file": "Launch sequence.md"},
    {"id": "b2c3d4e5f6a71829", "type": "link", "x": 600, "y": 0, "width": 250, "height": 100, "url": "https://example.com"},
    {"id": "c3d4e5f6a7b82930", "type": "group", "x": 0, "y": 200, "width": 550, "height": 220, "label": "Phase 1", "color": "4"}
  ],
  "edges": [
    {"id": "e1f2a3b4c5d60718", "fromNode": "6f0ad84f44ce9c17", "toNode": "a1b2c3d4e5f60718", "label": "starts with", "color": "3"}
  ]
}
```

## Nodes

- Common attributes: `id` (unique 16-char hex), `type`, `x`, `y`, `width`, `height`, `color` (optional — preset `"1"`–`"6"` or a hex like `"#FF0000"`; preset values are intentionally undefined, each app uses its own brand colours).
- **text** — `text` (Markdown allowed).
- **file** — `file` (path in the vault, e.g. `"Launch sequence.md"`); add `subpath` for a heading (`"#Decisions"`) or block.
- **link** — `url` (external link).
- **group** — visual container: `label` (optional), child nodes positioned inside its bounds.

## Edges

`id`, `fromNode`, `toNode` (both must reference existing nodes), optional `label`, optional `fromEnd`/`toEnd` (`"none"` | `"arrow"`), optional `color`.

## Layout

- Space nodes 50–100px apart. Leave 20–50px padding inside groups.
- Flow left → right (or top → bottom) in reading order; keep edge crossings low.
- Group related nodes; label the group.

## Workflows

1. **New canvas** — list the ideas first, lay out nodes, then connect with edges.
2. **Add a node** — read the existing `.canvas` JSON, append the node (new unique id), keep positions clear of existing nodes.
3. **Connect two nodes** — append an edge; both endpoints must exist.
4. **Edit** — change attributes in place; never regenerate ids of nodes other nodes link to.

## Validate, then report

- Parse the JSON (python `json.load` via `muse.exec`): valid JSON, every `fromNode`/`toNode` references an existing node, every `type` is one of `text`, `file`, `link`, `group`.
- Report the file path and what it maps. If validation failed, say what failed — never deliver an unvalidated canvas.

## Return contract

Return: the `.canvas` file path, the node/edge count, and what it maps. Validation must pass before reporting.
