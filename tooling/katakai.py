"""Katakai geometry in local E/N metres, separate from rendered landmark architecture."""
import math
from random import Random

def easting(trace, north):
    for (a,b),(c,d) in zip(trace,trace[1:]):
        if b>=north>=d:return a+(c-a)*(north-b)/(d-b)
    a,b=trace[0] if north>trace[0][1] else trace[-1]
    c,d=trace[1] if north>trace[0][1] else trace[-2]
    # Continue the visible beach away from the backed trace, not beyond the study grid.
    return a+(c-a)*(north-b)/(d-b)

def ground_color(model,x,y,alt):
    shore=easting(model['shoreline'],y)
    dry=easting(model['drySandEdge'],y)
    road=easting(model['roadCenter'],y)
    grain=.5+.5*math.sin(.137*x+.117*y)*math.cos(.203*x-.089*y)
    drift=.5+.5*math.sin(.032*x+.043*y)*math.cos(.054*x-.067*y)
    if x>=dry and y<245:
        # Moisture rolls off smoothly toward the upper beach; never quantize in bands.
        wet=math.exp(-max(0,shore-x)*.026)
        dune=min(1.,max(0.,(alt-2.9)/2))
        m=.88+.14*drift+.06*grain
        tan=(.47*m,.355*m,.218*m)
        wet_sand=(.20*m,.145*m,.092*m)
        g=(.18+.04*drift,.23+.05*drift,.09+.035*drift)
        return tuple((a+(b-a)*wet)*(1-dune*.55)+(dune*.55)*c for a,b,c in zip(tan,wet_sand,g))
    if abs(x-road)<9.0:return (.091+.035*grain,.096+.035*grain,.093+.03*grain)
    if y>245 and x>dry-25:
        return (.235+.075*drift,.230+.075*drift,.196+.075*drift)
    return (.110+.062*drift,.166+.084*drift,.092+.023*drift)

def build(model,color_mesh):
    shore=model['shoreline'];v=[];f=[];c=[]
    estuary_start=262
    add_foreshore(model,color_mesh)
    add_landscape(model,color_mesh)
    # Offshore runs SE; taper the wash before the sheltered harbor, separate from NOAA bathymetry.
    offsets=[-240,-190,-145,-110,-85,-65,-40,-22,-10,0,6,14,24,36,50,70,100,143,205,310,440,650,920,1420,2150]
    rows=215
    for j in range(rows):
        y0=-1330+j*2700/(rows-1)
        xe=easting(shore,min(650,y0))
        for i,o in enumerate(offsets):
            x=xe+o
            y=y0
            crest=math.sin(.081*x-.031*y)+.33*math.sin(.17*x+.091*y)+.17*math.sin(.41*x-.13*y)
            along=.5+.5*math.sin(.05*y+.029*x)*math.sin(.081*y+.11*x)
            near=math.exp(-max(o,0)/220) if y<estuary_start else .22
            v.append((x,y,-.38+crest*.16))
            c.append((.018+.053*near+.010*along,.088+.106*near+.025*along,.122+.095*near+.025*along))
        if j:
            k=(j-1)*len(offsets)
            f.extend((k+i,k+i+1,k+i+1+len(offsets),k+i+len(offsets)) for i in range(len(offsets)-1))
    item=color_mesh('Katakai Pacific surf water',v,f,c,.33)
    item['scope']='Decorative surface only; no tide or wave prediction'
    # Minimal underlay closes map-mask gaps behind the traced open-water study.
    v0=[(-2600,-2700,-.82),(5200,-2700,-.82),(5200,2700,-.82),(-2600,2700,-.82)]
    color_mesh('Harbor water underlay',v0,[(0,1,2,3)],[(.021,.095,.136)]*4,.46)
    v=[];f=[];c=[]
    for band in range(6):
        for j in range(405):
            y=-1150+j*3.85
            if y>estuary_start-13*band:break
            amp=.5+.5*math.sin(.064*y+band*.94)*math.cos(.045*y+band*.81)
            shape=2.9*math.sin(.024*y+band*.53)+1.7*math.sin(.071*y+band*.81)
            x=easting(shore,y)+(7.0,16,28,42,61,86)[band]+shape*(1+.28*band)
            width=(4.5+.41*band)*(amp**2)+.15
            fade=min(1.,(estuary_start-13*band-y)/78)*(.42 if band>=4 else .83)
            brightness=.08+fade*(.16+.66*amp)*(.48+.52*math.sin(y*.026+band)**2)
            base=(.066,.174,.193);white=(.94,.97,.91)
            k=len(v)
            v.extend([(x-width,y,.005),(x,y,.044),(x+width,y,.007)])
            c.extend(tuple(a+(b-a)*l for a,b in zip(base,white)) for l in [brightness*.17,brightness,brightness*.12])
            if j:
                f.extend([(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)])
    item=color_mesh('Broken crests and wash · interpretive',v,f,c,.7)
    item['shoreline_stations']=len(shore)
    rng=Random(97);v=[];f=[];c=[]
    # Irregular armor silhouette on the visible arm. Direction and turns are traced; blocks invented.
    for path in model['breakwaters']:
        for (x,y),(nx,ny) in zip(path,path[1:]):
            length=math.hypot(nx-x,ny-y);ux,uy=(nx-x)/length,(ny-y)/length
            for i in range(max(1,math.ceil(length/3.8))):
                for lane in (-1,0,1):
                    a=i*3.8+rng.uniform(-.65,.65);b=lane*1.85+rng.uniform(-.4,.4)
                    p=x+ux*a-uy*b;q=y+uy*a+ux*b
                    if p>1150 or q>720:continue
                    r=rng.uniform(1.2,2.25);g=rng.uniform(.27,.40);h=rng.uniform(.9,2.1)
                    k=len(v);angle=rng.uniform(0,math.tau)
                    v.extend([(p+r*math.cos(angle+m*math.tau/5),q+r*math.sin(angle+m*math.tau/5),.02) for m in range(5)])
                    v.extend([(p+.7*r*math.cos(angle+m*math.tau/5),q+.7*r*math.sin(angle+m*math.tau/5),h+rng.uniform(-.3,.3)) for m in range(5)])
                    f.extend(tuple(k+t for t in (m,(m+1)%5,5+(m+1)%5,5+m)) for m in range(5))
                    f.append(tuple(k+m for m in range(5,10)))
                    c.extend([(g*.78,g*.77,g*.69)]*5+[(g,g*.96,g*.87)]*5)
    item=color_mesh('Katakai traced breakwater · approximate armor',v,f,c,.88)
    item['reference']='GSI latest orthophoto; dimensions and armor roughness interpreted'


