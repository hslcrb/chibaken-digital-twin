import math, unittest
from tooling.geo import decode, meters, tile_pixel
class GeoTest(unittest.TestCase):
    def test_signed_and_missing_elevation_are_distinct(self):
        self.assertEqual(decode((0, 0, 0)), 0)
        self.assertEqual(decode((0, 0, 100)), 1)
        self.assertEqual(decode((255, 255, 156)), -1)
        self.assertIsNone(decode((128, 0, 0)))
    def test_east_and_north_are_positive(self):
        self.assertEqual(meters(140.3, 35.5), (0, 0))
        x,y=meters(140.4,35.6)
        self.assertTrue(9_000<x<9_200 and 11_000<y<11_200)
    def test_web_mercator_equator(self):
        self.assertEqual(tile_pixel(0,0,0),(128,128))
        _, y=tile_pixel(140.0,35.5,10)
        self.assertGreater(y,tile_pixel(140.0,36.0,10)[1])
if __name__ == '__main__': unittest.main()
