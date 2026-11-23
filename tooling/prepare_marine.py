"""Crop and align official ETOPO + administrative coast polygons for the atlas."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from osgeo import gdal, ogr, osr
from marine import BATH_EXAGGERATION, grid_xy

BASE=Path(__file__).resolve().parents[1]
UL='https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/ETOPO_2022_v1_15s_N45E135_surface.tif'
N03='https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2025/N03-20250101_{}_GML.zip'
CODES=['08','12','13','14']
BOUNDS=(139.36,34.57,141.31,36.22)
NX,NY=230,224
CHECKS={
    'tokyo-bay-inner':(139.92,35.56),
    'uraga-channel':(139.79,35.23),
    'kujukuri-offshore':(140.70,35.37),
    'boso-southeast':(141.03,34.80),
}

def sha256(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def rasterize(cache, code, xs, ys):
    p=cache/f'n03-{code}.zip'
    with zipfile.ZipFile(p) as z:
        raw=z.read(f'N03-20250101_{code}.geojson')
    vsipath=f'/vsimem/n03-{code}.json'
    gdal.FileFromMemBuffer(vsipath,raw)
    src=ogr.Open(vsipath)
    lyr=src.GetLayer()
    lyr.SetSpatialFilterRect(*BOUNDS)
    r=gdal.GetDriverByName('MEM').Create('',len(xs),len(ys),1,gdal.GDT_Byte)
    dx=xs[1]-xs[0];dy=ys[1]-ys[0]
    r.SetGeoTransform((float(xs[0]-dx/2),float(dx),0.,float(ys[-1]+dy/2),0.,float(-dy)))
    sr=osr.SpatialReference();sr.ImportFromEPSG(4326);r.SetProjection(sr.ExportToWkt())
    gdal.RasterizeLayer(r,[1],lyr,burn_values=[1])
    src=None;gdal.Unlink(vsipath)
    return r.ReadAsArray()[::-1].astype(bool),sha256(p)

def main(cache):
    gdal.UseExceptions();ogr.UseExceptions()
    t=cache/'etopo.tif'
    raster=gdal.Open(str(t)); affine=raster.GetGeoTransform()
    band=raster.GetRasterBand(1); nodata=band.GetNoDataValue(); samples=band.ReadAsArray()
    xs=np.linspace(BOUNDS[0],BOUNDS[2],NX);ys=np.linspace(BOUNDS[1],BOUNDS[3],NY)
    cols=[grid_xy(affine,x,ys[0])[0] for x in xs]
    rows=[grid_xy(affine,xs[0],y)[1] for y in ys]
    if not (0 <= min(cols) <= max(cols) < raster.RasterXSize and
            0 <= min(rows) <= max(rows) < raster.RasterYSize):
        raise ValueError(f'ETOPO coverage {affine} does not contain requested extent {BOUNDS}')
    signed=samples[np.ix_(rows,cols)]
    masks={};_shas={}
    for code in CODES:
        masks[code],_shas[code]=rasterize(cache,code,xs,ys)
    land=np.logical_or.reduce(list(masks.values()))
    # Positive coastal source values are not made into guessed depths.
    water=~land & np.isfinite(signed) & (signed!=nodata) & (signed<0)
    context=land & ~masks['12']
    # Beyond the four selected administrative units (e.g. Saitama northwest),
    # positive ETOPO relief is context, not ocean. Maintain administratively
    # classified reclaimed land even if its source height is below sea level.
    context |= ~masks['12'] & (signed>=0)
    shore=distance_transform_edt(~land,sampling=((ys[1]-ys[0])*111.195,(xs[1]-xs[0])*90.524))
    water_gap,nearest_indices=distance_transform_edt(~water,sampling=((ys[1]-ys[0])*111.195,(xs[1]-xs[0])*90.524),return_indices=True)
    near_water=water_gap<2.5
    surface_idx=np.where(near_water | water,np.rint(signed[tuple(nearest_indices)]),0).astype(np.int32)
    surface_mask=water|near_water
    probes={}
    for name,(x,y) in CHECKS.items():
        i=int(np.argmin(abs(xs-x)));j=int(np.argmin(abs(ys-y)))
        if not water[j,i]: raise ValueError(f'{name}: expected wet source cell')
        probes[name]={'position':[float(xs[i]),float(ys[j])],'elevationM':round(float(signed[j,i]),1)}
    if not -55 < probes['tokyo-bay-inner']['elevationM'] < -2:
        raise ValueError('Inner Tokyo Bay reference point is inconsistent with known shallow basin.')
    if probes['boso-southeast']['elevationM'] > -250:
        raise ValueError('Offshore Boso reference point should be in deep water.')
    negative=np.rint(signed).astype(np.int32)
    south=~np.isfinite(signed)|(signed==nodata)
    if south.any():raise ValueError('ETOPO subset contains unexpected no-data.')
    bare={
      'source':{'elevation':UL,'doi':'https://doi.org/10.25921/fd45-gt74','geoTiffSha256':sha256(t),
                'coastlines':{c:{'url':N03.format(c),'sha256':_shas[c]} for c in CODES}},
      'stats':{'bounds':BOUNDS,'grid':[NX,NY],'wetCount':int(water.sum()),'contextCount':int(context.sum()),
               'wetMaxDepthM':int(abs(negative[water].min())),'nativeArcSeconds':15,
               'depthDisplayFactor':BATH_EXAGGERATION,'probes':probes},
      'lon':xs.tolist(),'lat':ys.tolist(),
      'water_m':[[int(negative[j,i]) if water[j,i] else None for i in range(NX)] for j in range(NY)],
      'surface_m':[[int(surface_idx[j,i]) if surface_mask[j,i] else None for i in range(NX)] for j in range(NY)],
      'context_m':[[max(0,int(negative[j,i])) if context[j,i] else None for i in range(NX)] for j in range(NY)],
      'shore_centi_km':[[int(round(shore[j,i]*100)) if surface_mask[j,i] else None for i in range(NX)] for j in range(NY)],
    }
    (BASE/'blender/chiba-marine.json').write_text(json.dumps(bare,separators=(',',':'))+'\n')
    (BASE/'docs/marine-provenance.json').write_text(json.dumps({'stats':bare['stats'],'source':bare['source']},indent=2)+'\n')
    print(json.dumps(bare['stats'],indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--cache',type=Path,required=True);main(ap.parse_args().cache)
