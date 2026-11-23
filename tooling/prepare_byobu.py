"""Attach trace/control points in metres; preserve every original GSI DEM sample."""
import argparse,json
from hashlib import sha256
from math import atan,cos,pi,radians,sinh
from pathlib import Path
from coast_math import R

ROOT=Path(__file__).resolve().parents[1]
Z=15
ORIGIN=(29201,12898)
# x/y in a 3×3 z15 review mosaic, NW origin. These are not survey features.
SHORE=[(213,430),(235,430),(258,428),(284,427),(316,430),(352,430),(390,431),(421,431),
       (442,433),(453,451),(471,455),(485,456),(510,468),(535,481),(555,491),(577,495),
       (587,503),(603,513),(611,529),(617,548),(619,568),(624,582),(630,602),(627,620)]
# Rock exposure zone stops before the lower slope and marina buildings.
FACE=[(217,419),(246,418),(274,416),(305,417),(335,417),(355,417),(381,418),(404,417),
      (424,418),(444,419),(468,425),(489,434),(512,440),(536,445),(558,456),(579,468),(597,482)]
PATH=[(443,437),(455,434),(471,436),(487,441),(507,449),(526,458),(546,470),
      (568,480),(586,488),(600,500),(608,510)]
ARMS=[[(450,441),(439,475),(457,482)],[(569,505),(552,534),(566,542)],
      [(620,571),(598,575),(595,579)]]

def main(tile_dir):
    p=ROOT/'blender/coast/byobugaura-terrain.json'
    m=json.loads(p.read_text());s=m['site']
    def local(x,y):
        a,b=ORIGIN;k=256*(2**Z)
        lon=(a*256+x+.5)/k*360-180
        lat=atan(sinh(pi-(b*256+y+.5)/k*2*pi))*180/pi
        return [round(R*radians(lon-s['longitude'])*cos(radians(s['latitude'])),2),round(R*radians(lat-s['latitude']),2)]
    sources=[]
    for layer,stem,ext in [('std','std','png'),('seamlessphoto','ort','jpg')]:
        for x in range(29201,29204):
            for y in range(12898,12901):
                data=(tile_dir/f'{stem}-{x}-{y}.{ext}').read_bytes()
                sources.append({'url':f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{Z}/{x}/{y}.{ext}',
                                'sha256':sha256(data).hexdigest()})
    m['shoreline']=[local(*p) for p in SHORE]
    m['cliffLine']=[local(*p) for p in FACE]
    m['publicPath']=[local(*p) for p in PATH]
    m['groyneAxes']=[[local(*p) for p in path] for path in ARMS]
    m['provenance']['cliffStudy']={'sourceTiles':sources,'method':'Reference traces only; no raster pixels redistributed'}
    p.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n')

if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('tiles',type=Path);main(q.parse_args().tiles)
