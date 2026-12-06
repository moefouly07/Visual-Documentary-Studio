# Visual Documentary Studio

**Integrated visual and audio production system for stylized documentary animation.**

Version: `0.2.0` · Status: `FOUNDATION / FIRST VISUAL TEST / AUDIO LAYER IN DESIGN`

This repository produces animated documentary videos end to end: 2D/3D scenes, maps and motion graphics, voiceover, sound and final assembly. The default mode is full audiovisual production. Silent output remains available for visual tests and as a review copy of every video.

## Production modes

| Mode | Output |
|---|---|
| `FULL_AUDIOVISUAL` (default) | Video with voice, music, ambience and effects |
| `VISUAL_WITH_VOICEOVER` | Video with a voiceover track only |
| `SILENT_VISUAL` | Video with no audio stream |

## Scope

### In scope
- Visual-reference analysis and art direction
- Procedural 3D scenes, 2D animation, generative video, maps, diagrams and titles (including Arabic RTL)
- Voiceover production with Instinct as the primary voice engine, Egyptian Arabic first
- Audio editing, sync, mixing, loudness control and audio QA
- Editing, grading, export, visual QA and asset provenance

### Rules that stay
- Narration text is supplied or approved by the user before a voice is generated.
- No upload of recordings, scripts or references to external services, and no paid provider, without permission.
- No voice cloning without the speaker's documented consent.
- Audio masters and takes are not committed to this public repository.
- Automatic publishing and channel management are out of scope.

See [`AGENTS.md`](AGENTS.md) for the full contract. The audio layer is delivered in stages: rules and validation first, then the `audio/` structure and contracts, then the audio skills and workflows.

## Repository map

```text
.agents/skills/                 Agent Skills-format skill library
  visual-director/              Visual production orchestration
  reference-look-analysis/      Extract style, framing, motion, palette
  blender-3d-animation/         Procedural 3D scenes and camera animation
  comfyui-video-generation/     Generative video workflows
  motion-graphics/              Maps, diagrams, titles, graphic animation
  video-editing/                Assembly, finishing, export for every mode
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

The illustration above is an original schematic of the intended visual language. It is not a render, and `scene.py` frames the shot differently. CI renders stills and a half-size video (this test shot is `SILENT_VISUAL`) as build artifacts. The private source-derived contact sheet is excluded from all public deliverables.

The test's visual language is vertical framing, a cold polar palette, faceted mountains, ice floes, a dark spherical balloon, a timber structure, a distant ship silhouette, and a slow controlled camera push. It does not reuse source-video footage or claim historical accuracy.

## Output contract

Every production task should preserve:
- Editable source scene/project
- Rebuildable scripts and workflow JSON where applicable
- Final master for the declared mode, plus a silent review copy
- Audio provenance and audio QA notes for audio modes
- Preview stills/contact sheets
- Model, tool, seed, settings, and asset-provenance notes
- QA report stating what was actually inspected

## Licensing

Original project files are MIT licensed. External tools, models, assets, and user-provided references keep their own licenses and rights. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
