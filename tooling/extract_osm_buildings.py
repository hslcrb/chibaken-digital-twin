"""Extract mapped building polygons; preserve holes and stable OSM IDs.

Inputs: regional OSM PBF (Geofabrik or equivalent), osmium 4, Shapely 2.
The output is an ODbL-derived database, independent from GSI terrain.
"""
import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import osmium
from shapely.geometry import MultiPolygon, Polygon, box, mapping, shape
from shapely import STRtree, make_valid, prepare


def parts(geometry):
    if geometry.geom_type == 'Polygon':
        yield geometry
    else:
        for child in getattr(geometry, 'geoms', ()):
            yield from parts(child)


def extract(source, bbox, boundary=None):
    west, south, east, north = bbox
    window = box(*bbox)
    if boundary is not None:
        prepare(boundary)
    factory = osmium.geom.GeoJSONFactory()
    counts = Counter()
    buildings = []
    for area in osmium.FileProcessor(source).with_locations().with_areas().with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)):
        if not area.is_area():
            continue
        building = area.tags.get('building')
        if not building or building in ('no', 'demolished', 'razed', 'destroyed'):
            continue
        # Test ring bounds, not first vertex: large ways may cross the window.
        match = False
        for ring in area.outer_rings():
            xs, ys = zip(*((node.lon, node.lat) for node in ring), strict=True)
            if min(xs) <= east and max(xs) >= west and min(ys) <= north and max(ys) >= south:
                match = True
                break
        if not match:
            continue
        ident = ('way/' if area.from_way() else 'relation/') + str(area.orig_id())
        try:
            geometry = shape(json.loads(factory.create_multipolygon(area)))
            if not geometry.is_valid:
                geometry = make_valid(geometry)
                counts['repaired'] += 1
            if not geometry.intersects(window):
                continue
            # Assign complete features by a stable point, rather than cutting
            # through the roof; neighbouring tiles can use half-open bounds.
            point = geometry.representative_point()
            if not (west <= point.x < east and south <= point.y < north):
                counts['outside_owned_window'] += 1
                continue
            if boundary is not None and not boundary.covers(point):
                counts['outside_municipality'] += 1
                continue
            polygons = list(parts(geometry))
            if not polygons:
                raise ValueError('not polygonal')
        except (ValueError, RuntimeError):
            counts['rejected_geometry'] += 1
            continue
        geom = MultiPolygon(polygons)
        fields = {k: area.tags[k] for k in ('building', 'height', 'building:levels', 'roof:shape')
                  if k in area.tags}
        buildings.append({'type': 'Feature', 'id': ident, 'properties': fields, 'geometry': mapping(geom)})
    # Relations own their actual multipolygon member outlines. Avoid a second
    # copy of a tagged way only when its geometry matches a relation outer.
    relations = [Polygon(p.exterior) for f in buildings if f['id'].startswith('relation/')
                 for p in parts(shape(f['geometry']))]
    tree = STRtree(relations)
    unique = []
    for f in sorted(buildings, key=lambda f: f['id']):
        if f['id'].startswith('way/'):
            g = shape(f['geometry'])
            if any(g.symmetric_difference(relations[i]).area <= g.area * 1e-7 for i in tree.query(g)):
                counts['duplicate_way'] += 1
                continue
        unique.append(f)
    counts['published'] = len(unique)
    return unique, counts


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--bbox', required=True, nargs=4, type=float, metavar=('W', 'S', 'E', 'N'))
    p.add_argument('--source-url', required=True)
    p.add_argument('--municipality', help='N03 municipality code in --atlas')
    p.add_argument('--atlas', type=Path, default=Path('blender/chiba-input.json'))
    p.add_argument('--upstream-sha256')
    p.add_argument('--upstream-timestamp')
    a = p.parse_args()
    with a.source.open('rb') as source:
        source_hash = sha256()
        for block in iter(lambda: source.read(65536), b''):
            source_hash.update(block)
    header = osmium.io.Reader(a.source).header()
    bound = None
    if a.municipality:
        item = next(m for m in json.loads(a.atlas.read_text())['municipalities'] if m['code'] == a.municipality)
        bound = shape(item['geometry'])
    result, counts = extract(a.source, a.bbox, bound)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({
        'type': 'FeatureCollection', 'bbox': a.bbox, 'features': result,
        'source': {'url': a.source_url, 'sha256': source_hash.hexdigest(),
                   'timestamp': a.upstream_timestamp or header.get('osmosis_replication_timestamp'),
                   **({'upstreamSha256': a.upstream_sha256} if a.upstream_sha256 else {}),
                   **({'municipality': a.municipality, 'clipBasis': 'N03-2025 representative point'} if a.municipality else {})},
        'license': 'ODbL-1.0', 'attribution': '© OpenStreetMap contributors',
        'counts': counts,
    }, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    print(dict(counts), flush=True)


if __name__ == '__main__':
    main()
