# ComfyUI — Visual-Only Video Generation

Use the ComfyUI Agent Kit or ComfyUI MCP as an orchestration layer, then choose a model-specific workflow only after checking current model documentation, hardware requirements, model license, and installed node schemas.

## Preferred visual route
- Approve a reference/style frame before video generation.
- Use I2V or first/last-frame conditioning when composition and subject continuity matter.
- Use T2V only when the shot can tolerate more composition variance.
- Generate one shot at a time. Do not ask a single generation to create a complete multi-shot documentary.
- Keep clips short, then review, select, and assemble.

## Audio handling
- Generate picture only. Do not load audio, speech, music or sound-effect nodes in generation workflows.
- If a model returns an audio stream, discard it during export.
- Sound for the final master comes from the audio layer and is joined at assembly.
