"""Extract municipal OSM woodland; place representative crowns on the SAME GSI triangles as the city buildings."""
import argparse
import collections
import gzip
import hashlib
import json
import math
import random
from pathlib import Path

import osmium
from shapely import STRtree, constrained_delaunay_triangles, make_valid, transform, union_all
from shapely.errors import GEOSException
from shapely.geometry import Point, Polygon, box, mapping, shape

EARTH_RADIUS = 6371008.8  # tooling/geo.py and prepare_osm_scene.py
OSM_ATTRIBUTION = '© OpenStreetMap contributors'
STEP_M = 42
CULL_TILE_M = 1600
TREE_MARGIN_M = 6.0
HEIGHT_MODEL = "displayed city GSI triangular interpolation (SW–NE diagonal)"


def compressed_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(
        (json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode(), mtime=0
    ))


def polygon_parts(geometry):
    if geometry.geom_type == 'Polygon':
        if geometry.area > 0:
            yield geometry
    elif hasattr(geometry, 'geoms'):
        for child in geometry.geoms:
            yield from polygon_parts(child)


def projection(center):
    longitude, latitude = center
    north_m = EARTH_RADIUS * math.radians(1)
    east_m = north_m * math.cos(math.radians(latitude))

    def local(x, y):
        return (x-longitude)*east_m, (y-latitude)*north_m

    return local


def drape(x, y, terrain, half, step):
    """Interpolate over exactly the ground triangle the web overview displays."""
    size = len(terrain)
    u, v = (x+half)/step, (y+half)/step
    if not (0 <= u <= size-1 and 0 <= v <= size-1):
        raise ValueError('tree outside measured grid')
    i, j = min(size-2, math.floor(u)), min(size-2, math.floor(v))
    a, b = u-i, v-j
    s, t, p, q = terrain[j][i], terrain[j][i+1], terrain[j+1][i], terrain[j+1][i+1]
    return s+(t-s)*a+(q-t)*b if a >= b else s+(q-p)*a+(p-s)*b


def way_margin(tags):
    if kind := tags.get('highway'):
        if kind in {'proposed', 'construction'}:
            return 0
        return {
            'motorway': 16, 'trunk': 14, 'primary': 10, 'secondary': 8,
            'tertiary': 6, 'residential': 5, 'unclassified': 4, 'living_street': 4,
            'service': 3, 'track': 3, 'pedestrian': 3,
        }.get(kind, 2)
    if railway := tags.get('railway'):
        return 9 if railway in {'rail', 'light_rail', 'narrow_gauge', 'tram'} else 0
    if river := tags.get('waterway'):
        return 10 if river == 'river' else 4 if river in {'stream', 'canal', 'ditch', 'drain'} else 0
    return 0


def select_osm(path, local, geographic, city):
    factory = osmium.geom.GeoJSONFactory()
    counts = collections.Counter()
    wood = []
    water = []
    corridors = []
    prepared = osmium.FileProcessor(path).with_locations().with_areas().with_filter(
        osmium.filter.EntityFilter(osmium.osm.AREA | osmium.osm.WAY)
    )
    x0,y0,x1,y1 = geographic.bounds
    for item in prepared:
        tags = item.tags
        try:
            if item.is_area():
                woody = tags.get('natural') == 'wood' or tags.get('landuse') == 'forest'
                watery = tags.get('natural') in {'water', 'wetland'} or tags.get('waterway') == 'riverbank' or tags.get('landuse') in {'reservoir', 'basin'}
                if not (woody or watery):
                    continue
                data = json.loads(factory.create_multipolygon(item))
                area = make_valid(shape(data))
                if not area.intersects(geographic):
                    continue
                original = area
                area = transform(area, local, interleaved=False).intersection(city)
                chunks = list(polygon_parts(area))
                if not chunks:
                    continue
                if watery:
                    water.extend(chunks)
                    counts['water_areas'] += 1
                if woody and not watery:
                    num = item.orig_id()
                    ident = f"{'way' if item.from_way() else 'relation'}/{num}"
                    leaf = tags.get('leaf_type','unknown')
                    wood.append((ident, original, chunks, leaf))
                    counts['wood_sources'] += 1
            else:
                margin = way_margin(tags)
                if not margin:
                    continue
                nodes = [(n.lon, n.lat) for n in item.nodes]
                if min(x for x,y in nodes)>x1 or max(x for x,y in nodes)<x0 or min(y for x,y in nodes)>y1 or max(y for x,y in nodes)<y0:
                    continue
                from shapely.geometry import LineString
                line = LineString([local(x,y) for x,y in nodes])
                c = line.buffer(margin).intersection(city)
                if not c.is_empty:
                    corridors.append(c)
                    counts['linear_masks'] += 1
        except (RuntimeError, ValueError, GEOSException):
            counts['invalid_inputs'] += 1
    return sorted(wood), water, corridors, counts


