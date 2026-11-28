"""Derive the present Sakura castle-park topography from public GSI tile data."""
from base64 import b64encode
import json
from math import cos, radians, pi
from pathlib import Path
import random

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union
from shapely.prepared import prep

from prepare_towns import R,TOWNS,lonlat,make

ROOT=Path(__file__).resolve().parents[1]
KEY='sakura-castle-park'
H,S=410,5
CITY='https://www.city.sakura.lg.jp/soshiki/koenryokuchika/3/13/4609.html'
TOWNS[KEY]=(140.21725,35.7233,'佐倉城址公園',CITY)
MUSEUM='https://www.rekihaku.ac.jp/assets/upload/book/youran/youran_pdf_2026.pdf#page=7'

def caps(p):
    for g in getattr(p,'geoms',[p]):
        if g.geom_type=='Polygon' and g.area>.0001:
            for t in constrained_delaunay_triangles(g).geoms:
                yield [[round(x,4),round(y,4)] for x,y in orient(t,sign=1).exterior.coords[:-1]]

def select(raw,x,y,minimum,maximum):
    area=[Polygon(r[0],r[1:]) for r in raw]
    c=Point(x,y)
    p=min((p for p in area if minimum<p.area<maximum),key=lambda p:p.centroid.distance(c))
    if p.centroid.distance(c)>3:raise ValueError('Source footprint or water shape changed')
    return orient(p,sign=1)

def rings(p):
    return [list(r.coords)[:-1] for r in [p.exterior,*p.interiors]]

def local(x,y):
    # Aerial study raster: 3x3 GSI z17 tiles, origin (116586,51593).
    lon,lat=lonlat(116586+x/256,51593+y/256,17)
    lon0,lat0,*_=TOWNS[KEY]
    d=R*pi/180
    return [round((lon-lon0)*d*cos(radians(lat0)),2),round((lat-lat0)*d,2)]

