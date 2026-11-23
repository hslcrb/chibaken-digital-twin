"""Tateyama bay public waterfront study. Measured land lives in a separate mesh."""
from math import cos, exp, hypot, sin
from random import Random
from niemonjima import Batch, elevation, inside


def segments(path):
    return zip(path, path[1:])


def distance(x,y,paths):
    best=10000.
    for path in paths:
        for (a,b),(c,d) in segments(path):
            dx,dy=c-a,d-b
            t=max(0.,min(1.,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
            best=min(best,hypot(x-a-t*dx,y-b-t*dy))
    return best


def ground_color(model,x,y,alt):
    q=.5+.5*sin(x*.074+y*.061)*cos(y*.084-x*.041)
    sand=any(inside(x,y,ring) for ring in model['sand'])
    if sand:return (.50+.08*q,.39+.07*q,.23+.06*q)
    # Concrete aprons near shore, subdued mixed ground inland, no inferred vegetation survey.
    k=exp(-distance(x,y,[model['shore']])/65)*.75
    greens=(.16+.05*q,.218+.064*q,.153+.038*q)
    concrete=(.35+.06*q,.33+.063*q,.282+.06*q)
    return tuple(a+(b-a)*k for a,b in zip(greens,concrete))


def box_along(batch,p,q,half,lo,hi,bottom,top):
    dx,dy=q[0]-p[0],q[1]-p[1]; length=hypot(dx,dy)
    if length<.01:return
    nx,ny=-dy*half/length,dx*half/length
    def z(h,idx):return h[idx] if isinstance(h,tuple) else h
    v=[(x+k*nx,y+k*ny,z(h,j)) for h in (lo,hi)
       for j,k,(x,y) in ((0,-1,p),(1,-1,q),(1,1,q),(0,1,p))]
    batch.add(v,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],
              [bottom]*4+[top]*4)


def slab(batch,ring,low,high,wall,roof):
    if sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))<0:ring=ring[::-1]
    n=len(ring)
    points=[(*p,z) for z in (low,high) for p in ring]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    batch.add(points,f,[wall]*n+[roof]*n)


def flat(obj):
    for f in obj.data.polygons:
        f.use_smooth=False
    return obj


