"""Derive a small exterior-only footprint/DEM package from public GSI tiles."""
from pathlib import Path
import json

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, LineString, Point, box
from prepare_towns import TOWNS, make

ROOT = Path(__file__).resolve().parents[1]
KEY = 'funabashi-campus'
HALF, STEP = 260, 5
TOWNS[KEY] = (140.05912, 35.71895, '船橋・千葉日本大学第一',
             'https://www.city.funabashi.lg.jp/kodomo/keikaku/001/p048436_d/fil/R8kyouikuyourann.pdf')

def select(doc):
    # Centers are approximate visual matches to public GSI aerial imagery,
    # not parcel or survey control points. Fail rather than substitute a neighbor.
    candidates = [(Polygon(p[0], p[1:]), p) for p in doc['buildings']]
    specs = [('middle-high',(-79,-11),4000,6500),
             ('primary',(90,12),800,1600)]
    assets = []
    for identifier, center, minimum, maximum in specs:
        ranked = [(p.centroid.distance(Point(center)), p, rings)
                  for p,rings in candidates if minimum <= p.area <= maximum]
        distance, polygon, rings = min(ranked,key=lambda x:x[0])
        if distance > 20:
            raise ValueError(f'No verified school outline for {identifier} within 20 m')
        caps=constrained_delaunay_triangles(polygon).geoms
        if abs(sum(t.area for t in caps)-polygon.area)>.02:
            raise ValueError(f'Roof cap area mismatch for {identifier}')
        roof=[[[round(x,2),round(y,2)] for x,y in t.exterior.coords[:-1]] for t in caps]
        assets.append({'id':identifier,'rings':rings,'roofTriangles':roof,'areaM2':round(polygon.area),
                       'centroidM':[round(polygon.centroid.x,2),round(polygon.centroid.y,2)]})
    # Keep public road context on the surrounding sides, not internal circulation.
    zone=box(-225,-139,-138,144).union(box(-210,-139,204,-104)).union(box(164,-118,223,104))
    roads=[]
    for rank, coords in doc['roads']:
        clipped = LineString(coords).intersection(zone)
        for part in getattr(clipped,'geoms',[clipped]):
            if part.geom_type=='LineString' and part.length>5:
                roads.append([rank,[[round(x,2),round(y,2)] for x,y in part.coords]])
    if len(roads) < 5:
        raise ValueError('Insufficient cartographic approach roads')
    doc['buildings']=assets
    doc['roads']=roads
    doc.pop('water')
    doc['source']['aerial_reference']='https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto'
    doc['source']['terms']='https://www.gsi.go.jp/ENGLISH/page_e30286.html'
    result=ROOT/'blender/campus/funabashi-campus.json'
    result.parent.mkdir(parents=True,exist_ok=True)
    result.write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')

if __name__=='__main__':
    cache=ROOT/'.source-cache/campus';cache.mkdir(parents=True,exist_ok=True)
    raw=cache/'full.json'
    make(KEY,raw,cache,half=HALF,step=STEP)
    select(json.loads(raw.read_text()))
