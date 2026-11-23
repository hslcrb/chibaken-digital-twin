"""Build a reproducible, simplified Chiba study from MLIT and GSI."""
import argparse, hashlib, io, json, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen

from PIL import Image
import numpy as np
from osgeo import gdal, ogr, osr
from geo import meters, tile_pixel

ROOT=Path(__file__).resolve().parents[1]
N03='https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2025/N03-20250101_12_GML.zip'
DEM='https://cyberjapandata.gsi.go.jp/xyz/dem_png'
ZOOM=10
BOUNDS=(139.59,34.79,141.02,36.18)
NX,NY=260,310
XS=np.linspace(BOUNDS[0],BOUNDS[2],NX)
YS=np.linspace(BOUNDS[1],BOUNDS[3],NY)
ogr.UseExceptions()
gdal.UseExceptions()

def cached(url, file, allow_missing=False):
    if file.exists(): return file.read_bytes()
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent':'ChibaDigitalTwin/0.1 (static regional study)'}), timeout=20) as response:
                body=response.read()
            file.write_bytes(body)
            return body
        except HTTPError as e:
            if allow_missing and e.code==404: return None
            if attempt==2: raise
        except OSError:
            if attempt==2: raise
        time.sleep(0.5*(attempt+1))

def collect(cache):
    archive=cached(N03,cache/'N03-20250101_12_GML.zip')
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        source=json.loads(z.read('N03-20250101_12.geojson'))
    groups={}
    for f in source['features']:
        p=f['properties']; label=p['N03_004']; code=p['N03_007']
        if not code or not label: continue
        code='12100' if label=='千葉市' else code
        shape=ogr.CreateGeometryFromJson(json.dumps(f['geometry']))
        if shape is None: continue
        if not shape.IsValid(): shape=shape.Buffer(0)
        group=groups.setdefault(code, (label,ogr.Geometry(ogr.wkbMultiPolygon)))
        if shape.GetGeometryName()=='POLYGON': group[1].AddGeometry(shape)
        elif shape.GetGeometryName()=='MULTIPOLYGON':
            for part in shape: group[1].AddGeometry(part)
    assembled=[]
    ds=ogr.GetDriverByName('Memory').CreateDataSource('chiba')
    srs=osr.SpatialReference(); srs.ImportFromEPSG(4326)
    layer=ds.CreateLayer('all',srs,ogr.wkbMultiPolygon)
    for code,(name,parts) in sorted(groups.items()):
        merged=parts.UnionCascaded(); simplified=merged.SimplifyPreserveTopology(0.0003)
        if code!='12000':
            main=max(simplified, key=lambda geom:geom.GetArea()) if simplified.GetGeometryName()=='MULTIPOLYGON' else simplified
            p=main.PointOnSurface()
            assembled.append({'code':code,'name':name,'lon':p.GetX(),'lat':p.GetY(),
                              'geometry':json.loads(simplified.ExportToJson())})
        ft=ogr.Feature(layer.GetLayerDefn()); ft.SetGeometry(ogr.ForceToMultiPolygon(merged)); layer.CreateFeature(ft)
    assert len(assembled)==54, len(assembled)
    raster=gdal.GetDriverByName('MEM').Create('',NX,NY,1,gdal.GDT_Byte)
    dx=XS[1]-XS[0]; dy=YS[1]-YS[0]
    raster.SetGeoTransform((XS[0]-dx/2,dx,0,YS[-1]+dy/2,0,-dy))
    raster.SetProjection(srs.ExportToWkt()); gdal.RasterizeLayer(raster,[1],layer,burn_values=[1])
    mask=raster.ReadAsArray()[::-1].astype(bool)
    return assembled, mask, hashlib.sha256(archive).hexdigest()

def elevations(cache):
    xpos=np.array([tile_pixel(x,YS[0],ZOOM)[0] for x in XS])
    ypos=np.array([tile_pixel(XS[0],y,ZOOM)[1] for y in YS])
    tiles=[(int(x),int(y)) for x in np.unique(xpos//256) for y in np.unique(ypos//256)]
    def load(key):
        x,y=key
        data=cached(f'{DEM}/{ZOOM}/{x}/{y}.png',cache/f'dem-{ZOOM}-{x}-{y}.png',True)
        if not data: return key,None,None
        pix=np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).astype(np.int32)
        value=(pix[:,:,0]<<16)|(pix[:,:,1]<<8)|pix[:,:,2]
        num=np.where(value==0x800000,np.nan,np.where(value>0x800000,value-0x1000000,value)/100)
        return key,num,hashlib.sha256(data).hexdigest()
    output=np.full((NY,NX),np.nan)
    provenance={}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for (x,y),arr,sha in pool.map(load,tiles):
            provenance[f'{ZOOM}/{x}/{y}.png']=sha
            if arr is None: continue
            ix=np.flatnonzero(xpos//256==x); iy=np.flatnonzero(ypos//256==y)
            output[np.ix_(iy,ix)]=arr[np.ix_(ypos[iy]%256,xpos[ix]%256)]
    return output,provenance

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--cache',type=Path,default=ROOT/'.source-cache'); options=ap.parse_args()
    options.cache.mkdir(parents=True,exist_ok=True)
    cities,mask,n03_sha=collect(options.cache)
    elev,tile_sha=elevations(options.cache)
    observed=mask & np.isfinite(elev)
    print('original measured land fraction',observed.sum()/mask.sum(), 'max', np.nanmax(elev[mask]))
    if observed.sum()<0.9*mask.sum(): raise RuntimeError('DEM coverage below 90%; never generate guessed whole-prefecture elevations')
    # Nearest measurement fills only coastline holes in the rendering grid.
    from scipy.ndimage import distance_transform_edt
    distance,indices=distance_transform_edt(~np.isfinite(elev),return_indices=True)
    approx=np.isfinite(elev)|(distance<=3)
    level=np.where(mask & approx,elev[tuple(indices)],np.nan)
    src={'municipalities':cities,'longitude':XS.tolist(),'latitude':YS.tolist(),
         'land_m':[[round(float(z),2) if np.isfinite(z) else None for z in row] for row in level],
         'stats':{'municipalities':len(cities),'grid':[NX,NY],'bounds':BOUNDS,'landSamples':int(mask.sum()),
                  'measuredSamples':int(observed.sum()),'filledSamples':int((mask & approx & ~observed).sum()),
                  'omittedSamples':int((mask & ~approx).sum()),'sampleMaxM':round(float(np.nanmax(level)),2),'tileCount':len(tile_sha),'verticalExaggeration':9},
         'provenance':{'N03':{'url':N03,'sha256':n03_sha,'edition':'2025-01-01'},'DEM':{'template':DEM+'/{z}/{x}/{y}.png','sha256':tile_sha}}}
    content=json.dumps(src,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    (ROOT/'blender'/'chiba-input.json').write_text(content,encoding='utf-8')
    (ROOT/'docs'/'data-provenance.json').write_text(json.dumps({'stats':src['stats'],'sources':src['provenance']},indent=2)+'\n')
    print(src['stats'])
if __name__=='__main__': main()
