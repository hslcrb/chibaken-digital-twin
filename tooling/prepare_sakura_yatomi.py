"""Prepare Yatomi valley geometry, retaining OSM feature IDs and GSI hashes."""
from collections import Counter
from functools import partial
import argparse
import gzip
from hashlib import sha256
import json
from math import cos, radians
from pathlib import Path
import subprocess
import sys

import osmium
from shapely.geometry import LineString, box, shape
from shapely import transform

from geo import EARTH_RADIUS
from osm_dem_contact import triangle_height

PROFILES = {
    'sakura-yatomi': ((140.2268, 35.65555), 900, 'Sakura south: Sakado–Yatomi upland and valley',
                     'https://www.city.sakura.lg.jp/material/files/group/61/Sakura_city_bunkazaichiikikeikaku202404.pdf'),
    'yachiyo-shinkawa': ((140.1128, 35.7305), 800, 'Yachiyo: Shinkawa river and Murakami–Kayada terrace edges',
                       'https://www.pref.chiba.lg.jp/kouen/toshikouen/guidemap/yachiyo.html'),
}
CENTER, HALF, _, _ = PROFILES['sakura-yatomi']
STEP = 10
ROOT = Path(__file__).resolve().parents[1]


def projector(center):
    lon, lat = center
    ky = EARTH_RADIUS * radians(1)
    kx = ky * cos(radians(lat))
    return lambda x, y: ((x-lon)*kx, (y-lat)*ky)


def select_footprints(data):
    geo_to_local = projector(CENTER)
    inside = box(-HALF+85, -HALF+85, HALF-85, HALF-85)
    out = []
    for item in data['features']:
        g = transform(shape(item['geometry']), geo_to_local, interleaved=False)
        if inside.covers(g):
            out.append(item)
    span=(HALF-85)
    north=EARTH_RADIUS*radians(1);east=north*cos(radians(CENTER[1]))
    bbox=[CENTER[0]-span/east,CENTER[1]-span/north,CENTER[0]+span/east,CENTER[1]+span/north]
    return {**data, 'bbox':bbox, 'features':out, 'counts':{'published':len(out)},
            'scope': ('Yatomi building polygons wholly at least 85 m from terrain edge' if CENTER==PROFILES['sakura-yatomi'][0] else 'Shinkawa building polygons wholly at least 85 m from terrain edge')}


def extract_lines(path, profile):
    geo_to_local = projector(CENTER)
    clip = box(-HALF+85, -HALF+85, HALF-85, HALF-85)
    widths = {'primary':7,'secondary':6,'tertiary':5,'residential':4,'unclassified':3.3,'service':2.5,'track':1.8}
    if profile=='yachiyo-shinkawa': widths.update({'footway':1.2,'path':1.2,'cycleway':2.3,'pedestrian':2.4})
    features = {}
    for o in osmium.FileProcessor(path).with_locations('flex_mem').with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)):
        highway = o.tags.get('highway')
        waterway = o.tags.get('waterway')
        if highway not in widths and waterway not in ('river', 'stream'):
            continue
        if o.tags.get('bridge','no') != 'no' or o.tags.get('tunnel','no') != 'no' or o.tags.get('covered','no') != 'no':
            continue
        try:
            layer = float(o.tags.get('layer','0'))
        except ValueError:
            continue
        if layer != 0 or any(not n.location.valid() for n in o.nodes):
            continue
        width = widths[highway] if highway in widths else (3.0 if waterway=='river' else 1.6)
        if len(o.nodes) < 2: continue
        line = LineString([geo_to_local(n.lon,n.lat) for n in o.nodes])
        if not line.intersects(clip): continue
        g = line.intersection(clip)
        def segments(x):
            if x.geom_type == 'LineString':
                yield x
            else:
                for part in getattr(x, 'geoms', ()):
                    yield from segments(part)
        coords = [[[round(x,3),round(y,3)] for x,y in part.coords]
                  for part in segments(g) if part.length > 4]
        if not coords: continue
        target = 'road' if highway in widths else 'waterway'
        features[o.id] = {'id':f'way/{o.id}', 'kind':target,
                          'widthM':width, 'sourceType':highway if target=='road' else waterway,
                          'name':o.tags.get('name',''),'lines':coords}
    return [features[k] for k in sorted(features)]


