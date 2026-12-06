---
name: comfyui-video-generation
description: Build and run ComfyUI workflows for text-to-video, image-to-video, first/last-frame animation, and video restoration.
---

# ComfyUI Visual Video Generation

## Use when
A shot benefits from generative motion or a visual treatment that is expensive to animate manually. This skill generates picture only; sound belongs to the audio layer.

## Before generation
- Check current model documentation and exact installed node schemas.
- Confirm model license, resolution, frame-count rules, VRAM requirements, and whether workflow has hidden audio branches.
- Prefer an approved style frame as the source for I2V or reference-conditioned generation.
- Use one shot per generation. Preserve the same references and visual descriptors across related shots.

## Workflow
1. Inspect approved source frame.
2. Build or load a model-specific workflow JSON.
3. Set aspect ratio, resolution, frame count, fps, and seed.
4. Describe only visible subject movement, camera movement, environmental movement, and visual constraints.
5. Disable audio-generation nodes and branches.
6. Generate one short test, inspect it, and adjust one variable at a time.
7. Save workflow JSON, source frame, model/version, seed if exposed, and output path.
8. Pass approved clips to `video-editing`.

## Audio handling
Generate picture only. Disable audio branches and speech, music or effect nodes in generation workflows. If a model returns audio with video, discard it; the sound for the final master comes from the project's audio layer and is joined at assembly.

## Continuity
Use fixed reference images, stable subject descriptors, consistent camera vocabulary, and first/last-frame conditioning where available. Reject identity drift, shape morphing, inconsistent geometry, flicker, or camera motion that contradicts the shot card.
