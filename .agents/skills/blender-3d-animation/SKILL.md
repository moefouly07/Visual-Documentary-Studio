---
name: blender-3d-animation
description: Build, animate, light, render, and deliver editable Blender 3D scenes for stylized documentary visuals and camera-controlled shots.
---

# Blender 3D Animation

## Use when
A shot needs exact geometry, a repeatable environment, precise camera path, procedural modeling, or a fully editable 3D scene.

## Build sequence
1. Read the visual brief, shot card, and style guide.
2. Establish units, camera aspect, frame rate, duration, and color management before modeling.
3. Block major silhouettes and camera framing first.
4. Add secondary geometry and materials only after the blockout reads clearly at target phone size.
5. Add lighting and atmosphere; separate the focal subject from background values.
6. Animate the camera and only objects whose movement serves the shot.
7. Save `.blend` and Python generator. Use deterministic names and seeded random variation.
8. Render a representative still, inspect it, then render a short motion preview.
9. Inspect animation across the full timeline before final rendering.

## Technical standards
- Feature-detect Blender version-sensitive APIs.
- Prefer reusable collections, named cameras/lights, and material nodes.
- Keep animation curves smooth and motivated; avoid abrupt camera direction changes.
- Use low-poly geometry only when it matches the art direction; silhouette and composition outrank polygon count.
- Keep graphic overlays on separate objects/collections.
- Preserve render settings and output paths in the scene file.

## Audio
Blender renders picture only: no audio objects or sound strips in the scene. Verify that the render contains a video stream only; sound is joined at assembly by `video-editing`.

## QA gate
Check first, middle, and last frame; camera framing at move boundaries; clipping; intersections; material and lighting continuity; and render dimensions. Reopen `.blend` in the documented Blender version before claiming project handoff is verified.
