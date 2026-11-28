"""Public terrain/vector samples plus a bounded, pre-renewal exterior interpretation."""
import json
import random
from pathlib import Path

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from prepare_towns import TOWNS, make

ROOT=Path(__file__).resolve().parents[1]
KEY='sakura-furusato-square'
LAYOUT='https://www.city.sakura.lg.jp/material/files/group/44/01_jissiyouryou.pdf'
TOWNS[KEY]=(140.201669,35.741339,'佐倉ふるさと広場',LAYOUT)

def triangles(poly):
    for part in getattr(poly,'geoms',[poly]):
        if part.geom_type=='Polygon' and part.area>.0001:
            for tri in constrained_delaunay_triangles(part).geoms:
                yield [[round(x,4),round(y,4)] for x,y in orient(tri,sign=1).exterior.coords[:-1]]

def build(d):
    # Identified against §2 fig. 1 and GSI imagery. The map includes roof
    # overhangs; the 198 m² in the city list is not a footprint control point.
    shapes=[Polygon(r[0],r[1:]) for r in d['buildings']]
    p=min(shapes,key=lambda p:p.centroid.distance(Point(88,-101)))
    if p.centroid.distance(Point(88,-101))>3 or not 225<p.area<270:
        raise ValueError('Saranka map outline no longer matches the reference')
    ring=list(p.exterior.coords)[:-1]
    if len(ring)!=4:raise ValueError('Review the Saranka shape before fitting the roof')
    d['saranka']={'ring':ring,'mapAreaM2':round(p.area,2),'listedWoodenFacilityM2':198.0}
    d.pop('buildings')
    # Select the main shore/river body, not small ponds or wetland islands.
    water=max((Polygon(r[0],r[1:]) for r in d.pop('water')),key=lambda a:a.area)
    if water.area<45_000 or water.contains(Point(0,0)):
        raise ValueError('Unexpected shore polygon near the windmill')
    d['shoreAreaM2']=round(water.area,2)
    d['water']=[t for y in range(-210,210,14) for x in range(-210,210,14)
                for t in triangles(box(x,y,x+14,y+14).intersection(water))]
    roads=[]
    for rank,line in d['roads']:
        clipped=LineString(line).intersection(box(-205,-205,205,205)).difference(water.buffer(4))
        for part in getattr(clipped,'geoms',[clipped]):
            if part.geom_type=='LineString' and part.length>6:
                roads.append([rank,[[round(x,3),round(y,3)] for x,y in part.coords]])
    d['roads']=roads
    # Keep ordinary indexed DEM cells; only split crossing triangles on the real shoreline.
    land=[];edges=[]
    n=(d['halfM']*2)//d['stepM']+1;h=d['halfM'];s=d['stepM']
    def xy(i):return (i%n*s-h,i//n*s-h)
    for j in range(n-1):
        for i in range(n-1):
            k=j*n+i
            for f in [(k,k+1,k+n+1),(k,k+n+1,k+n)]:
                poly=Polygon([xy(v) for v in f])
                if not water.intersects(poly):
                    land.append(f)
                elif not water.covers(poly):
                    edges.extend(triangles(poly.difference(water)))
    remap={}
    for f in land:
        for i in f:remap.setdefault(i,len(remap))
    d['landSampleIndices']=list(remap)
    d['landFaces']=[[remap[i] for i in f] for f in land]
    d['landEdge']=edges
    d['interpretation']={
      'frontRoute':[[-47.15,65.93],[-34.56,48.98],[-21.49,17.03],[-11.8,9.77],[10.47,8.8],[24.02,-11.05],[34.67,-41.07],[57.43,-61.4],[87.45,-79.8]],
      'displayBed':[[3.69,-27.03],[17.24,-14.92],[39.03,-48.81],[73.41,-74.48],[63.24,-110.3],[73.41,-142.74],[27.41,-159.2]],
      'shoreZ':1.49,
      'historicalLayout':'2025-01 municipal plan, compared with public aerial imagery; not an as-built survey or live status',
    }
    # Present the verified locations; vegetation density, colour and shape are authored.
    rng=random.Random(113)
    roads_mask=unary_union([LineString(line).buffer(4.8 if rank>=2 else 2.9) for rank,line in roads])
    path_mask=LineString(d['interpretation']['frontRoute']).buffer(2.4)
    display=Polygon(d['interpretation']['displayBed']).buffer(-1.0)
    d['furrows']=[]
    for x in range(0,96,2):
        slope=LineString([(x+50,-172),(x,0)]).intersection(display)
        for part in getattr(slope,'geoms',[slope]):
            if part.geom_type=='LineString' and part.length>4:
                d['furrows'].append([[round(e,2),round(n,2)] for e,n in part.coords])
    scatter=[]
    # Stop before the 70 m fade belt. Do not place plants on routes or water.
    for i in range(950):
        e,n=rng.uniform(-142,140),rng.uniform(-133,140)
        p=Point(e,n)
        if 2<water.distance(p)<13 and not roads_mask.covers(p) and not path_mask.covers(p):
            scatter.append([round(e,3),round(n,3),i%2,round(rng.uniform(.58,1.5),3),round(rng.uniform(0,6.283185),4)])
    # Sample a winding public shore instead of a uniform grid if broad scattering is sparse.
    coords=[(-142,141),(-125,131),(-89,111),(-41,89),(24,43),(65,-16),(101,-61)]
    edge=LineString(coords)
    for i in range(960):
        q=edge.interpolate((i+rng.random())/960,normalized=True)
        e,n=q.x+rng.uniform(-10,10),q.y+rng.uniform(-11,11)
        p=Point(e,n)
        if 1.75<water.distance(p)<15 and not roads_mask.covers(p) and not path_mask.covers(p):
            scatter.append([round(e,3),round(n,3),i%2,round(rng.uniform(.52,1.45),3),round(rng.uniform(0,6.283185),4)])
    if len(scatter)<140:raise ValueError(f'Not enough shoreline scatter points: {len(scatter)}')
    d['shorePlants']=scatter
    d['source'].update({'aerialReference':'https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto',
       'exteriorPhoto':'https://www.city.sakura.lg.jp/soshiki/sakuranomiryoku/330/roketi/5590.html',
       'renewalStatus':'https://www.city.sakura.lg.jp/tourism/3/17052.html',
       'terms':'https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html'})
    return d

if __name__=='__main__':
    cache=ROOT/'.source-cache/sakura'; cache.mkdir(parents=True,exist_ok=True)
    temp=cache/'full.json'
    make(KEY,temp,cache,half=210,step=5,min_buildings=1)
    data=build(json.loads(temp.read_text()))
    (ROOT/'blender/sakura/furusato-square.json').write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n')
    print('shore',data['shoreAreaM2'],'road sections',len(data['roads']),
          'land triangles',len(data['landFaces'])+len(data['landEdge']),'water tris',len(data['water']))
