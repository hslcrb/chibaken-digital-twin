import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tooling'))
from extract_osm_buildings import extract
from shapely.geometry import box, shape
from gzip import open as gzip_open
import json


class Footprints(unittest.TestCase):
    def test_multipolygon_preserves_courtyard_and_owns_duplicate_way(self):
        coords = [(140,35),(140.005,35),(140.005,35.005),(140,35.005),
                  (140.001,35.001),(140.002,35.001),(140.002,35.002),(140.001,35.002)]
        nodes = ''.join(f'<node id="{i}" lon="{x}" lat="{y}"/>' for i,(x,y) in enumerate(coords,1))
        def ring(i, ids, tag=''):
            return f'<way id="{i}">'+''.join(f'<nd ref="{n}"/>' for n in ids)+tag+'</way>'
        source = '<osm version="0.6">'+nodes+ring(100,[1,2,3,4,1],'<tag k="building" v="yes"/>')+ring(101,[5,6,7,8,5])+'''<relation id="300">
          <member type="way" ref="100" role="outer"/><member type="way" ref="101" role="inner"/>
          <tag k="type" v="multipolygon"/><tag k="building" v="yes"/>
        </relation></osm>'''
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/'sample.osm'
            file.write_text(source)
            features, counts = extract(file,(139.99,34.99,140.01,35.01))
        self.assertEqual(counts['duplicate_way'],1)
        self.assertEqual([x['id'] for x in features],['relation/300'])
        self.assertEqual(len(features[0]['geometry']['coordinates'][0]),2)

    def test_municipal_snapshot_ids_are_unique_and_in_boundary(self):
        root = Path(__file__).resolve().parents[1]
        source = json.loads((root/'blender/chiba-input.json').read_text())
        seen = set()
        for city,code,count,relations in [('sakura','12212',7004,15),('yachiyo','12221',15449,11),('narita','12211',19148,29),('inzai','12231',1415,7),('yotsukaido','12228',5903,2)]:
            with self.subTest(city=city):
                with gzip_open(root/f'public/data/osm/{city}-city.geojson.gz','rt') as f:
                    data = json.load(f)
                boundary = shape(next(x['geometry'] for x in source['municipalities'] if x['code']==code))
                ids = {x['id'] for x in data['features']}
                self.assertEqual(len(ids),len(data['features']))
                self.assertFalse(seen & ids, "OSM building belongs to only one city")
                seen.update(ids)
                self.assertEqual(len(ids),data['counts']['published'])
                self.assertEqual(len(ids),count)
                self.assertEqual(sum(i.startswith('relation/') for i in ids),relations)
                self.assertTrue(all(boundary.covers(shape(f['geometry']).representative_point()) for f in data['features']))



if __name__ == '__main__':
    unittest.main()
