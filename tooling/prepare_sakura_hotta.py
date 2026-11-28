"""GSI measured terrain, independently placed named wing envelopes, and garden notes."""
import argparse
import json
import math
import random
from pathlib import Path

from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from prepare_sakura_castle import caps, rings, select
from prepare_towns import TOWNS, make

ROOT=Path(__file__).resolve().parents[1]
KEY='sakura-hotta-residence'
CITY='https://www.city.sakura.lg.jp/tourism/2/13040.html'
TOWNS[KEY]=(140.23588,35.71405,'旧堀田邸・さくら庭園',CITY)
ANGLE=16
def ro(p,degrees=ANGLE):return rotate(p,degrees,origin=(0,0))

def footprint(p):
    return [rings(orient(g,sign=1)) for g in getattr(p,'geoms',[p]) if g.geom_type=='Polygon' and g.area>.001]

def facets(p,target_size=.58):
    for g in getattr(p,'geoms',[p]):
        if g.geom_type!='Polygon' or g.area<=.001:continue
        west,south,east,north=g.bounds
        for i in range(math.floor(west/target_size),math.ceil(east/target_size)):
            for j in range(math.floor(south/target_size),math.ceil(north/target_size)):
                yield from caps(g.intersection(box(i*target_size,j*target_size,(i+1)*target_size,(j+1)*target_size)))

def publish(raw):
    whole=ro(select(raw.pop('buildings'),-2,-5,680,710))
    # Retain the measured outline; named partitions are authored
    # interpretations aligned to the public city diagram, not measured walls.
    masks=[
        ('Reception',unary_union([box(-3,-20,14,-8.87),box(.32,-8.87,4.17,-5.38)]),95.02,1,True,3.0,2.64),
        ('Study',box(-29,-17,-13.6,-6.01),36.36,1,True,2.66,1.82),
        ('Living',box(-26,-9,.5,12),109.07,2,False,3.06,2.66),
        ('Entrance',box(-60,-40,65,40),181.64,1,False,3.11,2.62),
    ]
    remaining=whole
    bands=[]
    for name,mask,official,stories,copper,eave,rise in masks:
        area=remaining.intersection(mask);remaining=remaining.difference(area)
        if area.is_empty:raise ValueError('GSI envelope or wing mask changed: '+name)
        bands.append((name,area,official,stories,copper,eave,rise))
    assert remaining.area<1e-7
    return raw,bands

