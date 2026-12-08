# First Style Test — TUBBA_STYLE_001

## Objective
Test the visual language seen in the user-supplied reference: a vertical, restrained, low-poly 3D documentary reconstruction with cold polar colors, faceted mountains, snow/ice, a dark spherical hero object, timber construction, a distant ship silhouette, and a slow camera push.

This is an original visual study. It does not assert historical accuracy, reproduce the source footage, or include its captions, archival photos, voice, music, or sound.

## Scene contents
- Editable Blender scene generator: `blender/scene.py`
- Shot definition: `shot.json`
- Layout and colour maths: `blender/layout.py`
- Layout tests (no Blender needed): `test_layout.py`
- Expected Blender project: `output/tubba_style_test.blend`
- Expected Blender render: `renders/tubba_style_test.mp4`
- Original visual style schematic: `preview/output/style-study-schematic.svg`
- The schematic is a concept illustration. `scene.py` does not generate it and the real framing differs.

## Blender render
Target versions: Blender 4.5 LTS and 5.0 (both are in the CI matrix; check the latest CI run for their status). From this folder:

```bash
# save the editable .blend
blender --background --python-exit-code 1 --python blender/scene.py
# first, middle and last frame as PNG
blender --background --python-exit-code 1 --python blender/scene.py -- --stills renders/stills
# full MP4 (picture stage, no audio)
blender --background --python-exit-code 1 --python blender/scene.py -- --render
```

Add `--engine cycles` on machines without a GPU. Scene settings and palette are read from `shot.json`.

Layout tests:

```bash
python -m unittest test_layout -v
```

## Acceptance checks
1. The hero balloon and timber structure read clearly in the vertical frame.
2. The mountains remain faceted and secondary; the subject remains dominant.
3. Snow/ice and water create depth without excessive surface detail.
4. Camera motion is slow and stable.
5. No audio stream is present in the MP4 (picture-stage render; audio is added at assembly).
6. The Blender `.blend` opens successfully in the documented Blender version.

## Current execution note
CI renders stills and a half-size picture-stage video with Blender 4.5.0 and 5.0.1 using Cycles on CPU. The default Eevee engine has not been tested, and the rendered frames still need visual review. See `QA_REPORT.md`.
