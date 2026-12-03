# ComfyUI — Visual-Only Video Generation

Use the ComfyUI Agent Kit or ComfyUI MCP as an orchestration layer, then choose a model-specific workflow only after checking current model documentation, hardware requirements, model license, and installed node schemas.

## Preferred visual route
- Approve a reference/style frame before video generation.
- Use I2V or first/last-frame conditioning when composition and subject continuity matter.
- Use T2V only when the shot can tolerate more composition variance.
- Generate one shot at a time. Do not ask a single generation to create a complete multi-shot documentary.
- Keep clips short, then review, select, and assemble.

## Audio prohibition
- Do not load or run audio-generation branches, speech nodes, music nodes, or sound-effect nodes.
- If a model internally returns an audio stream, discard it during export.
- Final export must be silent. In FFmpeg, use `-an`.

## Provenance required
Record model and version as exposed, workflow JSON, custom-node versions, dimensions, fps, duration, seed (if exposed), source image(s), generation date, and output path. Do not invent unknown values.
