import functools
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tooling"))

from osm_dem_contact import triangle_edge_cuts, triangle_height, ground_contact_ring


class TerrainContact(unittest.TestCase):
    def test_grid_and_diagonals_are_deduplicated_at_vertex(self):
        self.assertEqual(triangle_edge_cuts((-7, -7), (7, 7), 10, 10), [.5])
        self.assertEqual(triangle_edge_cuts((7, 7), (-7, -7), 10, 10), [.5])
        self.assertEqual(triangle_edge_cuts((0, 0), (10, 10), 10, 10), [])

    def test_diagonal_only_crossing_hits_peak_and_valley(self):
        ring = [(-8, -5), (-2, -5), (-2, -4), (-8, -4)]
        for sign in (-1, 1):
            rows = [[10*sign, 0, 0], [0, 10*sign, 0], [0, 0, 0]]
            h = functools.partial(triangle_height, rows, 10, 10)
            self.assertEqual(triangle_edge_cuts(ring[0], ring[1], 10, 10), [.5])
            self.assertAlmostEqual((h(*ring[0])+h(*ring[1]))*.5, 7*sign)
            self.assertAlmostEqual(h(-5, -5), 10*sign)
            points = ground_contact_ring(ring, h, 10, 10)
            for got, wanted in zip(points[1], (-5, -5, 10*sign)):
                self.assertAlmostEqual(got, wanted)
            for i in range(2):
                x,y,z=points[i]
                xp,yp,zp=points[i+1]
                for j in range(11):
                    t=j/10
                    self.assertAlmostEqual(z+t*(zp-z), h(x+t*(xp-x),y+t*(yp-y)))

    def test_preserve_planar_rings(self):
        ring = [(-7, -8), (9, -4), (8, 9), (-8, 9)]
        h = lambda x,y: x+2*y
        self.assertEqual(ground_contact_ring(ring,h,10,10), [(x,y,h(x,y)) for x,y in ring])

    def test_outer_grid_bounds_are_safe(self):
        self.assertEqual(triangle_height([[0,1],[2,3]], 5, 10, 5, 5),3)
        with self.assertRaises(ValueError):
            triangle_height([[0,1],[2,3]], 5, 10, -6, 0)


if __name__ == '__main__':
    unittest.main()
