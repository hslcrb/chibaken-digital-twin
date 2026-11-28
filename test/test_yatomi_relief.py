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
from yatomi_drape import ribbon_faces


def gz(path):
    return json.loads(gzip.decompress(path.read_bytes()))


class YatomiDrapeTests(unittest.TestCase):
    def test_diagonal_ribbon_split_exact(self):
        area=LineString([(-7,-4),(8,3)]).buffer(1,cap_style=2)
        tris=ribbon_faces(area,10,10)
        h=partial(triangle_height,[[4,7,12],[12,4,10],[2,9,1]],10,10)
        self.assertTrue(tris)
        self.assertAlmostEqual(area.area,sum(Polygon(t).area for t in tris),delta=.001)
        for tri in tris:
            center=tuple(sum(p[i] for p in tri)/3 for i in (0,1))
            self.assertAlmostEqual(sum(h(*p) for p in tri)/3,h(*center),delta=.00002)

    def test_published_real_source_counts_and_bounds(self):
        d=gz(ROOT/'blender/osm/sakura-yatomi.json.gz')
        buildings=gz(ROOT/'public/data/osm/sakura-yatomi-footprints.geojson.gz')
        lines=gz(ROOT/'public/data/osm/sakura-yatomi-lines.geojson.gz')
        self.assertEqual((d['half'],d['step'],len(d['terrain'])),(900,10,181))
        self.assertEqual(d['terrainCounts'],{'dem5a_png':32308,'dem_png':453})
        self.assertEqual(len(d['provenance']['gsiTileSha256']),12)
        self.assertEqual(len(buildings['features']),9)
        self.assertEqual(len(lines['features']),112)
        self.assertEqual(lines['license'],'ODbL-1.0')
        self.assertEqual(lines['source']['pbfSha256'],d['provenance']['osmLinePbfSha256'])
        self.assertEqual({x['id'] for x in d['lines']},{x['id'] for x in lines['features']})
        self.assertEqual({x['id'] for x in d['buildings']},{x['id'] for x in buildings['features']})
        self.assertEqual(d['terrainBaselineStats']['maxAbsM'],16.2587)
        self.assertEqual(d['terrainBaselineStats']['coreMaxAbsM'],14.8438)
        extent=box(-815,-815,815,815)
        for o in d['lines']:
            self.assertTrue(all(extent.covers(LineString(seg)) for seg in o['lines']))

    def test_real_ribbons_lie_on_same_dem_planes_and_avoid_buildings(self):
        d=gz(ROOT/'blender/osm/sakura-yatomi.json.gz')
        h=partial(triangle_height,d['terrain'],d['half'],d['step'])
        buildings=unary_union([Polygon(p['rings'][0],p['rings'][1:]) for b in d['buildings'] for p in b['parts']])
        terrain_span=box(-900,-900,900,900)
        for key,faces in d['surfaces'].items():
            area=0
            for tri in faces:
                g=Polygon(tri)
                self.assertGreater(g.area,0)
                self.assertLess(g.intersection(buildings).area,1e-4)
                self.assertTrue(terrain_span.covers(g))
                center=tuple(sum(p[i] for p in tri)/3 for i in (0,1))
                self.assertAlmostEqual(sum(h(*p) for p in tri)/3,h(*center),delta=.00003)
                area+=g.area
            self.assertAlmostEqual(area,d['surfaceStats'][key]['drawnAreaM2'],delta=.003)

    def test_seam_changes_only_display_perimeter_and_leaves_surface_support(self):
        d=gz(ROOT/'blender/osm/sakura-yatomi.json.gz')
        terrain,display=d['terrain'],d['displayTerrain']
        self.assertEqual(d['terrainTransition']['regionalThroughM'],50)
        self.assertEqual(d['terrainTransition']['measuredFromM'],75)
        self.assertEqual(sum(a!=b for ra,rb in zip(terrain,display,strict=True)
                                   for a,b in zip(ra,rb,strict=True)),5536)
        measured=partial(triangle_height,terrain,d['half'],d['step'])
        shown=partial(triangle_height,display,d['half'],d['step'])
        for faces in d['surfaces'].values():
            for t in faces:
                for p in t:
                    self.assertAlmostEqual(measured(*p),shown(*p),places=5)
        for building in d['buildings']:
            for part in building['parts']:
                for ring in part['rings']:
                    for p in ring:
                        self.assertAlmostEqual(measured(*p),shown(*p),places=5)


if __name__=='__main__':
    unittest.main()
