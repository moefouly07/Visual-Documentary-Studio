# First Style Test — TUBBA_STYLE_001

## Objective
Test the visual language seen in the user-supplied reference: a vertical, restrained, low-poly 3D documentary reconstruction with cold polar colors, faceted mountains, snow/ice, a dark spherical hero object, timber construction, a distant ship silhouette, and a slow camera push.

This is an original visual study. It does not assert historical accuracy, reproduce the source footage, or include its captions, archival photos, voice, music, or sound.

## Scene contents
- Editable Blender scene generator: `blender/scene.py`
- Shot definition: `shot.json`
- VTK proxy preview renderer: `preview/render_vtk_preview.py`
- Expected Blender project: `output/tubba_style_test.blend`
- Expected Blender render: `renders/tubba_style_test.mp4`
- Original visual style schematic: `preview/output/style-study-schematic.svg`
- Local proxy MP4 and raster contact sheets: delivered in the foundation ZIP, not committed in this source-focused repository snapshot

## Blender render
Use Blender 4.x or later. From this folder:

```bash
blender --background --python blender/scene.py
blender output/tubba_style_test.blend --background --render-anim
```

The first command creates and saves the editable `.blend`. The second renders the configured animation. The scene is set to 540×960, 30 fps, six seconds, H.264, and no audio.

To render only a still at the opening frame:

```bash
blender output/tubba_style_test.blend --background --render-frame 1 --render-output preview/opening
```

## Proxy preview
A VTK-based proxy renderer is included for environments without Blender. It renders a related low-poly composition for immediate visual review. It is **not** a Blender render and does not replace or certify the `.blend` file. It requires Python and `vtk`.

```bash
python preview/render_vtk_preview.py
```

## Acceptance checks
1. The hero balloon and timber structure read clearly in the vertical frame.
2. The mountains remain faceted and secondary; the subject remains dominant.
3. Snow/ice and water create depth without excessive surface detail.
4. Camera motion is slow and stable.
5. No audio stream is present in the final MP4.
6. The Blender `.blend` opens successfully in the documented Blender version.

## Current execution note
The current build environment did not have Blender installed. The `.blend` file therefore was not generated or reopened during foundation development. The Blender Python scene generator is provided as the editable source and must be run on a machine with Blender. The VTK proxy is a separate implementation and must not be described as a Blender render.
