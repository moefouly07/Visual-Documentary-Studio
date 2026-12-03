"""Scene layout and colour maths. Pure Python (no bpy) so it can be tested anywhere."""
from __future__ import annotations
import json
import math
from pathlib import Path

SHOT = json.loads((Path(__file__).resolve().parents[1] / "shot.json").read_text(encoding="utf-8"))

# Heights (Z). The water must stay below everything that floats or stands on it.
WATER_TOP = -0.29
SHELF_TOP = 0.075   # underside of the timber structure

# Irregular ice shelf under the hero structure (X, Y outline, counter-clockwise).
SHELF_OUTLINE = [(-4.6, -1.6), (-3.0, -3.1), (0.4, -2.8), (3.4, -3.2), (4.7, -1.0),
                 (4.1, 1.9), (1.6, 2.7), (-2.2, 2.4), (-4.4, 1.2)]

# (x, y, radius)
FLOES = [
    (-5.7, -8.0, 1.15), (-3.2, -9.1, 1.0), (0.0, -8.8, 1.25), (3.1, -8.0, 1.05),
    (5.2, -6.2, 0.9), (-4.2, -5.5, 0.75), (1.7, -5.2, 0.85), (4.4, -10.0, 0.85),
    (-1.7, -11.0, 0.8), (7.2, -8.7, 0.9), (-7.0, -10.8, 0.85), (0.2, 4.6, 0.8),
    (5.2, 3.4, 0.7), (-5.6, 3.6, 0.65),
]

# (x, y, width, height, depth)
MOUNTAINS = [
    (-9.0, 10.5, 9.0, 5.6, 2.5), (-4.7, 11.0, 7.0, 4.7, 2.2), (0.0, 12.2, 9.0, 6.0, 2.8),
    (5.2, 11.6, 8.8, 5.3, 2.7), (9.2, 10.4, 7.5, 4.5, 2.3),
]

SHIP_XY = (3.1, 6.2)

DECK_TOP = 3.75 + 0.22 / 2
BALLOON_RADII = (1.57, 1.57 * 0.96, 1.57 * 1.12)
BALLOON_GAP = 0.95  # visible air between deck and envelope, so the cables read
BALLOON_CENTER = (0.0, 0.0, DECK_TOP + BALLOON_GAP + BALLOON_RADII[2])
CABLE_FEET = [(-0.92, -0.72), (0.92, -0.72), (-0.92, 0.72), (0.92, 0.72)]


def balloon_underside(x: float, y: float) -> float:
    """Z of the lower envelope surface above (x, y)."""
    rx, ry, rz = BALLOON_RADII
    k = 1.0 - (x / rx) ** 2 - (y / ry) ** 2
    return BALLOON_CENTER[2] - rz * math.sqrt(k)


def cables():
    """(foot on the deck, anchor on the envelope) pairs."""
    out = []
    for sx, sy in CABLE_FEET:
        ax, ay = sx * 0.8, sy * 0.8
        out.append(((sx, sy, DECK_TOP), (ax, ay, balloon_underside(ax, ay))))
    return out


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(code: str) -> tuple[float, float, float]:
    """Blender colour inputs are linear; palette hex codes are sRGB."""
    code = code.lstrip("#")
    return tuple(srgb_to_linear(int(code[i:i + 2], 16) / 255) for i in (0, 2, 4))


def camera_at(t: float):
    """Linear sample between the two camera keys (t in 0..1)."""
    a, b = SHOT["camera"]["start"], SHOT["camera"]["end"]
    mix = lambda p, q: tuple(m + (n - m) * t for m, n in zip(p, q))
    return mix(a["location"], b["location"]), mix(a["target"], b["target"])


def project(point, t: float):
    """Project a world point to normalised frame coords (0..1, origin top-left)."""
    pos, target = camera_at(t)
    sub = lambda p, q: [m - n for m, n in zip(p, q)]
    dot = lambda p, q: sum(m * n for m, n in zip(p, q))
    unit = lambda v: [m / math.sqrt(dot(v, v)) for m in v]
    cross = lambda p, q: [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]]
    f = unit(sub(target, pos))
    r = unit(cross(f, [0, 0, 1]))
    u = cross(r, f)
    d = sub(point, pos)
    z = dot(d, f)
    w, h = SHOT["resolution"]
    half_v = SHOT["camera"]["sensor_height_mm"] / 2 / SHOT["camera"]["lens_mm"]
    half_h = half_v * w / h
    return 0.5 + dot(d, r) / z / half_h / 2, 0.5 - dot(d, u) / z / half_v / 2
