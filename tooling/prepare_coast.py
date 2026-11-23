"""Collect DEM5A tiles with DEM10B fallback, preserve measured cells only."""
import argparse, hashlib, io, json, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
from coast_math import grid_extent, validate
from geo import decode,tile_pixel
PATH=Path(__file__).resolve().parents[1]
ZOOM=14
TILE='https://cyberjapandata.gsi.go.jp/xyz'
RADIUS=720
N=121
LAYER=('dem5a_png','dem_png')
def get(layer,x,y,root,zoom):
    url=f'{TILE}/{layer}/{zoom}/{x}/{y}.png'
    path=root/(f'{layer}-{x}-{y}.png' if zoom==ZOOM else f'{layer}-{zoom}-{x}-{y}.png')
    for i in range(3):
        try:
            if not path.exists():
                with urllib.request.urlopen(url,timeout=28) as response:
                    path.write_bytes(response.read())
            raw=path.read_bytes()
            rgb=Image.open(io.BytesIO(raw)).convert('RGB')
            if rgb.size!=(256,256):raise ValueError(f'Bad tile size: {url}')
            return rgb,{'url':url,'hash':hashlib.sha256(raw).hexdigest()}
        except urllib.error.HTTPError as e:
            if e.code==404:return (None,{'url':url,'hash':None})
            if i==2:raise
        except OSError:
            if i==2:raise
        time.sleep(.75*(i+1))

def main(cache,only=None):
    cache.mkdir(parents=True,exist_ok=True)
    for site in json.loads((PATH/'tooling/coast_sites.json').read_text()):
        if only and site["id"] != only:continue
        n,zoom=site.get('gridN',N),site.get('tileZoom',ZOOM)
        lon,lat=grid_extent(site['longitude'],site['latitude'],RADIUS,n)
        ix=[tile_pixel(x,lat[0],zoom)[0] for x in lon]
        iy=[tile_pixel(lon[0],y,zoom)[1] for y in lat]
        keys=[(l,x,y) for l in LAYER for x in sorted({x//256 for x in ix}) for y in sorted({y//256 for y in iy})]
        with ThreadPoolExecutor(max_workers=8) as p:
            parts=dict(zip(keys,p.map(lambda k:get(*k,cache,zoom),keys),strict=True))
        cells=[];counts={l:0 for l in LAYER}
        for y in iy:
            row=[]
            for x in ix:
                value=None
                for l in LAYER:
                    pix,_=parts[(l,x//256,y//256)]
                    if pix is None:continue
                    z=decode(pix.getpixel((x%256,y%256)))
                    if z is not None:
                        value=round(z,2);counts[l]+=1;break
                row.append(value)
            cells.append(row)
        z0=validate(cells)
        asset={'id':site['id'],'site':site,'gridN':n,'radiusM':RADIUS,'groundAtTowerM':z0,'cells':cells,
              'provenance':{'tileZoom':zoom,'gridSpacingM':2*RADIUS/(n-1),'sampleCounts':counts,
                            'layers':LAYER,'tileRecords':[v[1] for v in parts.values()]}}
        (PATH/'blender/coast'/f"{site['id']}-terrain.json").write_text(json.dumps(asset,ensure_ascii=False,separators=(',',':'))+'\n')
        print(site['id'],z0,counts)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',required=True,type=Path);p.add_argument("--site");a=p.parse_args();main(a.cache,a.site)
