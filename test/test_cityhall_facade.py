import unittest
from tooling.cityhall_facade import clip_to_triangle, selected_side, northeast_glass

class CityHallFacadeTests(unittest.TestCase):
    def test_bands_are_trimmed_at_real_wall_diagonal(self):
        triangle=[(0,0),(10,0),(0,10)]
        poly=clip_to_triangle(triangle,(2,6,4,7))
        self.assertGreaterEqual(len(poly),3)
        self.assertTrue(all(x+y<=10.000001 and 2<=x<=6 and 4<=y<=7 for x,y in poly))
        self.assertEqual(clip_to_triangle(triangle,(8,9,4,7)),[])

    def test_scope_excludes_unverified_or_horizontal_faces(self):
        self.assertEqual(selected_side((-.77,-.64,0)),'southwest')
        self.assertEqual(selected_side((.64,-.77,0)),'southeast')
        self.assertEqual(selected_side((.77,.64,0)),'northeast')
        self.assertIsNone(selected_side((-.64,.77,0)))
        self.assertIsNone(selected_side((0,0,1)))


    def test_northeast_design_only_covers_primary_high_wing_plane(self):
        self.assertEqual(list(northeast_glass(-319.91)), [])
        self.assertEqual(list(northeast_glass(-395.17)), [])
        rows=list(northeast_glass(-382.65))
        self.assertEqual(len(rows), 36)
        self.assertTrue(all(384 < low < high < 481 and 14 < base < top < 52
                            for low,high,base,top in rows))
        self.assertGreater(rows[1][3]-rows[1][2],rows[0][3]-rows[0][2])