def mask_hit(index, point):
    return len(index.query(point, predicate='dwithin', distance=TREE_MARGIN_M)) != 0


def place(wood, city, mask, data, spacing):
    entries = [(poly, ident, leaf) for ident, _, geometries, leaf in wood for poly in geometries]
    woods = STRtree([row[0] for row in entries])
    clears = STRtree(mask)
    x0, y0, x1, y1 = city.bounds
    counted = collections.Counter()
    result = []
    for ix in range(math.floor(x0/spacing), math.ceil(x1/spacing)):
        for iy in range(math.floor(y0/spacing), math.ceil(y1/spacing)):
            # A fresh deterministic RNG per survey cell makes all unaffected
            # cells stable when a source polygon or road is edited.
            rng = random.Random((ix*73856093 ^ iy*19349663 ^ 497122) & 0xffffffff)
            x, y = round((ix+.12+rng.random()*.76)*spacing,2), round((iy+.12+rng.random()*.76)*spacing,2)
            p = Point(x,y)
            hits = sorted(idx for idx in woods.query(p,predicate='within')
                          if entries[idx][0].boundary.distance(p) >= TREE_MARGIN_M)
            if not hits:
                continue
            if mask_hit(clears, p):
                counted['blocked_roots'] += 1
                continue
            poly, ident, leaf = entries[hits[0]]
            kind = 1 if leaf == 'needleleaved' else 0 if leaf == 'broadleaved' else rng.choices((0,1,2), weights=(55,17,28))[0]
            scale = round(rng.uniform(.56,1.35),3)
            zrot = round(rng.uniform(0, math.tau),4)
            z = drape(x, y, data['terrain'], data['half'], data['step'])
            result.append([x,y,round(z,3),kind,scale,zrot,ident])
            counted[f'prototype_{kind}'] += 1
    counted['trees'] = len(result)
    counted['cull_tiles'] = len(set((math.floor(p[0]/CULL_TILE_M),math.floor(p[1]/CULL_TILE_M)) for p in result))
    return result, dict(counted)



def understory(woodland, masks, data):
    """Mask surveyed woodlands, then clip onto EACH triangle before draping."""
    masks_index = STRtree(masks)
    clip = woodland.difference(union_all([masks[i] for i in masks_index.query(woodland,predicate='intersects')]))
    parts = list(polygon_parts(clip))
    index = STRtree(parts)
    step, half = data['step'], data['half']
    rows = data['terrain']
    result = collections.defaultdict(list)
    for j in range(len(rows)-1):
        y = -half+j*step
        for i in range(len(rows)-1):
            x = -half+i*step
            cell = box(x,y,x+step,y+step)
            hits = index.query(cell,predicate='intersects')
            if not len(hits):
                continue
            patch = union_all([parts[k] for k in hits]).intersection(cell)
            corners = [(x,y),(x+step,y),(x+step,y+step),(x,y+step)]
            for a,b,c in [(0,1,2),(0,2,3)]:
                for piece in polygon_parts(patch.intersection(Polygon([corners[a],corners[b],corners[c]]))):
                    for tri in constrained_delaunay_triangles(piece).geoms:
                        if tri.area < .02:
                            continue
                        face = []
                        for px,py in list(tri.exterior.coords)[:-1]:
                            px,py = round(px,3),round(py,3)
                            face.append([px,py,round(drape(px,py,rows,half,step),3)])
                        if Polygon([(v[0],v[1]) for v in face]).area > .01:
                            result[(math.floor((x+step*.5)/CULL_TILE_M),math.floor((y+step*.5)/CULL_TILE_M))].append(face)
    return [[*key,result[key]] for key in sorted(result)], clip.area