def add_foreshore(model,color_mesh):
    # GSI DEM missing-value encoding is retained. Draw any interpretation as independent geometry.
    v=[];f=[];c=[];cols=27
    for j in range(80):
        north=j*12-720
        reference=easting(model['shoreline'],north)
        row=model['cells'][j]
        # Breakwater islands beyond the shore cannot anchor the beach flank.
        contiguous=[i for i in range(5,len(row)) if i*12-720<=reference
                    and all(x is not None for x in row[i-5:i+1])]
        if not contiguous:
            if j:break
            continue
        i=max(contiguous)
        inland=(i-3)*12-720
        alt=row[i-3]-.06
        start=len(v)
        for k in range(cols):
            t=k/(cols-1)
            x=inland+(reference-inland)*t
            z=alt*(1-t)**1.27-.22*t+min(.025,t*.04)*(math.sin(x*.17+north*.07))
            v.append((x,north,z));c.append(ground_color(model,x,north,z))
        if start:
            f.extend((start-cols+i,start-cols+i+1,start+i+1,start+i) for i in range(cols-1))
    item=color_mesh('Chart-traced foreshore · reconstructed profile',v,f,c,.87)
    item['source']='GSI chart shoreline (manual trace) + landward DEM tie-ins; interpolated, not measured'
    item['profile_station_count']=len(v)//cols

def add_landscape(model,color_mesh):
    rng=Random(51);cells=model['cells']
    def height(x,y):
        i,j=round((x+720)/12),round((y+720)/12)
        return cells[j][i] if 1<=i<120 and 1<=j<120 else None
    v=[];f=[];c=[]
    for j in range(162):
        y=-632+j*5.06
        if y>-22 and (j%9)<4:continue
        for lane in range(3):
            x=easting(model['roadCenter'],y)-13-lane*8+rng.uniform(-5,5)
            yy=y+rng.uniform(-3.3,3.3)
            z=height(x,yy)
            if z is None or rng.random()<.20:continue
            h=rng.uniform(3,7);r=rng.uniform(1.8,3.85)
            # Asymmetric crown fans in the photographed shelter-belt band; not tree survey.
            for group in range(4):
                a=(group/4)*math.tau+rng.uniform(-.35,.35)
                px=x+math.cos(a)*r*.48;py=yy+math.sin(a)*r*.48
                k=len(v);middle=z+h*(.69+.06*group);radius=r*rng.uniform(.49,.76)
                g=rng.uniform(.18,.30);g0=(g*.37,g*.67,g*.26);g1=(g*.45,g*.85,g*.35)
                v.append((px,py,middle-radius*.55))
                v.extend((px+radius*math.cos(m*math.tau/6),py+radius*math.sin(m*math.tau/6),middle+rng.uniform(-.3,.3)) for m in range(6))
                v.append((px-radius*.18,py+radius*.11,middle+radius*.71))
                c.extend([g0]+[g1]*6+[(g*.51,g*.93,g*.42)])
                f.extend((k,k+1+(m+1)%6,k+m+1) for m in range(6))
                f.extend((k+7,k+m+1,k+1+(m+1)%6) for m in range(6))
    item=color_mesh('Katakai coastal shelter-belt · study',v,f,c,.95)
    item['source']='GSI orthophoto visual cue; plant positions are illustrative'