def compare(detail, city):
    # Rebase every fine vertex via true lon/lat into the old municipality's
    # central latitude and exact diagonal interpolation, not bilinear DEM.
    source_project = projector(city['center'])
    north_m = EARTH_RADIUS * radians(1)
    east_m = north_m*cos(radians(CENTER[1]))
    height = partial(triangle_height, city['terrain'], city['half'], city['step'])
    coarse, errors, highest, core = [], [], None, []
    for j, row in enumerate(detail['terrain']):
        out = []
        for i, actual in enumerate(row):
            x,y=i*STEP-HALF,j*STEP-HALF
            a,b=source_project(CENTER[0]+x/east_m,CENTER[1]+y/north_m)
            approx = height(a,b)
            out.append(round(approx, 5))
            e = actual - approx
            errors.append(abs(e))
            if max(abs(x),abs(y))<=HALF-85:
                core.append(abs(e))
            if highest is None or abs(e)>abs(highest['deltaM']):
                highest={'x':x,'y':y,'detail':actual,'coarse':round(approx,4),'deltaM':round(e,4)}
        coarse.append(out)
    errs=sorted(errors)
    summ={'points':len(errs),'meanAbsM':round(sum(errs)/len(errs),4),
          'p95AbsM':round(errs[int(len(errs)*.95)],4),'over2m':sum(x>2 for x in errs),
          'maxAbsM':round(errs[-1],4),'maxSample':highest,
          'coreMaxAbsM':round(max(core),4),'coreMeanAbsM':round(sum(core)/len(core),4)}
    return coarse, summ


def parse():
    p=argparse.ArgumentParser()
    p.add_argument('--profile',choices=PROFILES,default='sakura-yatomi')
    p.add_argument('--footprints',type=Path,required=True)
    p.add_argument('--osm',type=Path,required=True)
    p.add_argument('--city-dem',type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT/'blender/osm/sakura-yatomi.json')
    p.add_argument('--osm-output',type=Path,default=ROOT/'public/data/osm/sakura-yatomi-footprints.geojson.gz')
    p.add_argument('--line-output',type=Path,default=ROOT/'public/data/osm/sakura-yatomi-lines.geojson.gz')
    p.add_argument('--cache',type=Path,default=ROOT/'.source-cache/yatomi')
    return p.parse_args()


def main(a):
    global CENTER, HALF
    CENTER, HALF, site, source = PROFILES[a.profile]
    def write(path, doc):
        path.parent.mkdir(parents=True,exist_ok=True)
        data=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        path.write_bytes(gzip.compress(data, mtime=0) if path.suffix=='.gz' else data)
    def raw(path):
        data=path.read_bytes()
        return gzip.decompress(data) if path.suffix=='.gz' else data
    municipal_bytes=raw(a.footprints)
    municipal=json.loads(municipal_bytes)
    source_digest=sha256(a.osm.read_bytes()).hexdigest()
    if source_digest!=municipal['source']['sha256']:
        raise ValueError('OSM PBF must match the municipal footprint extract')
    snapshot=municipal['source']['timestamp']
    city=json.loads(raw(a.city_dem))
    if sha256(municipal_bytes).hexdigest()!=city['provenance']['footprintsSha256']:
        raise ValueError('DEM baseline must match the versioned municipal snapshot')
    footprints=select_footprints(municipal)
    extracted=a.output.with_suffix('.footprints.geojson')
    write(extracted,footprints)
    write(a.osm_output,footprints)
    subprocess.run([sys.executable,str(ROOT/'tooling/prepare_osm_scene.py'),str(extracted),str(a.output),
                    '--cache',str(a.cache),'--center',*map(str,CENTER),'--half',str(HALF),'--step',str(STEP),
                    '--chunk','400'],check=True)
    detail=json.loads(raw(a.output))
    lines=extract_lines(a.osm,a.profile)
    detail['lines']=lines
    north=EARTH_RADIUS*radians(1);east=north*cos(radians(CENTER[1]))
    write(a.line_output,{'type':'FeatureCollection','bbox':footprints['bbox'],
        'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0',
        'source':{'snapshot':snapshot,'pbfSha256':source_digest,
                  'catalog':'https://download.geofabrik.de/asia/japan/kanto.html'},
        'features':[{'type':'Feature','id':x['id'],
                     'properties':{k:x[k] for k in ('kind','sourceType','name')},
                     'geometry':{'type':'MultiLineString','coordinates':[[[
                         round(CENTER[0]+e/east,7),round(CENTER[1]+n/north,7)]
                         for e,n in seg] for seg in x['lines']]}} for x in lines]})
    detail['terrainBaseline'], detail['terrainBaselineStats']=compare(detail,city)
    detail['provenance']['scene']=site
    detail['provenance']['osmExtractSnapshot']=snapshot
    detail['provenance']['osmLinePbfSha256']=source_digest
    if a.profile=='yachiyo-shinkawa': detail['provenance']['landscapeSiteReference']=source
    if a.profile=='yachiyo-shinkawa': detail['provenance']['shinkawaWalkReference']='https://www.city.yachiyo.lg.jp/soshiki/46/4015.html'
    if a.profile=='sakura-yatomi': detail['provenance']['municipalLandscapePlan']=source
    write(a.output,detail)
    extracted.unlink()
    print(json.dumps({'buildings':len(footprints['features']),'lines':Counter(x['kind'] for x in lines),
                      'terrain':detail['terrainCounts'],'tiles':len(detail['provenance']['gsiTileSha256']),
                      'baseline':detail['terrainBaselineStats']}))


if __name__=='__main__':
    main(parse())
