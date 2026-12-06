---
name: motion-graphics
description: Create deterministic animated maps, routes, diagrams, labels, visual timelines, and 2D/3D graphic overlays for documentary videos.
---

# Motion Graphics

## Use when
A shot requires explanatory graphics: geographic maps, paths, routes, labels, dates, data marks, diagrams, or animated typographic elements.

## Tool routing
- Remotion: deterministic frame-based React compositions and exact editable layout.
- Three.js / React Three Fiber: spatial graphics and 3D map or diagram elements.
- Blender: graphics that must exist inside a 3D scene or share its camera and lighting.

## Workflow
1. Confirm factual data and exact wording supplied by user.
2. Define layout, aspect ratio, safe margins, color tokens, type system, and reading order.
3. Build the static frame first; verify before animation.
4. Animate only to reveal relationships, direction, sequence, or change.
5. Use deterministic frame-derived timing. Avoid wall-clock animation and unseeded randomness.
6. Keep labels and paths editable and separate from generated video plates.
7. Inspect at final target size and verify Arabic shaping / RTL layout when applicable.

## Limits
Do not invent facts, dates, map routes, labels, or captions; take wording from the user or the approved text. Verify Arabic text against the supplied wording. This skill does not write narration or produce audio.