def publish(d):
    m=select(d.pop('buildings'),169.29,130.54,13_500,14_100)
    mtri=list(caps(m));a=sum(Polygon(t).area for t in mtri)
    if abs(a-m.area)>.1:raise ValueError('Museum roof triangulation does not conserve area')
    # The plan shows a lower approach wing. The line and levels are
    # interpretive, while the plan projection and hole are kept identical.
    plane=LineString([(104,-11),(325,202)])
    parts=list(split(m,plane).geoms)
    roof_levels=[{'level':40.80 if (p.centroid.y-95)<.964*(p.centroid.x-214) else 43.60,
                  'caps':list(caps(p)),'rings':rings(orient(p,sign=1))} for p in parts]
    assert abs(sum(Polygon(t).area for p in roof_levels for t in p['caps'])-m.area)<.15
    d['museum']={'areaM2':round(m.area,2),'rings':rings(m),'caps':mtri,'roofLevels':roof_levels,
                 'officialBuildingAreaM2':18_435,'officialGrossM2':38_463}
    raw=d.pop('water')
    wetlands=[('Castle_moat_water',select(raw,-172.49,-129.41,12_750,13_100),4.05),
              ('Ubagai_surface_water',select(raw,218.14,-140.14,2_300,2_550),9.77)]
    wet=unary_union([p for _,p,_ in wetlands]);test_wet=prep(wet)
    d['water']=[]
    for name,p,z in wetlands:
        x0,y0,x1,y1=p.bounds
        triangles=[t for y in range(int(y0)-1,int(y1)+1,12) for x in range(int(x0)-1,int(x1)+1,12)
                   for t in caps(box(x,y,x+12,y+12).intersection(p))]
        datum=None
        if name=='Castle_moat_water':
            measured=[]
            for n in range(-340,91,45):
                vals=sorted(d['dem'][(yy+H)//S][(xx+H)//S]
                            for yy in range(n-25,n+26,S) for xx in range(-240,-55,S)
                            if p.contains(Point(xx,yy)))
                if vals:measured.append([n,vals[len(vals)//3]])
            datum=[]
            for n,measured_z in measured:
                if datum:
                    ny,nz=datum[-1];dy=(n-ny)*.018
                    measured_z=min(nz+dy,max(nz-dy,measured_z))
                datum.append([n,round(measured_z,2)])
        d['water'].append({'name':name,'areaM2':round(p.area,2),'rings':rings(p),'caps':triangles,'z':z,'profile':datum})
    n=(H*2)//S+1
    def xy(i):return i%n*S-H,i//n*S-H
    status=bytearray((2*(n-1)**2+7)//8);edges=[];tcount=0
    # Wet-cell holes use a compact exclusion mask. The untouched DEM triangles
    # are rebuilt directly from integer grid indices by Blender.
    for j in range(n-1):
        for i in range(n-1):
            k=j*n+i
            for side,f in enumerate(((k,k+1,k+n+1),(k,k+n+1,k+n))):
                tri=Polygon([xy(v) for v in f])
                if test_wet.intersects(tri):
                    bit=(j*(n-1)+i)*2+side
                    status[bit//8]|=1<<(bit%8)
                    if not test_wet.covers(tri):edges.extend(caps(tri.difference(wet)))
                else:tcount+=1
    d['wetTriangleMask']=b64encode(status).decode('ascii')
    d['landEdge']=edges;d['landTriangleCount']=tcount+len(edges)
    def dem(e,n):return d['dem'][round((n+H)/S)][round((e+H)/S)]
    d['transect']=[[e,n,dem(e,n)] for e,n in [(110,25),(140,40),(160,65)]]
    d['honmaruClearing']=[local(*p) for p in [(252,461),(283,462),(299,482),(285,522),(251,535),(227,513),(226,480)]]
    d['dryMoatEnvelope']=[local(*p) for p in [(463,302),(502,276),(580,355),(548,382)]]
    # Ground-following visible public roads. Nearby unknown buildings aren't
    # made up; model only the museum and the publicly visible paths.
    road_zone=box(-350,-345,340,295).difference(wet.buffer(3))
    d['roadCount']=0;roads=[]
    for rank,points in d['roads']:
        clipped=LineString(points).intersection(road_zone)
        for q in getattr(clipped,'geoms',[clipped]):
            if q.geom_type=='LineString' and q.length>7:
                roads.append([rank,[[round(e,2),round(n,2)] for e,n in q.coords]])
    d['roads']=roads;d['roadCount']=len(roads)
    d['paths']=[[local(*p) for p in a] for a in [
        [(663,346),(620,315),(580,286)], # museum approach, excludes stairs geometry
        [(554,374),(521,386),(475,372),(437,354),(392,393),(362,434),(326,452),(295,470)],
        [(287,516),(258,537),(223,527),(206,491),(219,455),(257,438),(292,452),(309,471)], # clearing circuit
        [(474,389),(508,435),(483,480),(440,499),(413,546),(455,597),(506,576),(568,542),(592,526)],
    ]]
    # Broad forest boundaries are interpreted from aerial canopy, not a tree
    # census. Paths, the dry moat, the clearing and actual building are excluded.
    forest=unary_union([Polygon([local(*p) for p in rr]).buffer(0) for rr in [
      [(180,360),(262,315),(364,302),(424,233),(481,92),(562,70),(663,165),(560,172),(480,216),(445,270),(465,310),
       (407,365),(370,422),(341,459),(333,493),(309,548),(350,576),(424,540),(465,491),(540,452),
       (581,465),(621,475),(640,555),(572,614),(535,672),(432,715),(363,661),(297,661),(229,592),(183,525),(169,472)],
      [(510,401),(592,374),(642,422),(686,432),(714,492),(726,536),(664,600),(617,558),(627,516),(568,474)],
    ]]).intersection(box(-319,-319,319,319))
    clearances=[wet.buffer(5),m.buffer(17),Polygon(d['honmaruClearing']).buffer(8),
                Polygon(d['dryMoatEnvelope']).buffer(13)]
    clearances.extend(LineString(p).buffer(4.5) for p in d['paths'])
    clearances.extend(LineString(p).buffer(4 if rank<2 else 6) for rank,p in roads)
    forest=prep(forest.difference(unary_union(clearances)))
    rng=random.Random(22158)
    groves=[]
    # Separate cell candidates avoid conical walls of overlapping plants; the
    # same coordinates survive whether draw batching is on or off.
    for n in range(-310,311,8):
        for e in range(-310,311,8):
            x,y=e+rng.uniform(-2.9,2.9),n+rng.uniform(-2.9,2.9)
            if not forest.contains(Point(x,y)):continue
            noise=.43+.23*cos(x*.07+y*.036)+.26*cos(x*.011-y*.083)
            if rng.random()>noise:continue
            kind=rng.choices([0,1,2],[.49,.28,.23])[0]
            groves.append([round(x,2),round(y,2),kind,round(rng.uniform(.62,1.26),3),round(rng.uniform(0,2*pi),4)])
    if len(groves)<350:raise ValueError('Wooded park reference is unexpectedly sparse')
    d['trees']=groves
    d['source'].update({'parkPlan':'https://www.city.sakura.lg.jp/material/files/group/44/sakurajyousi_sansakumap.pdf',
      'museum':MUSEUM,'aerialReference':'https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto',
      'terms':'https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html'})
    return d

if __name__=='__main__':
    cache=ROOT/'.source-cache/castle';cache.mkdir(parents=True,exist_ok=True)
    temp=cache/'full.json'
    make(KEY,temp,cache,half=H,step=S,min_buildings=1)
    out=publish(json.loads(temp.read_text()))
    target=ROOT/'blender/sakura/castle-park.json'
    target.write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False)+'\n')
    print('Castle park:',out['transect'],'roads',out['roadCount'],'land triangles',out['landTriangleCount'],'trees',len(out['trees']))
