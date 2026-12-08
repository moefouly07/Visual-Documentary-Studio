---
name: video-editing
description: Assemble approved shots, graphics and audio into final masters for the declared production mode, with reproducible finishing.
---

# Video Editing

## Use when
Approved clips, stills, render sequences, graphic overlays or audio need timing, transitions, grading, sync, or export.

## Workflow
1. Probe every input for dimensions, fps, duration, codec, and stream layout.
2. Build an edit plan from the shot cards and the approved text timing; do not rewrite the text.
3. Assemble only approved visuals and audio. Keep overlays editable.
4. Preserve aspect ratio and deliberate timing. Avoid unnecessary transitions.
5. Grade for continuity; upscale or interpolate only when a visible defect or delivery requirement justifies it.
6. Export the final master for the declared mode.
7. Probe and fully decode both files; inspect opening, middle, boundaries, and ending.

## Exports
- Picture-stage intermediates (renders from Blender, ComfyUI or Remotion before audio is added) carry no audio stream: FFmpeg `-an`, no sound strips in Blender VSE, no audio components in Remotion. They are inputs to the edit, not deliverables.
- Final masters: one AAC stream, 48 kHz, about -16 LUFS integrated, true peak at or below -1 dBTP, muxed from the approved audio master.
- Source footage audio is ignored unless the edit plan names it and its rights are recorded.

## Delivery
Final MP4, editable timeline or project, build instructions, asset list, and QA record.