def main():
    p = argparse.ArgumentParser()
    p.add_argument('regional_pbf', type=Path)
    p.add_argument('city_terrain', type=Path)
    p.add_argument('atlas_boundaries', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('woodlands_out', type=Path)
    p.add_argument('--municipality-code', default='12212')
    p.add_argument('--spacing-m',type=int,default=STEP_M)
    p.add_argument('--upstream-sha256', required=True)
    p.add_argument('--upstream-timestamp', required=True)
    a = p.parse_args()
    if not 28<=a.spacing_m<=120:
        p.error("spacing-m must be within 28–120 m")
    base_raw = a.city_terrain.read_bytes()
    if base_raw.startswith(bytes((0x1f,0x8b))):
        base_raw = gzip.decompress(base_raw)
    data = json.loads(base_raw)
    local = projection(data['center'])
    bounds_data = json.loads(a.atlas_boundaries.read_bytes())
    geographic = make_valid(shape(next(m['geometry'] for m in bounds_data['municipalities'] if m['code']==a.municipality_code)))
    half = data['half']-450  # Keep forest out of the runtime 450 m outer DEM feather.
    city = transform(geographic, local, interleaved=False).intersection(box(-half,-half,half,half))
    wood, water, corridors, counts = select_osm(a.regional_pbf, local, geographic, city)
    buildings = [Polygon(part['rings'][0],part['rings'][1:]) for row in data['buildings'] for part in row['parts']]
    trees, placed = place(wood, city, water+corridors+buildings, data, a.spacing_m)
    if not wood or not trees or not corridors:
        raise ValueError('incomplete woodland extract')
    woodland = union_all([p for _,_,x,_ in wood for p in x])
    ground, clipped_area = understory(woodland, water+corridors+buildings, data)
    coverage = woodland.area
    prov = {'extractSha256': hashlib.sha256(a.regional_pbf.read_bytes()).hexdigest(),
            'upstreamSha256': a.upstream_sha256, 'timestamp': a.upstream_timestamp,
            'upstream':'https://download.geofabrik.de/asia/japan/kanto.html',
            'clipBasis':f'Japan MLIT N03 2025 municipality code {a.municipality_code}; edge held back 450 m',
            'cityInputSha256': hashlib.sha256(base_raw).hexdigest(),
            'license':'ODbL-1.0', 'attribution':OSM_ATTRIBUTION}
    compressed_json(a.out, {'center':data['center'], 'ground':HEIGHT_MODEL,
           'prototypeBasis':'mapped leaf_type when available; deterministic visual variants for untagged wood; not a species survey',
           'spacingM':a.spacing_m,'tileM':CULL_TILE_M,'clearanceM':TREE_MARGIN_M,
           'schema':['east_m','north_m','gsi_interpolated_z_m','prototype','scale','bearing_rad','woodland_osm_id'],
           'provenance':prov,'coverageM2':round(coverage),
           'counts':dict(counts)|placed|{'building_mask_parts':len(buildings),
                    'understory_triangles':sum(len(g[2]) for g in ground), 'understory_tiles':len(ground)},
           'groundCoverageM2':round(clipped_area), 'understory':ground,
           'trees':trees})
    features = [{'type':'Feature','id':ident,'properties':{'leaf_type':leaf},'geometry':mapping(geom)}
                for ident,geom,_,leaf in wood]
    compressed_json(a.woodlands_out, {'type':'FeatureCollection','license':'ODbL-1.0',
                    'provenance':prov, 'features':features})
    print(dict(counts)|placed, 'covered m²',round(coverage),
          'understory triangles',sum(len(g[2]) for g in ground),flush=True)


if __name__ == '__main__':
    main()
