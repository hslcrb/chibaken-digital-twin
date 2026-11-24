import unittest
from tooling.cityhall_facade import clip_to_triangle, selected_side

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
        self.assertIsNone(selected_side((.77,.64,0)))
        self.assertIsNone(selected_side((0,0,1)))
