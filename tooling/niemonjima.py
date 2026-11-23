"""Niemonjima interpretive surfaces in local metre coordinates.

The measured elevation mesh is generated separately. These authored surfaces
provide a visual shore and publicly mapped harbor details, not survey data.
"""
from math import cos, exp, hypot, sin, tau
from random import Random

def inside(x, y, ring):
    hit = False
    for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]):
        if (b>y)!=(d>y) and x < (c-a)*(y-b)/(d-b)+a:
            hit = not hit
    return hit

def distance(x,y,ring):
    closest=1e9
    for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]):
        dx,dy=c-a,d-b
        denom=dx*dx+dy*dy
        if denom==0:continue
        t=max(0.,min(1.,((x-a)*dx+(y-b)*dy)/denom))
        closest=min(closest,hypot(x-a-t*dx,y-b-t*dy))
    return closest

def elevation(model,x,y):
    radius=model['radiusM']; step=model['provenance']['gridSpacingM']; n=model['gridN']
    i,j=(round((v+radius)/step) for v in (x,y))
    return model['cells'][j][i] if 0<=i<n and 0<=j<n else None

def ground_color(model,x,y,alt,slope):
    a=.5+.5*sin(x*.074+y*.062)*cos(x*.097-y*.043)
    grain=.5+.5*sin(x*.15+y*.19)*cos(y*.103-x*.14)
    coastal=exp(-max(alt,0)/8)*.76
    rock=max(coastal,min(.87,max(0,(slope-.23)*.77)))
    green=(.052+.070*a,.103+.10*a,.035+.04*a)
    stone=(.28+.086*grain,.236+.077*grain,.174+.067*grain)
    return tuple(c+(t-c)*rock for c,t in zip(green,stone))

class Batch:
    """One material per group; individual decor never requires one draw call."""
    def __init__(self):
        self.v=[]; self.f=[]; self.c=[]
    def add(self,v,f,c):
        i=len(self.v)
        self.v.extend(v); self.f.extend(tuple(i+j for j in face) for face in f); self.c.extend(c)
    def mesh(self,name,make,rough):
        return make(name,self.v,self.f,self.c,rough)

def reef(ring,batch,minor=False):
    # Preserve the digitized outline; relief within newly authored reefs is illustrative.
    rng=Random(len(ring)*189+int(abs(ring[0][0])))
    n=len(ring); v=[]; c=[]
    for layer,z0 in enumerate((-.61,.13,.46)):
        for i,(x,y) in enumerate(ring):
            z=z0+(rng.uniform(-.075,.12) if layer else 0)+(0 if minor else (.1+.12*sin(i*.8)) if layer==2 else 0)
            if layer==2:
                p,q=ring[i-1]; r,s=ring[(i+1)%n]
                x=x*.94+(p+r)*.03;y=y*.94+(q+s)*.03
            v.append((x,y,z))
            drift=.84+.16*sin(i*2.31)**2
            rgb=[(.155,.111,.073),(.228,.185,.124),(.344,.302,.227)][layer]
            c.append(tuple(t*drift for t in rgb))
    f=[tuple(range(2*n,3*n))]
    for j in range(2):
        f.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n))
    batch.add(v,f,c)

def add_ocean(model,make):
    # Shallow tint is only proximity to a traced shore. It is not sampled depth.
    sea=Batch(); n=105; edge=1520
    v=[];c=[]
    ring=model['island']; rings=[ring]+model['reefs']; arm=model['harborArms'][0]
    mainland=model['mainlandShore']
    for j in range(n):
        y=-edge+j*2*edge/(n-1)
        for i in range(n):
            x=-edge+i*2*edge/(n-1)
            d=min(distance(x,y,r) for r in rings)
            near=max(exp(-d/82),.75*exp(-distance(x,y,mainland)/112),.38*exp(-distance(x,y,arm)/60))
            t=.5+.5*sin(.036*x+.021*y)*cos(.029*y-.031*x)
            z=-.60+.092*sin(.07*x+.09*y)+.05*sin(.15*x-.11*y)
            v.append((x,y,z))
            c.append((.014+.024*near+.012*t,.080+.108*near+.012*t,.119+.106*near+.013*t))
    f=[(k,k+1,k+1+n,k+n) for j in range(n-1) for k in range(j*n,j*n+n-1)]
    sea.add(v,f,c); o=sea.mesh('Pacific surface · shore distance color',make,.31)
    o['scope']='Authored water surface; no bathymetry, swell forecast or tide data.'
    wash=Batch()
    # Small highlights facing the ocean, kept offshore and independent of measured land.
    for ring in rings:
        for i,((a,b),(x,y)) in enumerate(zip(ring,ring[1:]+ring[:1])):
            dx,dy=x-a,y-b; length=hypot(dx,dy)
            if length<5:continue
            nx,ny=-dy/length,dx/length
            if inside((x+a)*.5+nx,(y+b)*.5+ny,ring):nx,ny=-nx,-ny
            for band in (0,1):
                if band and sin(i*1.661)**2>.66:continue
                t0=.05+.16*sin(i*.55+band)**2;t1=min(.99,t0+.55+.29*cos(i+band*.4)**2)
                off=4.0+band*3.5+2.2*sin(i*.67+band)**2
                v=[];c=[]
                for t in (t0,(t0+t1)*.5,t1):
                    u,vv=a+dx*t+nx*off,b+dy*t+ny*off
                    w=.42+sin(i*.37+band*.78+t*4)**2
                    strength=(.09+.26*sin(i*.72+band)**2)*(.58**band)
                    v.extend([(u-w*nx,vv-w*ny,-.33),(u,vv,-.31),(u+w*nx,vv+w*ny,-.33)])
                    c.extend([(.04,.13,.17),tuple(g+(1-g)*strength for g in (.078,.24,.27)),(.04,.13,.17)])
                wash.add(v,[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7)],c)
    wash.mesh('Rock-edge wash · illustrative',make,.68)

