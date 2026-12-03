"""Layout checks that run without Blender. They do not replace looking at a render."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "blender"))
import layout as L


def inside(x, y, poly):
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) / (y2 - y1) * (x2 - x1):
            hit = not hit
    return hit


def gap_to_shelf(x, y):
    best = float("inf")
    for (x1, y1), (x2, y2) in zip(L.SHELF_OUTLINE, L.SHELF_OUTLINE[1:] + L.SHELF_OUTLINE[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return best


class LayoutTest(unittest.TestCase):
    def test_floes_are_in_open_water(self):
        for i, (x, y, r) in enumerate(L.FLOES):
            self.assertFalse(inside(x, y, L.SHELF_OUTLINE), f"floe {i} is on the shelf")
            self.assertGreater(gap_to_shelf(x, y), r, f"floe {i} overlaps the shelf")
            for x2, y2, r2 in L.FLOES[i + 1:]:
                self.assertGreater(math.hypot(x - x2, y - y2), r + r2, f"floe {i} overlaps another floe")

    def test_ship_floats_and_shelf_rises_above_water(self):
        self.assertFalse(inside(*L.SHIP_XY, L.SHELF_OUTLINE))
        self.assertGreater(L.SHELF_TOP, L.WATER_TOP)

    def test_balloon_clears_the_deck_and_cables_reach_it(self):
        bottom = L.BALLOON_CENTER[2] - L.BALLOON_RADII[2]
        self.assertGreater(bottom - L.DECK_TOP, 0.5)
        for foot, anchor in L.cables():
            self.assertGreater(anchor[2] - foot[2], 0.8)

    def test_hero_stays_in_frame_for_the_whole_move(self):
        top = (0, 0, L.BALLOON_CENTER[2] + L.BALLOON_RADII[2])
        points = [top] + [(x, y, z) for x in (-2.02, 2.02) for y in (-1.27, 1.27) for z in (L.SHELF_TOP, L.DECK_TOP)]
        for step in range(21):
            for point in points:
                u, v = L.project(point, step / 20)
                self.assertTrue(0.03 < u < 0.97 and 0.08 < v < 0.92, (step, point, u, v))

    def test_palette_hex_is_converted_to_linear(self):
        def to_srgb(c):
            return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        for code in L.SHOT["palette"].values():
            back = "#" + "".join(f"{round(to_srgb(c) * 255):02X}" for c in L.hex_to_linear(code))
            self.assertEqual(back, code)


if __name__ == "__main__":
    unittest.main()