def build(model,make):
    sea=Batch();n=111;edge=1380
    v=[]; c=[]
    for j in range(n):
        y=-edge+2*edge*j/(n-1)
        for i in range(n):
            x=-edge+2*edge*i/(n-1)
            near=exp(-distance(x,y,[model['shore']])/122)
            streak=.5+.5*sin(.075*y+.019*x)*cos(.031*y-.013*x)
            v.append((x,y,-.53+.036*sin(.047*x+.12*y)+.016*sin(.09*x-.21*y)))
            c.append((.016+.022*near+.012*streak,.079+.099*near+.022*streak,.126+.111*near+.023*streak))
    f=[(k,k+1,k+1+n,k+n) for j in range(n-1) for k in range(j*n,j*n+n-1)]
    sea.add(v,f,c)
    water=sea.mesh('Sheltered bay surface · shore-color study',make,.34)
    water['scope']='Illustrative still water, not bathymetry or tidal simulation.'

    pier=Batch(); rail=Batch()
    for index,path in enumerate(model['pier']):
        w=4.8 if index==0 else 3.
        for p,q in segments(path):
            box_along(pier,p,q,w,.70,1.67,(.268,.266,.247),(.66,.601,.485))
            dx,dy=q[0]-p[0],q[1]-p[1]; length=hypot(dx,dy)
            nx,ny=-dy/length,dx/length
            for side in (-1,1):
                a,b=[(x+nx*side*(w-.21),y+ny*side*(w-.21)) for x,y in (p,q)]
                box_along(rail,a,b,.070,2.57,2.70,(.246,.262,.269),(.51,.56,.57))
                for i in range(1,max(2,int(length/7.4))):
                    t=i/max(2,int(length/7.4));x,y=(a[j]+(b[j]-a[j])*t for j in (0,1))
                    box_along(rail,(x-.10,y),(x+.10,y),.12,1.64,2.62,(.25,.27,.28),(.52,.57,.58))
            for i in range(1,max(2,int(length/14))):
                t=i/max(2,int(length/14));x,y=(p[j]+(q[j]-p[j])*t for j in (0,1))
                for lateral in (-.55,.55):
                    a=x+nx*w*lateral;b=y+ny*w*lateral
                    box_along(pier,(a-.57,b),(a+.57,b),.55,-.76,.70,(.164,.18,.175),(.40,.40,.37))
    deck=flat(pier.mesh('Tateyama Sunset Pier · deck alignment from GSI aerial',make,.81))
    deck['pier_trace_sections']=len(model['pier'])
    deck['official_road_to_tip_m']=model['provenance']['shoreStudy']['publishedRoadToTipM']
    deck['scope']='Public exterior silhouette. Vertical profile, width, columns and railings are approximate.'
    flat(rail.mesh('Public pier railings · exterior approximation',make,.43))

    breaks=Batch()
    for path in model['breakwaters']:
        for p,q in segments(path):
            box_along(breaks,p,q,1.6,-.49,.61,(.244,.248,.227),(.47,.455,.409))
    arm=flat(breaks.mesh('Three mapped outer harbor arms',make,.87));arm['mapped_arm_count']=len(model['breakwaters'])

    points=[]
    for p,q in segments(model['waterfront']):
        dx,dy=q[0]-p[0],q[1]-p[1]; length=hypot(dx,dy);n=max(1,round(length/5))
        points.extend((p[0]+dx*i/n,p[1]+dy*i/n) for i in range(n))
    points.append(model['waterfront'][-1])
    levels=[elevation(model,*p) or 1.2 for p in points]
    v=[]; c=[]
    for i,(x,y) in enumerate(points):
        a,b=points[max(i-1,0)],points[min(i+1,len(points)-1)]
        span=hypot(b[0]-a[0],b[1]-a[1])
        nx,ny=-(b[1]-a[1])/span,(b[0]-a[0])/span
        local=levels[max(i-1,0):i+2]
        z=max(levels[i],sum(local)/len(local))+.19
        v.extend([(x-k*nx,y-k*ny,z) for k in (-2.8,2.8)])
        c.extend([(.177,.185,.181),(.176,.183,.181)])
    path=make('Traced waterfront street · continuous elevation ribbon',v,
              [(i,i+1,i+3,i+2) for i in range(0,len(v)-2,2)],c,.91)
    path['scope']='Cartographic trace, not routable navigation.'

    town=Batch();rng=Random(5186);n=0
    roof_palette=[(.17,.18,.182),(.26,.252,.24),(.29,.305,.305),(.355,.34,.317),
                  (.255,.202,.176),(.225,.247,.263),(.368,.367,.341)]
    for ring in model['buildingMassing']:
        cx=sum(x for x,y in ring)/len(ring);cy=sum(y for x,y in ring)/len(ring)
        base=elevation(model,cx,cy)
        if base is None or any(inside(cx,cy,area) for area in model['sand']):continue
        area=abs(sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1])))*.5
        roof=roof_palette[rng.randrange(len(roof_palette))]
        tint=rng.uniform(.72,1.20)
        wall=(.40*tint,.375*tint,.341*tint)
        tall=rng.uniform(3.3,6.2)+(1.2 if area>128 else 0)
        # Schematic hipped caps share their eave loop with the walls.
        if sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))<0:
            ring=ring[::-1]
        m=len(ring)
        cap=[(cx+(x-cx)*.78,cy+(y-cy)*.78) for x,y in ring]
        v=[(x,y,z) for loop,z in ((ring,base-.27),(ring,base+tall),
                                   (cap,base+tall+rng.uniform(.33,1.13))) for x,y in loop]
        f=[tuple(range(m*2,m*3))]
        f.extend((j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i)
                 for j in range(2) for i in range(m))
        town.add(v,f,[wall]*m+[tuple((a+b)/2 for a,b in zip(wall,roof))]*m+[roof]*m)
        n+=1
    context=flat(town.mesh('GSI outline-derived town roofs · schematic elevations',make,.74))
    context['mapped_building_masses']=n
    context['scope']='Simplified map-derived hulls; no surveyed facade or roof heights.'

    station=Batch(); ring=model['visitorStation']
    levels=[elevation(model,*p) for p in ring]
    z=min(t for t in levels if t is not None)
    slab(station,ring,z-.3,z+4.7,(.46,.396,.321),(.73,.685,.582))
    cx=sum(x for x,y in ring)/len(ring);cy=sum(y for x,y in ring)/len(ring)
    slab(station,[(cx+(x-cx)*1.03,cy+(y-cy)*1.03) for x,y in ring],z+4.5,z+5.1,(.23,.227,.211),(.43,.421,.383))
    m=flat(station.mesh('Nagisa no Eki public visitor building · roof mass',make,.88))
    m['scope']='Map-traced footprint, approximated visible envelope only.'
