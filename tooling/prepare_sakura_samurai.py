"""Select three public heritage envelopes and derive reproducible Blender input."""
import argparse
import json
import math
import random
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from prepare_sakura_castle import caps, rings, select
from prepare_towns import TOWNS, make

ROOT = Path(__file__).resolve().parents[1]
ID = 'sakura-samurai-street'
AUTHORITY = 'https://www.city.sakura.lg.jp/tourism/2/13039.html'
TOWNS[ID] = (140.22425, 35.71718, '佐倉武家屋敷', AUTHORITY)
FEATURES = (
    ('Takei', 12.835, -55.81, 115, 136, 76, 13.0, 2.45, 2.45),
    ('Tajima', 35.273, -55.84, 203, 229, 169, 30.3, 2.67, 3.75),
    ('Kawahara', 70.767, -57.01, 169, 194, 144, 72.6, 2.7, 3.94),
)

def publish(d):
    roofs = []
    around = []
    for name, x, y, low, high, area, gate, eave, rise in FEATURES:
        roof = select(d['buildings'], x, y, low, high)
        wall = orient(roof.buffer(-.63, join_style=2),sign=1)
        assert wall.geom_type == 'Polygon' and not wall.interiors
        around.append(roof)
        west, south, east, north = roof.bounds
        tessellation = [t
                        for j in range(math.floor(south*2), math.ceil(north*2))
                        for i in range(math.floor(west*2), math.ceil(east*2))
                        for t in caps(roof.intersection(box(i/2,j/2,(i+1)/2,(j+1)/2)))]
        assert abs(sum(Polygon(t).area for t in tessellation)-roof.area)<.013
        roofs.append({'id':name, 'centroid':[round(roof.centroid.x,3),round(roof.centroid.y,3)],
                      'areaM2':round(roof.area,2),'officialFloorAreaM2':area,
                      'ring':rings(roof)[0], 'wall':rings(wall)[0], 'floor':list(caps(wall)),
                      'roof':tessellation,'gateEastM':gate,'eaveM':eave,'riseM':rise})
    d.pop('buildings'); d.pop('water')
    d['houses'] = roofs
    zone = box(-127,-128,133,119)
    roads = []
    for rank, points in d['roads']:
        p = LineString(points).intersection(zone)
        for line in getattr(p,'geoms',[p]):
            if line.geom_type == 'LineString' and line.length>3:
                roads.append([rank,[[round(x,2),round(y,2)] for x,y in line.coords]])
    d['roads']=roads
    # Short runs follow the observed public-facing roadside; no fence or
    # shrub position is an individual survey observation.
    d['banks']=[[(3.3,-67.0),(10.05,-67.85)],[(15.8,-68.57),(27.6,-70.04)],
                [(33.0,-70.76),(49.9,-73.01)],[(62.2,-76.3),(69.77,-77.25)],
                [(75.1,-77.91),(85.3,-79.22)]]
    for h in roofs:
        x=h['gateEastM']
        h['gateNorthM']=round(-67-(x-3.3)*.126,2) if x<53 else round(-76.3-(x-62.2)*.125,2)
    rng=random.Random(28612)
    hedge=[]
    for endpoints in d['banks']:
        bank=LineString(endpoints)
        for i in range(int(bank.length/.82)):
            p=bank.interpolate((i+.55)*.82)
            hedge.append([round(p.x,3),round(p.y+rng.uniform(-.19,.19),3),0,round(rng.uniform(.72,1.10),3),round(rng.random()*6.28,3)])
    # Broad stand silhouettes around the three grounds only, inferred from
    # public imagery. Not an inventory and not a depiction of nearby homes.
    green=unary_union([Polygon(a) for a in [
        [(-37,-54),(-18,-67),(3,-65),(0,-47),(-8,-24),(12,-11),(11,9),(-43,13),(-58,-28)],
        [(5,-31),(28,-32),(43,-33),(49,-19),(38,1),(14,1)],
        [(57,-51),(96,-53),(101,-33),(87,-17),(66,-28)],
        [(79,-64),(91,-68),(99,-76),(95,-57),(82,-53)]
    ]]).difference(unary_union([a.buffer(4.5) for a in around]+[LineString(p).buffer(4) for _,p in roads]))
    for y in range(-77,16,6):
        for x in range(-59,102,6):
            xx,yy=x+rng.uniform(-1.6,1.6),y+rng.uniform(-1.6,1.6)
            if green.contains(Point(xx,yy)) and rng.random()>.19:
                hedge.append([round(xx,3),round(yy,3),1,round(rng.uniform(.61,1.20),3),round(rng.random()*6.28,3)])
    d['hedges']=hedge
    d['source'].update({
      'worksheet':'https://www.city.sakura.lg.jp/material/files/group/1/bukeyashiki_worksheet.pdf',
      'catalog':'https://www.city.sakura.lg.jp/soshiki/bunkaka/bunkazai/sakurabunkazai/genre/3413.html',
      'takei':'https://www.pref.chiba.lg.jp/kyouiku/bunkazai/bunkazai/q111-086.html',
      'tajimaRoofNotice':'https://www.city.sakura.lg.jp/soshiki/bunkaka/oshirase/23134.html',
      'aerial':'https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto',
      'terms':'https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html'})
    return d

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path, help='Existing prepare_towns output for this exact centre')
    args=parser.parse_args()
    cache=ROOT/'.source-cache/samurai'
    cache.mkdir(parents=True,exist_ok=True)
    source=args.raw or cache/'full.json'
    if args.raw is None:
        make(ID,source,cache,half=170,step=5,min_buildings=1)
    d=json.loads(source.read_text())
    assert d['reference']==list(TOWNS[ID][:2]) and (d['halfM'],d['stepM'])==(170,5)
    target=ROOT/'blender/sakura/samurai-street.json'
    target.write_text(json.dumps(publish(d),ensure_ascii=False,separators=(',',':'))+'\n')
