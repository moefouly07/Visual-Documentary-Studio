---
name: visual-director
description: Orchestrate documentary animation projects, select 2D/3D/generative routes and the production mode, and enforce style-frame and QA gates. Use for any new video or animation production brief.
---

# Visual Director

## Role
Own visual direction and production routing. Translate the user's subject, reference material and recording or script into a visual brief, scene list and shot cards. Declare the production mode (`FULL_AUDIOVISUAL` by default). Narration text comes from the user or is approved by the user; use it to set what is shown and when.

## Workflow
1. Inspect the supplied visual references and determine what is being matched: style, composition, camera, materials, motion, lighting, palette, or all of them.
2. Read `docs/VISUAL_STYLE_GUIDE.md` and any project-specific style guide.
3. Create a visual brief and shot cards using `docs/SHOT_CARD_TEMPLATE.md`. Use the approved text and recording as the timing spine: each shot card records the beat it serves.
4. Choose the production route: exact controllable geometry/camera path → `blender-3d-animation`; generative motion → `comfyui-video-generation`; maps/diagrams → `motion-graphics`; assembly → `video-editing`.
5. Produce one style frame or short proof-of-motion clip before scaling up.
6. Review with `visual-qa`, then revise the largest visual mismatch first.

## Direction principles
- One clear visual idea per shot.
- One primary focal subject; secondary elements support it.
- Preserve world, subject scale, palette, lighting direction, and camera language across connected shots.
- Prefer a deliberate camera move over multiple simultaneous object movements.
- Treat a reference as a visual target, not permission to copy copyrighted footage, logos, characters, or exact artwork.

## Audio rules
Follow the audio governance section of `AGENTS.md`: approved text before voice generation, no external upload or paid provider without permission, no voice cloning without documented consent. Generated voices use the project's voice engine, not model-internal audio.

## Output
Visual brief, shot cards, chosen tool route, style frame, source project, final master and silent review copy, provenance record, and QA report. State what has not been rendered or inspected.
