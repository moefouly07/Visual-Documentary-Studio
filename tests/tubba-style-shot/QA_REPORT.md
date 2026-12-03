# Visual QA Report — TUBBA_STYLE_001

Status: `LOCAL PROXY PREVIEW PASSED BASIC FILE CHECKS / BLENDER RENDER NOT RUN`

## Proxy preview generated locally
- File: `preview/output/tubba_style_test_proxy.mp4`
- Resolution: 540×960
- Frame rate: 30 fps
- Duration: 6.0 seconds
- Video codec: H.264
- Audio stream: none (verified by `ffprobe`)
- Full decode: passed with FFmpeg decode-to-null test
- Render implementation: VTK proxy scene, not Blender

## Visual inspection performed locally
- Opening / midpoint / ending stills generated and assembled into a raster contact sheet.
- A timeline contact sheet was generated for camera progression.
- Both sheets were visually inspected for framing and camera progression.
- Main subject (dark spherical balloon + timber structure) remains prominent in a vertical frame.
- Faceted pale mountains, blue-grey ice/water, and scattered floes establish the reference-inspired polar visual grammar.
- Camera push is present and restrained.

The local MP4 and raster QA sheets are included in the downloadable foundation ZIP, not in this source-focused public repository snapshot. The vector schematic in this repository is an original art-direction illustration, not a rendered frame.

## Not checked / remaining
- Blender scene script has not been executed because Blender was not installed in the build environment.
- No `.blend` file has been generated or reopened.
- The VTK proxy and Blender scene generator are separate implementations; compare their look after running the Blender generator on a machine with Blender.
- Historical accuracy is not asserted.

## Decision
The visual direction is suitable for a first style test, not yet approved as the final style system. The next validation is to render the Blender scene, compare its first/middle/last frames with the local proxy and the user reference, then adjust proportions, lighting, and camera path.
