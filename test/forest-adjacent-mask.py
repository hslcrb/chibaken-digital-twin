"""Verify every representative municipal root against the pinned map clearance."""
import gzip
import json
import sys
from pathlib import Path

from shapely import STRtree, make_valid, transform
from shapely.geometry import Point, Polygon, box, shape

repo = Path(__file__).resolve().parents[1]
local_tools = repo / 'tooling'
sys.path.insert(0, str(local_tools if local_tools.exists() else repo.parent / 'chiba-municipal-forests' / 'tooling'))
from prepare_osm_forest import projection, select_osm

pbf, dem, bounds, inventory = map(Path,sys.argv[1:5])
data=json.loads(gzip.decompress(dem.read_bytes()))
atlas=json.loads(bounds.read_bytes())
placements=json.loads(gzip.decompress(inventory.read_bytes()))['trees']
geo=make_valid(shape(next(m['geometry'] for m in atlas['municipalities'] if m['code']==sys.argv[5])))
local=projection(data['center'])
half=data['half']-450
city=transform(geo,local,interleaved=False).intersection(box(-half,-half,half,half))
wood,water,ways,_=select_osm(pbf,local,geo,city)
buildings=[Polygon(part['rings'][0],part['rings'][1:]) for row in data['buildings'] for part in row['parts']]
by_id={ident:polys for ident,_,polys,_ in wood}
source_masks=STRtree(water+ways+buildings)
for x,y,_,_,_,_,ident in placements:
    point=Point(x,y)
    assert any(poly.contains(point) and poly.boundary.distance(point)>=6 for poly in by_id[ident])
    assert not len(source_masks.query(point,predicate='dwithin',distance=6))
print(f'{len(placements)} woodland roots inside mapped boundaries and >=6 m from source-mask edges')
