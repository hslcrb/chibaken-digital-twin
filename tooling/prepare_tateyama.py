"""Convert visual vector traces in GSI z16 mosaic coordinates to local metres."""
import argparse
from hashlib import sha256
import json
from math import atan, cos, pi, radians, sinh
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label
from scipy.spatial import ConvexHull, QhullError

from coast_math import R

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = (58226, 25960)
ZOOM = 16
# Traced at the visual center of the pier deck in the GSI seamless aerial mosaic.
PIER = [[(474,231),(452,211),(286,91)],
        [(286,91),(315,32)], [(286,91),(259,138)]]
# Existing outer harbor arms, excluding the public pier.
BREAKWATERS = [[(330,395),(266,329),(161,360),(143,356)],
               [(148,496),(195,454)], [(409,265),(394,262),(384,265)]]
SHORE = [(149,503),(237,455),(329,401),(380,350),(347,312),(360,298),
         (374,309),(396,287),(412,303),(427,278),(410,267),
         (447,215),(470,219),(489,208),(517,151),(538,90),(561,27)]
# GSI standard map marks these portions as sandy; the opposite shore is paved.
SAND = [[(455,212),(470,220),(489,208),(517,151),(542,79),(561,27),
         (579,22),(557,89),(531,162),(515,205),(490,239)],
        [(149,501),(176,497),(206,484),(227,469),(244,460),(250,476),
         (225,490),(203,507),(161,510)]]
WATERFRONT = [(254,453),(306,409),(355,377),(393,366),(418,337),
              (449,286),(471,260),(511,224),(535,180),(556,129),(579,74)]
STATION = [(453,225),(478,240),(472,252),(442,237)]

def main(tiles):
    path=ROOT/'blender/coast/tateyama-terrain.json'
    data=json.loads(path.read_text())
    def local(point):
        x,y=point
        k=256*2**ZOOM
        lon=(ORIGIN[0]*256+x+.5)/k*360-180
        lat=atan(sinh(pi-(ORIGIN[1]*256+y+.5)/k*2*pi))*180/pi
        lon0, lat0=data['site']['longitude'],data['site']['latitude']
        return [round(R*radians(lon-lon0)*cos(radians(lat0)),2),
                round(R*radians(lat-lat0),2)]
    def convert(points):
        return list(map(local,points))
    sources=[]
    for layer,ext in [('std','png'),('seamlessphoto','jpg')]:
        for x in range(58226,58229):
            for y in range(25960,25962):
                raw=(tiles/f'{layer}-{x}-{y}.{ext}').read_bytes()
                sources.append(dict(url=f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{ZOOM}/{x}/{y}.{ext}',
                                    sha256=sha256(raw).hexdigest()))
    # The orange building-outline legend on the standard map separates roofs
    # from pale street backgrounds and text. Store simple hulls, never raster pixels.
    mosaic=Image.new('RGB',(768,512))
    for x in range(3):
        for y in range(2):
            with Image.open(tiles/f'std-{58226+x}-{25960+y}.png') as tile:
                mosaic.paste(tile.convert('RGB'),(256*x,256*y))
    r,g,b=np.asarray(mosaic).transpose(2,0,1).astype(np.int16)
    labels,_=label((r==255)&(g>=130)&(g<=191)&(b<158)&(g-b>=42),np.ones((3,3)))
    mass=[]
    for i,region in enumerate(find_objects(labels),1):
        if not region:continue
        y,x=region
        if x.start<390 or x.stop>=767 or y.start<20 or y.stop>=507:continue
        if not (4<=x.stop-x.start<=43 and 4<=y.stop-y.start<=43):continue
        yy,xx=np.nonzero(labels[region]==i)
        if not (13<=len(xx)<=200):continue
        pts=np.column_stack((xx+x.start,yy+y.start))
        try:h=ConvexHull(pts)
        except QhullError:continue
        if not (12<=h.volume<=440):continue
        cx,cy=pts.mean(axis=0)
        if 436<cx<487 and 220<cy<255:continue
        mass.append(convert(pts[h.vertices]))
    data.update(buildingMassing=mass)
    data.update(pier=list(map(convert,PIER)),breakwaters=list(map(convert,BREAKWATERS)),
                shore=convert(SHORE),sand=list(map(convert,SAND)),
                waterfront=convert(WATERFRONT),visitorStation=convert(STATION))
    data['provenance']['shoreStudy']={
        'sourceTiles':sources,
        'method':'Public pier alignment from seamlessphoto; shoreline and sand areas cross-checked against standard map. Public map roof-outline components simplified as hulls. No raster pixels redistributed.',
        'publishedRoadToTipM':500,
    }
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tiles',type=Path)
    main(parser.parse_args().tiles)
