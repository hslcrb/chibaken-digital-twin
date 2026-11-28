"""Intersect mapped strips with the exact terrain planes before Blender export."""
import json
from math import ceil, floor
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep


def polygons(geometry):
    if geometry.geom_type == 'Polygon':
        if not geometry.is_empty:
            yield geometry
    else:
        for child in getattr(geometry, 'geoms', ()):
            yield from polygons(child)


def ribbon_faces(area, half, step):
    """Each output triangle is wholly on one existing DEM triangle plane."""
    if area.is_empty: return []
    x0,y0,x1,y1=area.bounds
    x0,y0=max(0,floor((x0+half)/step)),max(0,floor((y0+half)/step))
    cells=round(2*half/step)
    x1,y1=min(cells,ceil((x1+half)/step)),min(cells,ceil((y1+half)/step))
    P=prep(area)
    faces=[]
    for j in range(y0,y1):
        y=j*step-half
        for i in range(x0,x1):
            x=i*step-half
            for tri in (((x,y),(x+step,y),(x+step,y+step)),((x,y),(x+step,y+step),(x,y+step))):
                mask=Polygon(tri)
                if not P.intersects(mask): continue
                g=area.intersection(mask)
                if g.is_empty or g.area<1e-6: continue
                for poly in polygons(g):
                    if poly.area<1e-6: continue
                    for t in constrained_delaunay_triangles(poly).geoms:
                        if t.area>1e-6:
                            pts=list(t.exterior.coords)[:-1]
                            if not t.exterior.is_ccw:
                                pts=pts[::-1]
                            faces.append([[round(a,5),round(b,5)] for a,b in pts])
    return faces


def build(data):
    structures=unary_union([Polygon(p['rings'][0],p['rings'][1:])
                             for b in data['buildings'] for p in b['parts']])
    raw={k:unary_union([
            LineString(seg).buffer(v['widthM']/2, quad_segs=2, cap_style=2, join_style=1)
            for v in data['lines'] if v['kind']==k for seg in v['lines']
        ]) for k in ('road','waterway')}
    # Do not draw ground-level surface through mapped building footprints; no
    # invented bridge/mapped facility entrance. Let same-grade road win only
    # with existing surface union; the stream trace is not a hydraulic surface.
    clean={k:v.difference(structures) for k,v in raw.items()}
    clean['road']=clean['road'].difference(clean['waterway'])
    surfaces={k:ribbon_faces(v,data['half'],data['step']) for k,v in clean.items()}
    data['surfaces']=surfaces
    data['surfaceStats']={k:{'sourceAreaM2':round(raw[k].area,3),
            'drawnAreaM2':round(v.area,3),'meshTriangles':len(surfaces[k])}
        for k,v in clean.items()}
    return data


if __name__=='__main__':
    p=Path(sys.argv[1])
    data=build(json.loads(p.read_bytes()))
    p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps(data['surfaceStats']))
