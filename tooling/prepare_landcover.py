"""Create a compact ESA land-cover class grid aligned to an existing .blend input."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ALLOWED = frozenset((0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100))
S3 = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map"
STEMS = ["ESA_WorldCover_10m_2021_v200_" + tile + "_Map.tif" for tile in ("N33E138", "N36E138")]

def prepare(terrain, tiles):
    x, y, heights = (terrain[k] for k in ("longitude", "latitude", "land_m"))
    assert len(x) > 2 and len(y) > 2 and len(heights)==len(y)
    dx, dy = (x[-1]-x[0])/(len(x)-1), (y[-1]-y[0])/(len(y)-1)
    bounds = (x[0]-dx/2,y[0]-dy/2,x[-1]+dx/2,y[-1]+dy/2)
    # Mosaic before mode downsampling so tile edges get the same treatment as interiors.
    with TemporaryDirectory() as tmp:
        src = Path(tmp)/"tiles.vrt"
        out = Path(tmp)/"classes.xyz"
        subprocess.run(["gdalbuildvrt", "-q", str(src), *map(str, tiles)],check=True)
        subprocess.run(["gdalwarp", "-q", "-of","XYZ","-te",*map(str,bounds),"-ts",
                        str(len(x)),str(len(y)),"-ovr","NONE","-r","mode","-srcnodata","0","-dstnodata","0",
                        str(src),str(out)],check=True)
        xyz = [tuple(map(float,line.split())) for line in out.read_text().splitlines()]
    assert len(xyz)==len(x)*len(y), "GDAL grid dimensions do not match"
    values, counts = [[0]*len(x) for _ in y], Counter()
    for k,(lon,lat,sample) in enumerate(xyz):
        j, i = len(y)-1-k//len(x), k%len(x)
        assert abs(lon-x[i])<1e-8 and abs(lat-y[j])<1e-8 and sample in ALLOWED
        if heights[j][i] is not None:
            values[j][i]=int(sample)
            counts[int(sample)]+=1
    assert sum(counts.values()) == sum(v is not None for row in heights for v in row)
    if counts[0]>sum(counts.values())*.05:
        raise RuntimeError("Land cover missing for more than 5% of valid terrain pixels")
    return {
        "classes":values,
        "counts":dict(sorted(counts.items())),
        "source":{
            "title":"ESA WorldCover 10 m 2021 v200",
            "attribution":"© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium",
            "doi":"https://doi.org/10.5281/zenodo.7254221",
            "license":"https://creativecommons.org/licenses/by/4.0/",
            "method":"Categorical mode resampling to terrain grid; classes retained only where N03 terrain exists",
            "tiles":{stem:{"url":f"{S3}/{stem}","sha256":sha256(p.read_bytes()).hexdigest()} for stem,p in zip(STEMS,tiles)},
        },
    }

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terrain",type=Path)
    parser.add_argument("southern_tile",type=Path)
    parser.add_argument("northern_tile",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    result=prepare(json.loads(a.terrain.read_text()),[a.southern_tile,a.northern_tile])
    a.output.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n")
    print(json.dumps(result["counts"]))
