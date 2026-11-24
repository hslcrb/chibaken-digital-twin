import unittest
from tooling.porttower_facade import GLASS_WIDTH, GLASS_HEIGHT, spans


class PortTowerFacadeTests(unittest.TestCase):
    def test_regular_panes_keep_glass_not_pitch_dimensions(self):
        for dimension, module, seam in [(15.115, GLASS_WIDTH, .028), (124.10, GLASS_HEIGHT, .022)]:
            parts = spans(dimension, module, seam)
            self.assertAlmostEqual(parts[0][0], seam / 2)
            self.assertAlmostEqual(parts[-1][1], dimension - seam / 2)
            self.assertAlmostEqual(parts[0][1]-parts[0][0],parts[-1][1]-parts[-1][0])
            for i, (lo, hi) in enumerate(parts):
                self.assertGreater(hi, lo)
                self.assertLessEqual(hi - lo, module + 1e-9)
                if i:
                    self.assertAlmostEqual(lo - parts[i-1][1], seam)
                if 0 < i < len(parts)-1:
                    self.assertAlmostEqual(hi-lo,module)

    def test_tiny_panel_zone_fails_instead_of_making_negative_glass(self):
        with self.assertRaises(ValueError):
            spans(.009, GLASS_WIDTH, .028)
