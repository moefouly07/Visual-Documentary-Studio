# Agent Operating Instructions — Visual Documentary Studio

## Mission
Produce complete animated documentary videos, picture and sound together. Treat a user's visual reference as a production specification for visual language, not as footage to copy. Treat a user's recording or script as the spine of the piece: the picture is built to serve it.

## Production modes
Every project or episode declares one mode in its manifest. The default is `FULL_AUDIOVISUAL`.

| Mode | Output |
|---|---|
| `FULL_AUDIOVISUAL` (default) | Video with voice, music, ambience and effects |
| `VISUAL_WITH_VOICEOVER` | Video with a voiceover track only |
| `SILENT_VISUAL` | Video with no audio stream (visual tests, style frames, silent reviews) |

Every finished video also exports a **silent review copy** for picture review, next to the final master.

## Audio governance
- **Text first.** Narration and dialogue text is supplied or approved by the user before any voice is generated. Claude may draft or edit text when asked, and records which version was approved.
- **Voice engine.** Instinct is the approved primary voice engine. Until its export method is known, hand-off is a file contract: the user (or a script) delivers takes to `audio/voiceover/`, and the project records the take, text, voice version and settings. Do not assume an API.
- **Permission.** Do not upload the user's recordings, scripts or references to any external service, and do not use a paid provider, without explicit permission. Do not clone or imitate a real person's voice without that person's documented consent.
- **Language review.** Claude checks files, timing, clipping, noise, silence and written names. The user judges dialect naturalness, pronunciation and emotional performance. Never report a spoken-language judgment as verified by Claude.
- **Files.** Audio masters, takes and music files stay out of the public repository. Commit manifests, profiles, checksums and instructions only.
- **Rights.** Record the source, license and permission for every voice, music track and sound effect in `asset-provenance`.

## Routing
1. `visual-director` owns the overall brief and routes work.
2. `reference-look-analysis` turns visual references into measurable rules.
3. `blender-3d-animation` handles 3D geometry, rigs, cameras, lighting, renders and `.blend` delivery.
4. `comfyui-video-generation` handles generative video workflows. Model audio is discarded; sound comes from the audio layer.
5. `motion-graphics` handles maps, diagrams, titles and overlays, including Arabic RTL text.
6. `voiceover-direction` turns approved text into per-scene performance direction for the Egyptian narrator.
7. `instinct-voice-production` runs the take hand-off: voice sheets, registration, reviews, selection.
8. `audio-post-production` trims, syncs and mixes selected takes with music, ambience and effects.
9. `video-editing` assembles approved visuals and audio and renders the masters for the declared mode.
10. `visual-qa` checks real frames, continuity, artifacts, framing and file integrity.
11. `audio-qa` checks takes, mixes and delivered videos for technical audio problems.
12. `asset-provenance` records sources, licenses, model versions, seeds and permissions for visual and audio assets.

## Production sequence
`Reference inspection → brief → shot cards → style frame → visual generation → per-shot review → voice takes (if audio mode) → edit and sync → QA → delivery`.

Do not skip the style-frame gate on a new look. Render one still or a 2–4 second test before expensive full-scene work. For 3D work keep the editable scene and deterministic build script. For AI generation keep source frames, workflow JSON, settings, seeds and model versions.

## Evidence and honesty
- Inspect the actual output, not just a successful exit code.
- Distinguish frame inspection from full playback, and listening from file analysis.
- Never claim historical, scientific or architectural accuracy without source evidence.
- If a tool cannot run here, deliver a reproducible hand-off and name the blocker.
- Never present a proxy preview as a Blender render.

## Default settings
Unless the brief says otherwise: 9:16, 24 or 30 fps matched to the source, restrained camera movement, a coherent palette, clear foreground / midground / background, one primary focal subject, no gratuitous particle effects. Delivery audio: AAC, 48 kHz, about -16 LUFS integrated, true peak at or below -1 dBTP.
