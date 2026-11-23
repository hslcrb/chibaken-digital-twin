import json, unittest
from pathlib import Path
from tooling.coast_math import grid_extent, validate
class DetailTest(unittest.TestCase):
    def test_extent_is_symmetric_and_ordered(self):
        x,y=grid_extent(140.8686,35.7078,800,5)
        self.assertEqual(x[2],140.8686);self.assertEqual(y[2],35.7078)
        self.assertLess(x[0],x[-1]);self.assertLess(y[0],y[-1])
    def test_ground_at_authoritative_tower_coordinate(self):
        self.assertEqual(validate([[None,2.,None],[4.,18.,1.],[None,5.,None]]),18.)
        with self.assertRaises(ValueError):validate([[1.,None,None],[None,None,1.],[None,None,None]])
    def test_independent_authority_parameters(self):
        sites=json.loads((Path(__file__).parents[1]/'tooling/coast_sites.json').read_text())
        self.assertEqual([(v['id'],v['heightM']) for v in sites if v['heightM'] is not None],[('inubosaki',31),('sunosaki',15),('futtsu',21.8),('porttower',125.15)])
        self.assertEqual(next(v for v in sites if v['id']=='porttower')['tipHeightM'],137.25)
        self.assertTrue(all(34<v['latitude']<36 and 139<v['longitude']<141 for v in sites))
    def test_bay_scenes_do_not_claim_a_tower_height(self):
        sites=json.loads((Path(__file__).parents[1]/'tooling/coast_sites.json').read_text())
        by_id={v['id']:v for v in sites}
        for id in ('katakai','byobugaura','niemonjima','tateyama'):
            with self.subTest(site=id):
                self.assertIsNone(by_id[id]['heightM'])
                self.assertTrue(by_id[id]['source'].startswith('https://'))
