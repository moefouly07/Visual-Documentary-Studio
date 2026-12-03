# Visual QA Report — TUBBA_STYLE_001

Status: `LAYOUT TESTS PASS / BLENDER RENDER NOT YET VERIFIED`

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
| Blender execution | NOT CHECKED |
| Rendered stills inspection | NOT CHECKED |
| Full playback review | NOT CHECKED |
| Audio stream absence | NOT CHECKED |

The earlier VTK proxy results are retired: that proxy drew the balloon away from its seams and did not represent the Blender scene.

Historical accuracy is not asserted.
