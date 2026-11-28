"""Bake a soft outer-ring merge; keep measurements and geometry support untouched."""
from hashlib import sha256
from math import cos, hypot, pi
from pathlib import Path
import argparse
import gzip
import json

def smooth(t):
    t = min(max(t,0),1)
    return t*t*(3-2*t)

def edge(x, y, half, x_scale):
    # Distance in atlas metres to existing GLSL rounded footprint.
    corner=67.5
    a,b=(abs(x)-half)*x_scale+corner, abs(y)-half+corner
    return corner-hypot(max(a,0),max(b,0))-min(max(a,b),0)

def bake(detail, audit):
    half, step = detail['half'], detail['step']
    x_scale = cos(35.5*pi/180)/cos(detail['center'][1]*pi/180)
    regional = audit['samples']
    output=[]; stats={'changed':0,'primaryBlend':[],'visibleFeather':[],
                      'measuredRange':[1e6,-1e6],'maxAdjacentRiseM':0}
    for j, row in enumerate(detail['terrain']):
        out = []
        for i, z in enumerate(row):
            distance=edge(i*step-half,j*step-half,half,x_scale)
            assert not (abs(i*step-half)<=half-85 and abs(j*step-half)<=half-85) or distance>=75
            mix=smooth((distance-50)/25)
            base=regional[j][i]
            val=round(z if mix==1 else base+(z-base)*mix,6)
            out.append(val)
            stats['changed']+=abs(val-z)>1e-6
            alpha=smooth(distance/75)
            if .25<=alpha<=.75:stats['primaryBlend'].append(abs(val-base))
            if 0<alpha<1:stats['visibleFeather'].append(abs(val-base))
            if mix==1:
                stats['measuredRange'][0]=min(z,stats['measuredRange'][0])
                stats['measuredRange'][1]=max(z,stats['measuredRange'][1])
            if i>0:stats['maxAdjacentRiseM']=max(stats['maxAdjacentRiseM'],abs(out[i-1]-val))
            if j>0:stats['maxAdjacentRiseM']=max(stats['maxAdjacentRiseM'],abs(output[j-1][i]-val))
        output.append(out)
    for name in ('primaryBlend','visibleFeather'):
        seq=sorted(stats[name]); n=len(seq)
        stats[name]={'samples':n,'meanAbs':round(sum(seq)/n,4),
                     'p95Abs':round(seq[int(n*.95)],4),'maxAbs':round(seq[-1],4)}
    return output,stats

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('measured',type=Path)
    p.add_argument('regional_audit',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    measured=gzip.decompress(a.measured.read_bytes())
    data=json.loads(measured)
    audit=json.loads(a.regional_audit.read_bytes())
    if sha256(measured).hexdigest()!=audit['studyInputSha256']:
        raise ValueError('Regional audit was generated with different Yatomi source')
    data['displayTerrain'],stats=bake(data,audit)
    data['terrainTransition']={'regionalGlbSha256':audit['normalizedRegionalGlbSha256'],
                              'regionalMeshGeometrySha256':audit['geometrySha256'],
                              'measuredInputSha256':audit['studyInputSha256'],
                              'mode':'display-only outer-ring feather',
                              'regionalThroughM':50,'measuredFromM':75, 'metrics':stats}
    a.output.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps(stats,indent=2))
