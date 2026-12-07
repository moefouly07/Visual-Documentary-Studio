# Visual Production Pipeline

## Stage 1 — Reference and visual brief
Inspect the source video at representative timestamps. Record aspect ratio, color palette, materials, lens feel, camera language, lighting, composition, motion density, and transitions. Keep the visual analysis separate from any text or recording the user supplies.

## Stage 2 — Shot cards
Each shot card contains: shot ID, visual purpose, subject, environment, composition, camera position/move, object/environment motion, lighting, palette, duration, frame rate, aspect ratio, required assets, and acceptance checks. Include the approved text reference and audio notes (scene id, variant) for audio modes; leave them empty for `SILENT_VISUAL`.

## Stage 3 — Style-frame gate
Build one representative still. Compare silhouette, palette, framing, material language, scale, and separation of depth planes against the user reference. Revise before full animation.

## Stage 4 — 3D scene production
Use Blender for exact geometry, camera animation, layout, lighting, and repeatable scenes. Keep objects logically named and grouped. Prefer procedural scene scripts for repeatability; save `.blend` and scripts.

## Stage 5 — Generative visual animation (optional)
Use ComfyUI video workflows where organic motion or visual variation is valuable. For strongest control, create and approve a source keyframe first. Use image-to-video or first/last-frame conditioning for continuity. Store workflow JSON, model identity, seed, generation settings, and the source frames. Disable audio branches; sound comes from the audio layer.

## Stage 6 — Motion graphics (optional)
Use Remotion/Three.js or Blender for maps, routes, dates, diagrams, chart animation, and editable labels. Only use user-provided or source-verified labels. Keep graphics on separate layers.

## Stage 7 — Assembly
Sequence approved visuals and audio. Add trims, transitions, graphic overlays, color finishing, upscale, or interpolation only where they improve the video. Export the final master for the declared mode and a silent review copy.

## Stage 7b — Audio layer
For audio modes: approve text, direct the performance (`voiceover-direction`), produce and register takes (`workflows/INSTINCT_VOICE_GENERATION.md`), sync picture to voice (`workflows/VOICEOVER_SYNC.md`), mix (`workflows/AUDIO_POST_PRODUCTION.md`) and check (`workflows/AUDIO_QA.md`). Details of the hand-off are in `docs/AUDIO_CONTRACT.md`.

## Stage 8 — Visual QA
Inspect contact sheets and the full video playback. Check cuts, opening/ending, crop, readability, object continuity, geometry deformation, temporal flicker, black gaps, frozen frames, frame-rate, codec, duration, and the audio stream against the declared mode. Record checks actually performed.

## Deliverables
Final MP4 and silent review copy, editable `.blend` project(s), build scripts, ComfyUI workflow JSON (if used), preview stills, visual QA report, and source/licensing notes.
