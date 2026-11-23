"""Digitize public chart/orthophoto observations as geometry, never as texture pixels."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import atan,sinh,tau,pi,radians,cos
from pathlib import Path
from coast_math import R

ROOT=Path(__file__).resolve().parents[1]
URL='https://cyberjapandata.gsi.go.jp/xyz'
Z=14
ORIGIN=(14583,6459)
# Pixel coordinates in the 2×2 GSI standard-map review mosaic, NW origin.
# Follow the land/ocean contact, not the offshore breakwater or label outlines.
SHORE=[(398,211),(385,225),(374,237),(360,253),(346,265),(333,277),
       (328,290),(321,303),(310,316),(301,328),(293,340),(287,353),
       (284,363),(274,377),(263,389),(252,402),(243,416),(234,431),(225,447),(213,466)]
# Optical cues: landward sand edge and asphalt/promenade approximate alignment.
DRY=[(361,209),(347,229),(332,249),(309,269),(300,287),(289,306),
     (274,329),(263,350),(248,370),(232,394),(221,414),(210,437),(198,464)]
ROAD=[(350,210),(335,233),(322,253),(309,273),(296,293),(283,315),
      (270,336),(257,358),(243,379),(226,407),(215,426),(203,447),(194,465)]
# These arms are independently traced from the orthophoto; width/height approximate.
ARMS=[[(358,253),(388,273),(410,286),(433,272)],[(395,205),(420,195),(446,185),(451,216)]]

def main(root):
    p=ROOT/'blender/coast/katakai-terrain.json'
    model=json.loads(p.read_text())
    s=model['site']
    def local(x,y):
        a,b=ORIGIN
        k=256*(2**Z)
        lon=(a*256+x+.5)/k*360-180
        lat=atan(sinh(pi-(b*256+y+.5)/k*tau))*180/pi
        return [round(R*radians(lon-s['longitude'])*cos(radians(s['latitude'])),2),
                round(R*radians(lat-s['latitude']),2)]
    sites=[]
    for layer,stem,ext in [('std','std','png'),('seamlessphoto','ort','jpg')]:
        for x in [ORIGIN[0],ORIGIN[0]+1]:
            for y in [ORIGIN[1],ORIGIN[1]+1]:
                data=(root/f'{stem}-{x}-{y}.{ext}').read_bytes()
                sites.append({'url':f'{URL}/{layer}/{Z}/{x}/{y}.{ext}','sha256':sha256(data).hexdigest()})
    model['shoreline']=[local(*p) for p in SHORE]
    model['drySandEdge']=[local(*p) for p in DRY]
    model['roadCenter']=[local(*p) for p in ROAD]
    model['breakwaters']=[[local(*p) for p in path] for path in ARMS]
    model['provenance']['landSeaStudy']={'sourceTiles':sites,'method':'Manual visual digitization; no image pixels shipped'}
    p.write_text(json.dumps(model,ensure_ascii=False,separators=(',',':'))+'\n')

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('tiles',type=Path);main(p.parse_args().tiles)
