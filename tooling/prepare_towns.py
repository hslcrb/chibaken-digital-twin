"""Extract only public cartographic geometry and measured terrain for inland town studies.

Requires mapbox-vector-tile, Shapely and Pillow. Intermediate tiles remain in
.source-cache; publish derived geometry and attribution, not the original tiles.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from math import atan, asinh, cos, floor, pi, radians, sinh, tan
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import time
import io
import json
import sys
from PIL import Image
from mapbox_vector_tile import decode
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union

from geo import EARTH_RADIUS as R

TOWNS={
    'tako-town': (140.4678,35.7356,'多古町','https://www.town.tako.chiba.jp/'),
    'otaki-town': (140.24555556,35.285,'大多喜町','https://www.town.otaki.chiba.jp/soshiki/soumu/3/1/7/1/825.html'),
}
BASE='https://cyberjapandata.gsi.go.jp/xyz'
HALF=860
STEP=20
def web(lon,lat,z):
    n=2**z
    return (lon+180)/360*n,(1-asinh(tan(radians(lat)))/pi)/2*n
def lonlat(x,y,z):
    n=2**z
    return (360*x/n-180),atan(sinh(pi*(1-2*y/n)))*180/pi

def make(town,dest,cache,*,half=HALF,step=STEP,min_buildings=120):
    lon0,lat0,label,site=TOWNS[town]
    kx=R*pi/180*cos(radians(lat0));ky=R*pi/180
    def local(lon,lat):return ((lon-lon0)*kx,(lat-lat0)*ky)
    def geo(e,n):return lon0+e/kx,lat0+n/ky
    clip=box(-half,-half,half,half)
    layers=['experimental_bvmap','dem5a_png','dem_png']
    sources={}
    def fetch(layer,z,x,y):
        ext='pbf' if layer==layers[0] else 'png'
        url=f'{BASE}/{layer}/{z}/{x}/{y}.{ext}'
        path=cache/f'{layer}-{z}-{x}-{y}.{ext}'
        if not path.exists():
            for attempt in range(4):
                try:
                    with urlopen(url,timeout=14) as response: data=response.read()
                    path.write_bytes(data);break
                except HTTPError as error:
                    if error.code==404 or attempt==3:raise
                except (URLError,TimeoutError):
                    if attempt==3:raise
                time.sleep(.7+attempt)
        data=path.read_bytes();return (url,sha256(data).hexdigest(),data)
    requested=[]
    for layer,z in zip(layers,[16,15,14],strict=True):
        xl,ys=web(*geo(-half,-half),z);xr,yn=web(*geo(half,half),z)
        for x in range(floor(xl),floor(xr)+1):
            for y in range(floor(yn),floor(ys)+1):requested.append((layer,z,x,y))
    def optional(key):
        try:return fetch(*key)
        except Exception as error:
            if key[0]!=layers[1]:raise
            from urllib.error import HTTPError
            if not isinstance(error,HTTPError) or error.code!=404:raise
            return None
    with ThreadPoolExecutor(max_workers=6) as pool:
        results=dict(zip(requested,pool.map(optional,requested),strict=True))
    elevation={}; polygons={'building':[],'waterarea':[]}; roads=[]
    for (layer,z,x,y),result in results.items():
        if result is None:continue
        url,sha,raw=result;sources[url]=sha
        if layer!=layers[0]:
            elevation[layer,x,y]=Image.open(io.BytesIO(raw)).convert('RGB');continue
        vector=decode(raw,default_options={'y_coord_down':True})
        for name in ['building','waterarea','road']:
            tile=vector.get(name)
            if not tile:continue
            extent=tile['extent']
            tile_clip=clip.intersection(box(*local(*lonlat(x,y+1,z)),*local(*lonlat(x+1,y,z))))
            def xy(u,v):
                # Shapely may first supply tuples; scalar fallback is supported.
                return local(*lonlat(x+u/extent,y+v/extent,z))
            for feature in tile['features']:
                kind=feature['geometry']['type']
                if name=='road':
                    if 'rnkWidth' not in feature['properties'] or kind not in ('LineString','MultiLineString'):continue
                elif kind not in ('Polygon','MultiPolygon'):continue
                item=transform(xy,shape(feature['geometry']))
                if not item.is_valid:item=item.buffer(0)
                item=item.intersection(tile_clip)
                if item.is_empty:continue
                if name=='road':
                    for road in getattr(item,'geoms',[item]):
                        if road.geom_type=='LineString' and road.length>=6:
                            roads.append([int(feature['properties']['rnkWidth']),[[round(a,2),round(b,2)]for a,b in road.coords]])
                else:polygons[name].append(item)
    def tile_polygons(items,minimum):
        # Unite touching clipped parts across tile edges before counting footprints.
        merged=unary_union(items)
        return [
            [[(round(e,2),round(n,2)) for e,n in ring.coords[:-1]] for ring in [p.exterior,*p.interiors]]
            for p in getattr(merged,'geoms',[merged]) if p.geom_type=='Polygon' and p.area>=minimum
        ]
    def value(e,n):
        for layer,z in zip(layers[1:],[15,14],strict=True):
            tx,ty=web(*geo(e,n),z);i,j=floor(tx),floor(ty)
            image=elevation.get((layer,i,j))
            if image is None:continue
            r,g,b=image.getpixel((int((tx-i)*256),int((ty-j)*256)))
            h=r<<16|g<<8|b
            if h==0x800000:continue
            return (h-0x1000000 if h>0x800000 else h)/100
        raise ValueError(f'Unmeasured inland surface {town}: {e}, {n}')
    cells=[[value(e,n) for e in range(-half,half+1,step)] for n in range(-half,half+1,step)]
    buildings=tile_polygons(polygons['building'],12)
    if len(buildings)<min_buildings:raise ValueError(f'Insufficient mapped buildings in {town}')
    doc={'id':town,'name':label,'reference':[lon0,lat0],'halfM':half,'stepM':step,
         'source':{'authority':site,'map':'https://maps.gsi.go.jp/development/vt.html',
                   'elevation':'https://maps.gsi.go.jp/development/demtile.html','tiles':sources},
         'buildings':buildings,'roads':roads,'water':tile_polygons(polygons['waterarea'],20),'dem':cells}
    dest.write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
    print(town,'footprint components',len(buildings),'road segments',len(roads),'elevations',len(cells)**2,flush=True)

if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(parents=True,exist_ok=True)
    cache=Path(sys.argv[2]);cache.mkdir(parents=True,exist_ok=True)
    choices=sys.argv[3:] or list(TOWNS)
    for name in choices:make(name,folder/f'{name}.json',cache)
