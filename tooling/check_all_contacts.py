"""Profile foundation contact at each real DEM triangle breakpoint."""
from functools import partial
import json
import gzip
from pathlib import Path
import sys

from osm_dem_contact import triangle_edge_cuts, triangle_height, ground_contact_ring

for path_str in sys.argv[1:]:
    path = Path(path_str)
    d = json.load(gzip.open(path, 'rt')) if path.suffix == '.gz' else json.loads(path.read_text())
    half, step = d['half'], d['step']
    h = partial(triangle_height, d['terrain'], half, step)
    stats = dict(buildings=len(d['buildings']), edges=0, added=0, original_over_3cm=0, floating=0, candidate_max_error=0., original_max_gap=0., original_max_error=0.)
    worst = {}
    for b in d['buildings']:
        for p in b['parts']:
            for ring in p['rings']:
                patch=ground_contact_ring(ring,h,half,step)
                stats['edges']+=len(ring)
                stats['added']+=len(patch)-len(ring)
                for i,a in enumerate(ring):
                    n=ring[(i+1)%len(ring)]
                    da,db=h(*a),h(*n)
                    error=0.
                    for t in triangle_edge_cuts(a,n,half,step):
                        x=a[0]+t*(n[0]-a[0])
                        y=a[1]+t*(n[1]-a[1])
                        dz=da+t*(db-da)-h(x,y)
                        if dz-.35>stats['original_max_gap']:
                            stats['original_max_gap']=dz-.35
                            worst={'id':b['id'],'point': [x,y,h(x,y)], 'a':a, 'b':n, 't':t,'error':dz}
                        if dz>.35:stats['floating']+=1
                        error=max(error,abs(dz))
                    stats['original_max_error']=max(stats['original_max_error'],error)
                    if error>.03:stats['original_over_3cm']+=1
                    else:stats['candidate_max_error']=max(stats['candidate_max_error'],error)
                for i, (x,y,z) in enumerate(patch):
                    xx,yy,zz=patch[(i+1)%len(patch)]
                    e=abs((z+zz)/2-h((x+xx)/2,(y+yy)/2))
                    stats['candidate_max_error']=max(stats['candidate_max_error'],e)
    print(json.dumps(dict(file=str(path), actual=stats, worst=worst)))
