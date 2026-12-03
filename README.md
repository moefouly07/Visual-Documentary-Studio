# Visual Documentary Studio

**Visual-only production system for stylized 2D/3D documentary animation.**

Version: `0.1.0` · Status: `FOUNDATION / FIRST VISUAL TEST`

This repository is designed to produce animated scenes, 3D reconstructions, camera moves, stylized environments, maps, diagrams, motion graphics, and silent video edits. It is not a script-writing, voice-generation, music-generation, or audio-production project.

## Scope contract

### In scope
- Visual-reference analysis and visual art direction
- Procedural 3D scene construction and animation
- Image-to-video and text-to-video **visual-only** generation
- Stylized environments, props, terrain, camera animation, lighting, rendering, and compositing
- Animated maps, routes, diagrams, labels, and visual timelines
- Silent editing, transitions, frame interpolation, restoration, upscaling, and export
- Visual quality assurance, continuity checks, and asset provenance

### Explicitly out of scope
- Writing narration, dialogue, voiceover, or narrative scripts
- Text-to-speech, voice cloning, speech synthesis, or audio generation
- Music, sound effects, audio mixing, or soundtrack creation
- Automatic publishing or channel-management workflows

The project may accept a user-provided subject, factual brief, scene list, storyboard, or supplied script as **input**. It may translate that input into shot instructions and scene data, but must not author narration or dialogue. All outputs in this foundation test are silent.

## Repository map

```text
.agents/skills/                 Agent Skills-format skill library
  visual-director/              Visual production orchestration
  reference-look-analysis/      Extract style, framing, motion, palette
  blender-3d-animation/         Procedural 3D scenes and camera animation
  comfyui-video-generation/     Visual-only generative video workflows
  motion-graphics/              Maps, diagrams, titles, graphic animation
  silent-video-editing/         Silent assembly, finishing, export
  visual-qa/                    Frame, continuity, and technical checks
  asset-provenance/             Asset rights and reproducibility
assets/                         Project-owned or user-authorized assets
references/                     User-supplied visual reference analysis
workflows/                      Repeatable visual production workflows
tests/tubba-style-shot/         First visual style-match test
```

## Start here

1. Read [`AGENTS.md`](AGENTS.md) for the routing and scope contract.
2. Read [`docs/VISUAL_STYLE_GUIDE.md`](docs/VISUAL_STYLE_GUIDE.md) for the reference-derived art direction.
3. Read the relevant skill under `.agents/skills/` before working in that discipline.
4. Run the first test from [`tests/tubba-style-shot/README.md`](tests/tubba-style-shot/README.md).

## First test

![First style test contact sheet](tests/tubba-style-shot/preview/output/contact_sheet.png)

[Watch the silent 6-second proxy preview](tests/tubba-style-shot/preview/output/tubba_style_test_proxy.mp4). It is a VTK proxy, not a Blender render. See the [timeline contact sheet](tests/tubba-style-shot/preview/output/timeline_contact_sheet.png) for camera progression.

`tests/tubba-style-shot/` contains a Blender Python scene generator and a silent preview. The test recreates the reference's *visual grammar* (vertical framing, cold polar palette, faceted mountains, ice floes, dark spherical balloon, timber structure, distant ship silhouette, restrained camera push) as an original scene. It does not claim historical accuracy and does not reuse the source video's footage.

The Blender generator writes an editable `.blend` project and can render a silent MP4. A separate VTK preview renderer is included only to make a visual proxy where Blender is not installed; it is not a replacement for the Blender scene.

## Output contract

Every production task should preserve:
- Editable source scene/project
- Rebuildable scripts and workflow JSON where applicable
- Rendered MP4 with no audio stream unless the user changes scope
- Preview stills/contact sheets
- Model, tool, seed, settings, and asset-provenance notes
- QA report stating what was actually inspected

## Licensing

Original project files are MIT licensed. External tools, models, assets, and user-provided references keep their own licenses and rights. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
