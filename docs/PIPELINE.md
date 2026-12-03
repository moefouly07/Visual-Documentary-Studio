# Visual Production Pipeline

## Stage 1 — Reference and visual brief
Inspect the source video at representative timestamps. Record aspect ratio, color palette, materials, lens feel, camera language, lighting, composition, motion density, and transitions. Keep this strictly visual. Do not write narration or dialogue.

## Stage 2 — Shot cards
Each shot card contains: shot ID, visual purpose, subject, environment, composition, camera position/move, object/environment motion, lighting, palette, duration, frame rate, aspect ratio, required assets, and acceptance checks. Do not include voiceover or soundtrack fields.

## Stage 3 — Style-frame gate
Build one representative still. Compare silhouette, palette, framing, material language, scale, and separation of depth planes against the user reference. Revise before full animation.

## Stage 4 — 3D scene production
Use Blender for exact geometry, camera animation, layout, lighting, and repeatable scenes. Keep objects logically named and grouped. Prefer procedural scene scripts for repeatability; save `.blend` and scripts.

## Stage 5 — Generative visual animation (optional)
Use ComfyUI video workflows where organic motion or visual variation is valuable. For strongest control, create and approve a source keyframe first. Use image-to-video or first/last-frame conditioning for continuity. Store workflow JSON, model identity, seed, generation settings, and the source frames. Disable audio-generation branches.

## Stage 6 — Motion graphics (optional)
Use Remotion/Three.js or Blender for maps, routes, dates, diagrams, chart animation, and editable labels. Only use user-provided or source-verified labels. Keep graphics on separate layers.

## Stage 7 — Silent assembly
Sequence approved visuals. Add trims, transitions, graphic overlays, color finishing, upscale, or interpolation only where they improve the visual. Export with no audio stream.

## Stage 8 — Visual QA
Inspect contact sheets and the full video playback. Check cuts, opening/ending, crop, readability, object continuity, geometry deformation, temporal flicker, black gaps, frozen frames, frame-rate, codec, duration, and audio-stream absence. Record checks actually performed.

## Deliverables
MP4 (silent), editable `.blend` project(s), build scripts, ComfyUI workflow JSON (if used), preview stills, visual QA report, and source/licensing notes.
