# Upstream Integrations — Curated Visual Stack

This project keeps its own scope contract and routing skills. Upstream repositories are optional specialist layers. Install only the disciplines needed for the current machine and job; do not blindly install every tool or model.

## 1. Blender art direction and scene construction

**Repository:** [arjun988/blender-skills](https://github.com/arjun988/blender-skills) · upstream README declares MIT.

Recommended specialist skills to copy/use:
- `blender-director`
- `environment-artist`
- `lowpoly-style`
- `minimalist-style`
- `stylized-style`
- `camera-cinematography`
- `animation`
- `lighting`
- `rendering`
- `compositing`
- `procedural-modeling`
- `geometry-nodes`

This set covers art direction, environment design, camera, animation, lighting, and finishing. It is a better fit than installing all 94 skills for a focused documentary workflow.

## 2. Blender video assembly and finishing

**Repository:** [Takhoffman/blender-video-studio](https://github.com/Takhoffman/blender-video-studio).

Relevant skills:
- `blender-video-tools`
- `blender-video-production-workflow`
- `blender-video-color-finishing`
- `blender-video-review-delivery`
- `blender-video-asset-sourcing`

Use the technical, color, and review skills. Review the upstream audio skill before loading it; the project's own audio governance rules apply. The upstream README documents 13 focused skills; the repo did not expose a license file in the inspected path during this review, so check the current repository license before redistributing copied files. Linking/using the public source is different from repackaging it.

## 3. ComfyUI orchestration and model workflows

**Repository:** [SlavaSexton/ComfyUI-Agent-Kit](https://github.com/SlavaSexton/ComfyUI-Agent-Kit) · upstream README declares Apache-2.0.

Use it as the local agent-to-ComfyUI control plane. Its published README describes a workflow-template library, hardware-aware model selection, model-specific prompt recipes, and video restoration/interpolation utilities. Verify the current counts, installer, and model compatibility at install time; those values change.

**Repository:** [artokun/comfyui-mcp](https://github.com/artokun/comfyui-mcp) · MIT.

Useful model/workflow skills:
- [WAN T2V](https://github.com/artokun/comfyui-mcp/blob/main/plugin/skills/wan-t2v-video/SKILL.md)
- [WAN First/Last Frame](https://github.com/artokun/comfyui-mcp/blob/main/plugin/skills/wan-flf-video/SKILL.md)
- [Video Upscaling / RIFE / SeedVR2](https://github.com/artokun/comfyui-mcp/blob/main/plugin/skills/video-upscale/SKILL.md)
- [Director / multi-shot visual continuity](https://github.com/artokun/comfyui-mcp/blob/main/plugin/skills/director/SKILL.md)

The upstream Director skill includes story-related phases. For this project, reuse its continuity concepts (hero frame, references, consistent keyframes, one clip per scene, preview gate, clip assembly). Do not use its script-generation phase; text comes from the user or is approved by the user.

Before each run, inspect the actual installed nodes and current model documentation. Do not assume a model name, VRAM estimate, or workflow JSON remains valid after upstream updates.

## 4. Motion graphics

**Repository:** [frankxai/awesome-motion-design-agent-skills](https://github.com/frankxai/awesome-motion-design-agent-skills) · upstream README declares CC0-1.0.

Relevant skills:
- `remotion-video-agent`
- `motion-director`
- `generative-media-director` (use for routing; its audio fields must follow this repository's audio governance rules)

Use Remotion for deterministic 2D graphics and exact text; use Three.js for spatial graphics; use Blender when graphics must share the 3D scene camera.

## 5. Optional renderer experiment

**Repository:** [voyager-so/vork](https://github.com/voyager-so/vork).

Treat as an optional evaluation, not a dependency. The inspected preview license describes Vork as source-available rather than open source, and later versions may have different terms. No Vork code is included in this project.

## Installation policy

1. Check the upstream license and version at install time.
2. Prefer pinned releases/commits for reproducibility.
3. Keep upstream skills in their own folders; do not silently overwrite local project rules.
4. Local `AGENTS.md` and skills take precedence for scope, especially the audio governance rules.
5. Never download multi-GB model weights until the user approves the target hardware/provider and cost implications.
