"""Project an independently licensed footprint extract onto GSI terrain."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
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
    p.add_argument('--center', type=float, nargs=2, default=CENTER)
    p.add_argument('--half', type=int, default=HALF)
    p.add_argument('--step', type=int, default=STEP)
    p.add_argument('--chunk', type=int, default=130)
    p.add_argument('--regional-dem', action='store_true')
    a = p.parse_args()
    lon, lat = a.center
    if min(a.half, a.step, a.chunk) <= 0 or (2*a.half) % a.step:
        p.error('positive dimensions and an exact grid division are required')
    ky = EARTH_RADIUS*radians(1)
    kx = ky*cos(radians(lat))
    a.cache.mkdir(parents=True, exist_ok=True)
    tiles, sources, terrain_counts = {}, {}, Counter()

    layers = [('dem_png',14)] if a.regional_dem else [('dem5a_png',15),('dem_png',14)]

    def url_at(layer, zoom, e, n):
        x, y = tile_pixel(lon+e/kx, lat+n/ky, zoom)
        return f'{GSI}/{layer}/{zoom}/{x//256}/{y//256}.png', x%256, y%256

    def read_tile(url):
        dest = a.cache / url.replace(GSI+'/', '').replace('/', '-')
        try:
            if not dest.exists():
                with urlopen(url, timeout=20) as response:
                    dest.write_bytes(response.read())
            data = dest.read_bytes()
            return url, Image.open(BytesIO(data)).convert('RGB'), sha256(data).hexdigest()
        except HTTPError as error:
            if error.code != 404:
                raise
            return url, None, None

    axis = list(range(-a.half, a.half+1, a.step))
    if a.regional_dem:
        tile_urls = sorted({url_at(layer, zoom, e,n)[0] for layer,zoom in layers for n in axis for e in axis})
        with ThreadPoolExecutor(max_workers=10) as pool:
            for u, image, sig in pool.map(read_tile,tile_urls):
                tiles[u] = image
                if sig: sources[u] = sig

    def z_at(e, n):
        for layer, zoom in layers:
            url, x, y = url_at(layer,zoom,e,n)
            if url not in tiles:
                _, tiles[url], digest = read_tile(url)
                if digest: sources[url] = digest
            image = tiles[url]
            value = decode(image.getpixel((x,y))) if image else None
            if value is not None:
                terrain_counts[layer] += 1
                return value
        raise ValueError(f'No DEM at {e}, {n}; no invented height.')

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
            if not all(abs(x) < a.half for x in polygon.bounds):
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
    a.output.write_text(json.dumps({'center':a.center,'half':a.half,'step':a.step,
        **({'chunkM':a.chunk} if a.chunk != 130 else {}),'terrain':terrain,
        'terrainCounts':terrain_counts,'heightCounts':height_counts,
        'buildings':buildings,'provenance':source},separators=(',',':'))+'\n')
    print(len(buildings),dict(height_counts),dict(terrain_counts),flush=True)


if __name__ == '__main__':
    main()
