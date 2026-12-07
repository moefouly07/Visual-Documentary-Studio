# Blender Scene → Video

1. Read the scene's `README.md` and visual shot card.
2. Run the generator with the intended Blender executable:
   ```bash
   blender --background --python-exit-code 1 --python blender/scene.py
   ```
3. Confirm that a fresh `.blend` exists and opens in the target Blender version.
4. Render a low-resolution preview first. Inspect several frames across the entire move.
5. Adjust camera, scale, lighting, and animation until the style-frame gate passes.
6. Render the final scene as a video or PNG sequence. Blender output is picture only; audio is joined at assembly.
7. Inspect the actual MP4 with `ffprobe`; verify the render has a video stream only.

Do not report a render complete from process launch alone. Verify the file exists, is recent, decodes, and matches the requested dimensions and duration.
