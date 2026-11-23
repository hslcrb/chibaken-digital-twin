"""Prepare public outdoor building surfaces for a small Chiba-centre Blender study."""
import argparse
from collections import Counter
from hashlib import sha256
import json

from pathlib import Path
import xml.etree.ElementTree as ET

NS={
 'b':'http://www.opengis.net/citygml/building/2.0',
 'c':'http://www.opengis.net/citygml/2.0',
 'g':'http://www.opengis.net/gml',
}
def local(tag):return tag.rsplit('}',1)[-1]
def nodes(element, path):return element.findall(path,NS)
def parse_ring(e):
    vals=list(map(float,(e.text or '').split()))
    if len(vals)%3:
        raise ValueError('Expected EPSG:6697 latitude, longitude, metre triplets')
    pts=[(round(lon,8),round(lat,8),round(z,3)) for lat,lon,z in zip(vals[::3],vals[1::3],vals[2::3],strict=True)]
    if len(pts)>1 and pts[0]==pts[-1]:pts.pop()
    return pts if len(set(pts))>=3 and all(139.9<lon<140.3 and 35.5<lat<35.8 and -100<z<400 for lon,lat,z in pts) else []

def read_face(poly):
    ring=poly.find('g:exterior/g:LinearRing/g:posList',NS)
    if ring is None:
        return None
    ext=parse_ring(ring)
    if not ext:return None
    holes=[arr for el in nodes(poly,'g:interior/g:LinearRing/g:posList') if (arr:=parse_ring(el))]
    return [ext,*holes]

def read_building(el):
    details=[]
    for part in nodes(el,'b:boundedBy/*'):
        role={'RoofSurface':'roof','GroundSurface':'ground','WallSurface':'wall',
              'ClosureSurface':'wall','OuterCeilingSurface':'roof','OuterFloorSurface':'ground'}.get(local(part.tag))
        if not role:continue
        details.extend((role,coords) for poly in nodes(part,'b:lod2MultiSurface/.//g:Polygon')
                       if (coords:=read_face(poly)))
    # Very small partial LoD2s are not solid enough for this atlas.
    if len(details)>=4 and any(role=='roof' for role,_ in details) and any(role=='wall' for role,_ in details):
        return 2,details
    faces=[]
    for poly in nodes(el,'b:lod1Solid/.//g:Polygon'):
        rings=read_face(poly)
        if not rings:continue
        zs=[p[2] for p in rings[0]]
        faces.append(('horizontal' if max(zs)-min(zs)<.01 else 'wall',rings))
    return 1,faces

def iterate(path):
    for _,el in ET.iterparse(path,events=('end',)):
        if el.tag==f'{{{NS["c"]}}}cityObjectMember':
            building=el.find('b:Building',NS)
            if building is not None:
                yield read_building(building)
            el.clear()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    out,stats,files=[],Counter(),{}
    for line in args.sources.read_text().splitlines():
        code,url=line.split('\t')
        if not code.isascii() or not code.isdigit() or len(code)!=8:raise ValueError(code)
        path=args.sources.parent/f'{code}.gml'
        n=0
        for lod,geometry in iterate(path):
            if not geometry:
                stats['skipped']+=1;continue
            out.append([lod,geometry]);stats[f'lod{lod}']+=1;stats['polygons']+=len(geometry);n+=1
        files[code]={'url':url,'sha256':sha256(path.read_bytes()).hexdigest(),'usableBuildings':n}
    args.out.write_text(json.dumps({
        'source':'© 千葉市, Project PLATEAU, Chiba municipality CityGML 2024 v4.1 (modified)',
        'files':files,'stats':stats,'reference':[140.10625,35.6125],
        'buildings':out,
    },ensure_ascii=False,separators=(',',':'))+'\n')
    print(stats)
if __name__=='__main__':main()
