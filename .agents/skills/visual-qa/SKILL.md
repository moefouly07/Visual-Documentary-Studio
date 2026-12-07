---
name: visual-qa
description: Inspect rendered animation and silent video for composition, temporal consistency, continuity, artifacts, export integrity, and scope compliance.
---

# Visual QA

## Visual checks
- Compare representative frames with approved reference/style frame.
- Check subject silhouette, frame balance, safe margins, depth separation, and readability at target size.
- Inspect camera movement, easing, continuity, frozen frames, flicker, warping, morphing, jitter, and abrupt scale changes.
- Check material and lighting continuity across adjacent shots.
- Check map/diagram labels and factual source alignment when present.
- Inspect first/last frames and important transition boundaries.

## File checks
- Confirm output exists and is fresh.
- Verify codec, dimensions, frame rate, duration, and successful full decode.
- Check the audio stream against the declared mode: none for `SILENT_VISUAL` and silent review copies; exactly one AAC stream for audio modes.
- For audio modes, run `audio-qa` checks; picture QA does not replace them.
- Confirm editable project and source dependencies are present.

## Report evidence
For each check, state `PASS`, `FAIL`, or `NOT CHECKED`. Distinguish contact-sheet inspection from full playback review, and file analysis from listening. Never claim to have watched a complete render when only stills were inspected.
