"""Project an independently licensed footprint extract onto GSI terrain."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from math import cos, radians
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import urlopen

from PIL import Image
from shapely import constrained_delaunay_triangles, transform
from shapely.geometry import shape
from shapely.geometry.polygon import orient

from geo import EARTH_RADIUS, decode, tile_pixel

CENTER = (140.2249, 35.7235)
STEP = 10
HALF = 390
GSI = 'https://cyberjapandata.gsi.go.jp/xyz'


def height(tags):
    raw = tags.get('height', '').strip()
    if re.fullmatch(r'\d+(?:\.\d+)?(?: ?m)?', raw):
        h = float(raw.rstrip(' m'))
        if .8 <= h <= 300:
            return h, 'mapped_meters'
    raw = tags.get('building:levels', '').strip()
    if re.fullmatch(r'\d+(?:\.\d+)?', raw) and .5 <= float(raw) <= 90:
        return float(raw)*3.05+.55, 'estimated_from_levels'
    kind = tags['building']
    return {'garage': 2.8, 'garages': 2.8, 'shed': 2.7, 'apartments': 10,
            'industrial': 8, 'warehouse': 7, 'retail': 5.7}.get(kind, 6.2), 'estimated_default'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--cache', type=Path, default=Path('.source-cache/osm-gsi'))
    a = p.parse_args()
    lon, lat = CENTER
    ky = EARTH_RADIUS*radians(1)
    kx = ky*cos(radians(lat))
    a.cache.mkdir(parents=True, exist_ok=True)
    tiles, sources, terrain_counts = {}, {}, Counter()

    def z_at(e, n):
        for layer, zoom in [('dem5a_png', 15), ('dem_png', 14)]:
            x, y = tile_pixel(lon+e/kx, lat+n/ky, zoom)
            url = f'{GSI}/{layer}/{zoom}/{x//256}/{y//256}.png'
            if url not in tiles:
                dest = a.cache / url.replace(GSI+'/', '').replace('/', '-')
                try:
                    if not dest.exists():
                        with urlopen(url, timeout=15) as response:
                            data = response.read()
                        dest.write_bytes(data)
                    data = dest.read_bytes()
                    tiles[url] = Image.open(BytesIO(data)).convert('RGB')
                    sources[url] = sha256(data).hexdigest()
                except HTTPError as err:
                    if err.code != 404:
                        raise
                    tiles[url] = None
            image = tiles[url]
            v = decode(image.getpixel((x%256, y%256))) if image else None
            if v is not None:
                terrain_counts[layer] += 1
                return v
        raise ValueError(f'No DEM at {e}, {n}; no invented height.')

    axis = list(range(-HALF, HALF+1, STEP))
    terrain = [[z_at(e,n) for e in axis] for n in axis]
    height_counts = Counter()
    buildings = []
    source_bytes = a.source.read_bytes()
    for entry in json.loads(source_bytes)['features']:
        geom = shape(entry['geometry'])
        def local(x, y, z=None):
            return ((x-lon)*kx, (y-lat)*ky)
        h, method = height(entry['properties'])
        blocks = []
        for sub in geom.geoms:
            polygon = orient(transform(sub, local, interleaved=False), sign=1)
            if not polygon.is_valid or polygon.area <= .05:
                raise ValueError('Unusable sub-polygon: '+entry['id'])
            if not all(abs(x) < HALF for x in polygon.bounds):
                raise ValueError('Increase terrain halo for '+entry['id'])
            tris = list(constrained_delaunay_triangles(polygon).geoms)
            if abs(sum(t.area for t in tris)-polygon.area) > 1e-5:
                raise ValueError('Triangulation Mismatch: '+entry['id'])
            raw = lambda ring: [[round(x,3),round(y,3)] for x,y in list(ring.coords)[:-1]]
            blocks.append({'rings':[raw(polygon.exterior), *[raw(x) for x in polygon.interiors]],
                           'triangles':[raw(orient(t,sign=1).exterior) for t in tris]})
        height_counts[method] += 1
        buildings.append({'id':entry['id'],'kind':entry['properties']['building'],
                          'heightM':round(h,3),'heightSource':method,'parts':blocks})
    source = {'footprintsSha256':sha256(source_bytes).hexdigest(),'gsiTileSha256':sources}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({'center':CENTER,'half':HALF,'step':STEP,'terrain':terrain,
        'terrainCounts':terrain_counts,'heightCounts':height_counts,
        'buildings':buildings,'provenance':source},separators=(',',':'))+'\n')
    print(len(buildings),dict(height_counts),dict(terrain_counts),flush=True)


if __name__ == '__main__':
    main()