def derive(raw):
    # This feature is a separate GSI polygon, east of the five-wing aggregate.
    bath=ro(select(raw['buildings'],24.4,-10.1,40,48))
    raw,wings=publish(raw)
    wings.append(('Bath',bath,23.14,1,False,2.59,1.72))
    raw['wings']=[]
    for n,p,official,stories,copper,eave,rise in wings:
        # Subdivided roof faces are used for fixed vertex attributes and
        # an independent copper lean-to profile, not a baked photograph.
        r=list(facets(p));assert abs(sum(Polygon(t).area for t in r)-p.area)<.03
        item={'id':n,'rings':footprint(p),'faces':r,'areaM2':round(p.area,3),
              'officialM2':official,'stories':stories,'copper':copper,'eaveM':eave,'riseM':rise}
        if n=='Living':
            upper=box(-12.1,-2.4,-3.0,4.09).intersection(p.buffer(-.51))
            assert upper.area>42
            item['upper']={'rings':footprint(upper),'faces':list(facets(upper))}
        raw['wings'].append(item)
    raw['alignedRotationDeg']=ANGLE
    raw.pop('water')
    zone=box(-142,-145,142,138)
    roads=[]
    for rank,pts in raw['roads']:
        a=LineString(pts).intersection(zone)
        for line in getattr(a,'geoms',[a]):
            if line.geom_type=='LineString' and line.length>5:
                roads.append([rank,[[round(x,2),round(y,2)] for x,y in line.coords]])
    raw['roads']=roads
    # Lawn, openings and wooded mass only. Seeded individual trees are not
    # named or claimed as an individual-tree geospatial inventory.
    lawn=Polygon([(-36,-26),(-22,-21),(-12,-23),(6,-22),(25,-19),(37,-25),
      (28,-49),(13,-53),(8,-73),(-13,-74),(-31,-60),(-41,-43)])
    masses=unary_union([Polygon(a) for a in [
      [(-36,-27),(-48,-14),(-68,-25),(-69,-56),(-45,-81),(-14,-108),(20,-105),(51,-86),
       (69,-59),(79,-43),(66,-23),(47,-16),(35,-23),(40,-48),(25,-68),(17,-79),(-17,-79),(-34,-58)],
      [(-33,12),(-50,10),(-62,18),(-51,27),(-28,28),(-24,20)],
      [(21,12),(35,13),(39,25),(31,36),(21,33),(17,26)]
    ]]).buffer(0).difference(lawn.buffer(1.9))
    masses=masses.difference(unary_union([ro(p,-ANGLE).buffer(7) for _,p,*_ in wings]+[LineString(r).buffer(4) for _,r in roads]))
    rng=random.Random(910903)
    grove=[]
    for y in range(-105,37,5):
        for x in range(-68,80,5):
            e,n=x+rng.uniform(-1.7,1.7),y+rng.uniform(-1.7,1.7)
            if masses.contains(Point(e,n)) and rng.random()<.71:
                grove.append([round(e,2),round(n,2),rng.choice([1,1,2]),round(rng.uniform(.61,1.32),3),round(rng.random()*math.tau,3)])
    # Representative silhouette forms around the photographed lawn view.
    grove.extend([[x,y,0,s,a] for x,y,s,a in [(-19,-22,1.25,.1),(-8,-20,.85,2.2),(13,-27,1.24,2.75),
       (22,-24,1.08,4.1),(27,-36,1.15,.8),(-16,-47,.78,1.73),(-31,-30,.93,3.96)]])
    raw['trees']=grove
    raw['lawn']=rings(orient(lawn,sign=1))[0]
    raw['landscapePaths']=[
       [(-39,-25),(-37,-35),(-27,-46),(-14,-47),(0,-42),(14,-33),(25,-28),(30,-22)],
       [(-12,-24),(-6,-29),(4,-31),(11,-30),(18,-24)],
    ]
    raw['source'].update({
      'garden':'https://www.city.sakura.lg.jp/soshiki/bunkaka/bunkazai/sisetsu/hotta/3708.html',
      'publicLayout':'https://www.city.sakura.lg.jp/material/files/group/61/kyuhottateiworksheetkaisetsu.pdf#page=3',
      'terms':'https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html',
      'aerialReference':'https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto',
      'culturalRecords':{
       'entrance':'https://kunishitei.bunka.go.jp/heritage/detail/102/00004043',
       'reception':'https://online.bunka.go.jp/heritages/detail/202959',
       'living':'https://online.bunka.go.jp/heritages/detail/196690',
       'study':'https://online.bunka.go.jp/heritages/detail/149231',
       'bath':'https://online.bunka.go.jp/heritages/detail/191873',
       'storehouse':'https://online.bunka.go.jp/heritages/detail/158575',
       'gatekeeper':'https://online.bunka.go.jp/heritages/detail/124844'}})
    return raw

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--raw',type=Path)
    opt=arg.parse_args()
    p=ROOT/'.source-cache/hotta';p.mkdir(parents=True,exist_ok=True)
    f=opt.raw or p/'full.json'
    if opt.raw is None:make(KEY,f,p,half=185,step=5,min_buildings=1)
    d=json.loads(f.read_text())
    assert d['reference']==list(TOWNS[KEY][:2]) and (d['halfM'],d['stepM'])==(185,5)
    x=derive(d)
    (ROOT/'blender/sakura/hotta-residence.json').write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
    print([(w['id'],w['areaM2']) for w in x['wings']],len(x['roads']),len(x['trees']))
