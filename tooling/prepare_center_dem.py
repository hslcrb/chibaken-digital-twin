"""Sample local GSI PNG elevation over the PLATEAU trial footprint."""
import hashlib, io,json, math, sys
from pathlib import Path
from urllib.request import urlopen
from PIL import Image

d=Path(sys.argv[1]);out=Path(sys.argv[2])
d.mkdir(exist_ok=True)
zoom=14
n=128
west,south,east,north=140.086,35.586,140.131,35.628
xs=[west+(east-west)*i/(n-1) for i in range(n)]
ys=[south+(north-south)*i/(n-1) for i in range(n)]
powers=(1 << zoom)*256
def pixel(lon,lat):
    return (int((lon+180)/360*powers),
            int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*powers))
pixels_x=[pixel(x,south)[0] for x in xs]
pixels_y=[pixel(west,y)[1] for y in ys]
cache={}; sources={}
for a in set(i//256 for i in pixels_x):
 for b in set(j//256 for j in pixels_y):
    url=f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{zoom}/{a}/{b}.png'
    p=d/f'{a}-{b}.png'
    if not p.exists():
        with urlopen(url,timeout=35) as response:p.write_bytes(response.read())
    content=p.read_bytes()
    cache[a,b]=Image.open(io.BytesIO(content)).convert('RGB')
    sources[url]=hashlib.sha256(content).hexdigest()
def sample(x,y):
    r,g,b=cache[x//256,y//256].getpixel((x%256,y%256))
    value=r*65536+g*256+b
    if value==0x800000:return None
    if value>0x800000:value-=0x1000000
    return value/100
dem=[[sample(x,y) for x in pixels_x] for y in pixels_y]
out.write_text(json.dumps({'lon':xs,'lat':ys,'dem':dem,'sources':sources},separators=(',',':'))+'\n')
print(len(sources),sum(v is not None for row in dem for v in row))
