import unittest
from tooling.marine import blend, depth_color, grid_xy, surface_z
class MarineTest(unittest.TestCase):
    def test_geotiff_center_coordinate(self):
        tx=(135,1/240,0,45,0,-1/240)
        self.assertEqual(grid_xy(tx,135+1/480,45-1/480),(0,0))
        self.assertEqual(grid_xy(tx,135+3/480,45-5/480),(1,2))
    def test_shore_color_is_not_deep_color(self):
        self.assertNotEqual(depth_color(-5,0.1),depth_color(-800,15))
        self.assertGreater(depth_color(-5,0.1)[1],depth_color(-800,15)[1])
    def test_surface_is_bounded_and_still(self):
        heights=[surface_z(x,y) for y in range(-30,70) for x in range(-80,90)]
        self.assertGreaterEqual(min(heights),-0.068)
        self.assertLessEqual(max(heights),-0.042)
        self.assertEqual(surface_z(0,0),surface_z(0,0))
    def test_ramp_clamps(self):
        self.assertEqual(blend(-1,[(0,(0,0,0)),(10,(1,1,1))]),(0,0,0))
        self.assertEqual(blend(5,[(0,(0,0,0)),(10,(1,1,1))]),(.5,.5,.5))
