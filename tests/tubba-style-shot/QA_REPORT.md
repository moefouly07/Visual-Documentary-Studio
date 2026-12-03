# Visual QA Report — TUBBA_STYLE_001

Status: `BLENDER 4.5.0 AND 5.0.1 RENDER IN CI / SNOW CAP ADJUSTMENT AWAITING VISUAL REVIEW`

## Fixed in this revision
| Issue | Change |
|---|---|
| Water hidden under the snow plane; floes and ship sat on snow | Open water plane plus a small ice shelf under the structure |
| Balloon envelope rested on the timber deck, hiding the cables | Envelope raised; cables now end on its surface |
| sRGB values used as linear colours | Hex palette converted to linear; view transform set to Standard |
| `Action.fcurves` and video format selection incompatible with Blender 5 | F-curve loop removed; `media_type` set before `file_format` |
| VTK proxy diverged from the Blender scene | Proxy removed; previews come from Blender |

## Checks
| Check | Result |
|---|---|
| Layout tests (floes, ship, balloon gap, framing, colour round-trip) | PASS |
| Blender execution (4.5.0, 5.0.1; Cycles CPU; CI run 47032515259) | PASS |
| Stills from first CI render (frames 1, 90, 180) | Reviewed: too dark; right-hand mountains darker than sky; balloon seams off the surface |
| Stills after the lighting and seam changes (CI run 47035333478) | Reviewed: mountains separate from sky, seams seated; snow caps too faint |
| Stills after the snow cap adjustment | NOT CHECKED |
| Full playback review | NOT CHECKED |
| Half-size video: no audio stream, size, codec, fps, frame count (CI) | PASS |
| Eevee render | NOT CHECKED |

The earlier VTK proxy results are retired: that proxy drew the balloon away from its seams and did not represent the Blender scene.

Historical accuracy is not asserted.
