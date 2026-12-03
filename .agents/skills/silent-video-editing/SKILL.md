---
name: silent-video-editing
description: Assemble approved animated shots, 3D renders, graphics, and transitions into a silent documentary video with reproducible finishing.
---

# Silent Video Editing

## Use when
Approved clips, stills, render sequences, or graphic overlays need timing, transitions, grading, restoration, interpolation, or export.

## Workflow
1. Probe every input for dimensions, fps, duration, codec, and stream layout.
2. Build an edit plan from approved shot cards; do not create spoken copy.
3. Assemble only approved visual assets. Keep overlays editable.
4. Preserve aspect ratio and deliberate timing. Avoid unnecessary transitions.
5. Grade for continuity; upscale or interpolate only when a visible defect or delivery requirement justifies it.
6. Export final MP4 with no audio track.
7. Probe and fully decode final file; inspect opening, middle, boundaries, and ending.

## Silent-export rule
- FFmpeg: use `-an`.
- Blender VSE: do not add sound strips or audio channels.
- Remotion: omit audio components and media tracks.
- If source footage contains audio, ignore it and do not carry it through.

## Delivery
Final MP4, editable timeline/project, build instructions, asset list, and QA record. Audio quality is out of scope.
