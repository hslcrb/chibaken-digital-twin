"""Read native ESA WorldCover pixels for local terrain materials."""
import argparse, hashlib, json
from pathlib import Path
from osgeo import gdal
from coast_math import grid_extent
URL='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E138_Map.tif'
ROOT=Path(__file__).resolve().parents[1]
def main(path,only=None):
    gdal.UseExceptions()
    data=gdal.Open(str(path)); t=data.GetGeoTransform()
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    for f in sorted((ROOT/'blender/coast').glob('*-terrain.json')):
        if only and f.name != f"{only}-terrain.json":continue
        j=json.loads(f.read_text());site=j['site']
        xs,ys=grid_extent(site['longitude'],site['latitude'],j['radiusM'],j['gridN'])
        cols=[int((x-t[0])/t[1]) for x in xs]; rows=[int((y-t[3])/t[5]) for y in ys]
        if not(0<=min(cols)<=max(cols)<data.RasterXSize and 0<=min(rows)<=max(rows)<data.RasterYSize):
            raise ValueError('WorldCover tile does not contain site.')
        x0,y0=min(cols),min(rows)
        raster=data.GetRasterBand(1).ReadAsArray(x0,y0,max(cols)-x0+1,max(rows)-y0+1)
        j['cover']=[[int(raster[y-y0,x-x0]) if j['cells'][yi][xi] is not None else None for xi,x in enumerate(cols)] for yi,y in enumerate(rows)]
        j['provenance']['landCover']={'license':'CC BY 4.0','edition':'ESA WorldCover 2021 v200','url':URL,'sha256':sha}
        classes=sorted(set(v for row in j['cover'] for v in row if v is not None))
        print(f.name,classes);f.write_text(json.dumps(j,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tile',type=Path);p.add_argument("--site");a=p.parse_args();main(a.tile,a.site)
