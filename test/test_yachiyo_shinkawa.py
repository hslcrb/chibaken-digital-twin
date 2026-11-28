"""Validate playback meshes against the Yachiyo source and exact terrain."""
from functools import partial
import gzip
import json
from pathlib import Path
import sys
import unittest

from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tooling'))
from osm_dem_contact import triangle_height


def gz(path):
    return json.loads(gzip.decompress((ROOT/path).read_bytes()))


class ShinkawaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=gz('blender/osm/yachiyo-shinkawa.json.gz')
        cls.lines=gz('public/data/osm/yachiyo-shinkawa-lines.geojson.gz')
        cls.structures=gz('public/data/osm/yachiyo-shinkawa-footprints.geojson.gz')

    def test_all_source_ids_present_and_requested_scope(self):
        d=self.d
        self.assertEqual((d['center'],d['half'],d['step'],len(d['terrain'])),
                         ([140.1128,35.7305],800,10,161))
        self.assertEqual(sum(d['terrainCounts'].values()),25921)
        self.assertGreater(d['terrainCounts']['dem5a_png'],24000)
        self.assertEqual(self.structures['source']['municipality'],'12221')
        self.assertGreater(len(d['buildings']),100)
        self.assertEqual({x['id'] for x in self.structures['features']},{x['id'] for x in d['buildings']})
        self.assertEqual({x['id'] for x in self.lines['features']},{x['id'] for x in d['lines']})
        self.assertEqual(self.lines['source']['pbfSha256'],d['provenance']['osmLinePbfSha256'])
        self.assertEqual(self.lines['license'],'ODbL-1.0')
        shinkawa=next(x for x in d['lines'] if x['id']=='way/60618348')
        self.assertEqual((shinkawa['name'],shinkawa['kind']),('新川','waterway'))
        self.assertGreater(d['terrainBaselineStats']['coreMaxAbsM'],5)
        for row in d['terrain']:
            self.assertEqual(len(row),161)
        for v in d['provenance']['gsiTileSha256'].values():
            self.assertRegex(v,r'^[a-f0-9]{64}$')

    def test_ribbons_on_exact_planes_and_outside_buildings(self):
        d=self.d
        measured=partial(triangle_height,d['terrain'],d['half'],d['step'])
        rendered=partial(triangle_height,d['displayTerrain'],d['half'],d['step'])
        solids=unary_union([Polygon(p['rings'][0],p['rings'][1:])
            for item in d['buildings'] for p in item['parts']])
        clip=box(-718,-718,718,718)
        for faces in d['surfaces'].values():
            for t in faces:
                area=Polygon(t)
                self.assertTrue(clip.covers(area))
                self.assertGreater(area.area,0)
                self.assertLess(area.intersection(solids).area,1e-4)
                center=tuple(sum(p[i] for p in t)/3 for i in range(2))
                self.assertAlmostEqual(sum(measured(*p) for p in t)/3,measured(*center),delta=.00003)
                for point in t:
                    self.assertAlmostEqual(measured(*point),rendered(*point),places=5)
        for building in d['buildings']:
            for part in building['parts']:
                for ring in part['rings']:
                    for point in ring:
                        self.assertAlmostEqual(measured(*point),rendered(*point),places=5)

    def test_perimeter_bake_keeps_measured_ground(self):
        d=self.d
        n=sum(a!=b for m,s in zip(d['terrain'],d['displayTerrain'],strict=True)
                   for a,b in zip(m,s,strict=True))
        report=d['terrainTransition']
        self.assertEqual(n,report['metrics']['changed'])
        self.assertGreater(n,1000)
        self.assertLess(n,6500)
        self.assertEqual((report['regionalThroughM'],report['measuredFromM']),(50,75))
        self.assertLess(report['metrics']['primaryBlend']['maxAbs'],.01)
        self.assertLess((ROOT/'public/assets/osm/yachiyo-shinkawa.glb').stat().st_size,3_000_000)


if __name__=='__main__':
    unittest.main()