def build(model,make):
    add_ocean(model,make)
    # The main island needs low ledges at the cartographic outline without adding heights to DEM.
    # A low rock cap below all measured elevations closes gaps between two shoreline sources.
    ring=model['island']; n=len(ring); cx=sum(p[0] for p in ring)/n;cy=sum(p[1] for p in ring)/n
    # GSI std map tracing coordinates may wind either way after conversion to north-positive.
    if sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))<0:ring=ring[::-1]
    v=[];c=[]
    for layer in range(4):
        for i,(x,y) in enumerate(ring):
            lean=(1.00,.997,.96,.91)[layer]
            z=(-.48,.012,.15,.26)[layer]
            z+=sin(i*1.13)*(.024 if layer<2 else .083)
            v.append((cx+(x-cx)*lean,cy+(y-cy)*lean,z))
            shade=.87+.16*sin(i*.832)**2
            c.append(tuple(k*shade for k in ((.17,.129,.102),(.26,.21,.145),(.35,.309,.228),(.29,.238,.17))[layer]))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]
    f.append(tuple(range(3*n,4*n)))
    shelf=Batch(); shelf.add(v,f,c)
    o=shelf.mesh('Niemonjima rock ledge · outline trace',make,.91);o['mapped_island_vertex_count']=n
    rocks=Batch()
    for ring in model['reefs']:reef(ring,rocks)
    o=rocks.mesh('Four selected offshore rocky shelves · map trace',make,.90);o['mapped_reef_count']=len(model['reefs'])
    arm=Batch()
    for path in model['harborArms']+[model['publicLanding']]:
        for (a,b),(x,y) in zip(path,path[1:]):
            length=hypot(x-a,y-b); dx,dy=x-a,y-b
            w=2.5 if path in model['harborArms'] else 1.6; nx,ny=-dy*w/length,dx*w/length
            z=1.12 if w>2 else .58
            v=[(p+k*nx,q+k*ny,h) for h in (-.51,z) for p,q,k in [(a,b,-1),(x,y,-1),(x,y,1),(a,b,1)]]
            arm.add(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],[(.23,.214,.185)]*4+[(.43,.408,.36)]*4)
    o=arm.mesh('Hamanabuto harbor arms and public landing · envelope',make,.83);o['mapped_arm_count']=len(model['harborArms'])
    rng=Random(851); canopy=Batch()
    for i in range(1060):
        island=i<610
        x=rng.uniform(-150,155) if island else rng.uniform(-620,-126)
        y=rng.uniform(-170,200) if island else rng.uniform(-200,560)
        alt=elevation(model,x,y)
        if alt is None or alt<(4.4 if island else 12):continue
        if not island and (abs(y-210)<35 and x>-490):continue
        if island and not inside(x,y,model['island']):continue
        if not island and alt<25 and rng.random()<.42:continue
        h=rng.uniform(2.3,5.1) if island else rng.uniform(2.7,5.7)
        for branch in range(3):
            rad=h*rng.uniform(.54,.78); ang=rng.uniform(0,tau); r=rad*rng.uniform(.2,.78)
            px,py=x+cos(ang)*r,y+sin(ang)*r; z=alt+h*(.7+.17*branch)
            n=7
            v=[(px-.15*rad,py+.17*rad,z+.72*rad)]
            v.extend((px+cos(m*tau/n)*rad,py+sin(m*tau/n)*rad,z+rng.uniform(-.25,.4)) for m in range(n))
            v.append((px,py,z-rad*.62))
            c0=(.051,.122+.046*rng.random(),.029)
            c=[tuple(q*1.25 for q in c0)]+[c0]*n+[tuple(q*.67 for q in c0)]
            f=[(0,1+m,1+(m+1)%n) for m in range(n)]+[(n+1,1+(m+1)%n,1+m) for m in range(n)]
            canopy.add(v,f,c)
    o=canopy.mesh('Illustrative island and headland canopy',make,.96)
    o['scope']='Canopy massing only; tree positions and species are not surveyed.'
