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
references/                     Reference-use policy; private source assets omitted
workflows/                      Repeatable visual production workflows
tests/tubba-style-shot/         First visual style-match test
```

## Start here

1. Read [`AGENTS.md`](AGENTS.md) for the routing and scope contract.
2. Read [`docs/VISUAL_STYLE_GUIDE.md`](docs/VISUAL_STYLE_GUIDE.md) for the reference-derived art direction.
3. Read the relevant skill under `.agents/skills/` before working in that discipline.
4. Run the first test from [`tests/tubba-style-shot/README.md`](tests/tubba-style-shot/README.md).

## First visual style study

![Original visual style schematic](tests/tubba-style-shot/preview/output/style-study-schematic.svg)

The illustration above is an original schematic of the intended visual language, not a frame from the rendered test. The six-second silent VTK proxy MP4 and raster QA contact sheets are included in the downloadable foundation package, but are not committed in this source-focused repository snapshot. The private source-derived contact sheet is excluded from all public deliverables.

The test's visual language is vertical framing, a cold polar palette, faceted mountains, ice floes, a dark spherical balloon, a timber structure, a distant ship silhouette, and a slow controlled camera push. It does not reuse source-video footage or claim historical accuracy.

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
