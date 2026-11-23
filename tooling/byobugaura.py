"""Measured cliff terrain shading and attributed coastline visualization."""
from math import cos,exp,hypot,pi,sin,tau
from random import Random
import bpy
import numpy as np

def northing(path,x):
    x=max(path[0][0],min(x,path[-1][0]))
    for (a,b),(c,d) in zip(path,path[1:]):
        if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
    return path[-1][1]

def ground_color(model,x,y,h,slope):
    # Crop and hedgerow tones suggest the landscape without inventing exact parcels.
    noise=.5+.50*cos(.048*x+.042*y)*sin(.064*x-.053*y)
    second=.5+.50*cos(.074*x+.021*y)*sin(.061*x+.095*y)
    coast=northing(model['shoreline'],x)
    cliff=northing(model['cliffLine'],x)
    if y<min(cliff-12,coast+50) and h<9:
        gravel=(.22,.173,.111);sand=(.40,.326,.226)
        t=min(1.,max(0.,(y-coast)*.07))*(.5+.49*second)
        return tuple(a+(b-a)*t for a,b in zip(gravel,sand))
    if y<=cliff+30 and h>9:
        loam=(.214,.135,.076);green=(.129,.194,.079)
        d=(.42+.55*noise)
        return tuple(a+d*(b-a) for a,b in zip(loam,green))
    if x>420 and y<0:return (.17+.09*second,.176+.068*second,.14+.055*second)
    row1=floorfield(x*.98-y*.24,54);row2=floorfield(y*.98+x*.24,84)
    field=.65 if row1==row2 else ((row1*21+row2*13)%7)/6
    forest=(.062,.119,.059);farm=(.258,.287,.140)
    t=.10+.46*noise+.40*field
    return tuple(a+(b-a)*t for a,b in zip(forest,farm))

def floorfield(coord,width):
    return int(coord//width)

def rock_material(model):
    """Generate procedural colour pixels in world-aligned X/Z, not from photo tiles."""
    w,h=1024,512
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    x=x/(w-1)*1440-720;alt=y/(h-1)*56-4
    beds=alt-.0080*x+.82*np.sin(x*.017)+.16*np.sin(x*.076)
    grain=(np.cos(x*.351+alt*5.15)*np.sin(x*.197-alt*3.61)+1)*.5
    fine=np.cos(x*1.53+alt*13.5)*np.sin(x*.57-alt*22.9)
    joint=(.5+.5*np.sin(x*.18+alt*.37+.65*np.sin(x*.039)))**9
    joint*=.46+.54*np.sin(alt*.25+x*.051)**2
    ribbon=np.sin(beds*2.65+.53*np.sin(beds*.41))
    lam=.5+.5*np.sin(beds*6.7+.36*np.cos(x*.039)+.51*np.sin(beds*1.45))
    tone=.78+.13*grain+.071*fine+.10*ribbon+.12*lam-.30*joint
    colours=np.stack([(.476+grain*.046)*tone,(.393+grain*.047)*tone,(.280+grain*.042)*tone,np.ones_like(tone)],axis=-1)
    # Dark intermittent laminae and larger paler sandstone ledges.
    ash=(.5+.5*np.sin(beds*1.21+.1))**19
    colours[...,:3]*=1-ash[...,None]*(.31+.24*grain[...,None])
    ledge=(.5+.5*np.sin(beds*.58+.83))**13
    colours[...,:3]+=ledge[...,None]*np.array([.085,.078,.057],np.float32)
    # The loam cap weathers irregularly rather than ending at raster-cell rectangles.
    span=np.linspace(-720,720,model['gridN'])
    cap=[]
    for i,x0 in enumerate(span):
        v0=round((northing(model['cliffLine'],x0)+720)/8)
        nearby=[row[i] for row in model['cells'][max(0,v0-4):min(model['gridN'],v0+2)] if row[i] is not None]
        cap.append(max(nearby,default=30.))
    top=np.interp(x,span,cap)
    z0=top-alt+.54*np.sin(x*.086)+.67*np.sin(x*.032)
    tint=np.clip((7-z0)/5,0,1)*.64
    colours[...,:3]=colours[...,:3]*(1-tint[...,None])+np.array([.21,.16,.092],np.float32)*tint[...,None]
    image=bpy.data.images.new('Authored Byobugaura cliff strata',width=w,height=h,alpha=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(np.clip(colours,0,1).ravel())
    image.update();image.pack()
    m=bpy.data.materials.new('Byobugaura · illustrated coastal strata');m.use_nodes=True
    nt=m.node_tree;shader=nt.nodes['Principled BSDF'];shader.inputs['Roughness'].default_value=.93
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='EXTEND'
    nt.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    # High-frequency stratum relief for the Blender still only.
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.36
    bump.inputs['Distance'].default_value=.88
    nt.links.new(tex.outputs['Color'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    m['scope']='Procedural appearance; layer boundaries are not mapped'
    return m

def apply_rock(model,base):
    mesh=base.data;mesh.materials.append(rock_material(model))
    candidates={}
    for p in mesh.polygons:
        c=p.center;near=northing(model['cliffLine'],c.x)
        if near-49<=c.y<=near+8 and c.z>2.8 and p.normal.y<-.38 and p.normal.z<.91 and c.x<616:
            candidates[p.index]=p
    # Avoid a geologic decal on isolated upper-slope triangles; retain connected exposures.
    by_edge={}
    for p in candidates.values():
        for edge in p.edge_keys:by_edge.setdefault(edge,[]).append(p.index)
    stained=set()
    until=set(candidates)
    while until:
        found={until.pop()};queue=list(found)
        while queue:
            idx=queue.pop()
            for edge in candidates[idx].edge_keys:
                for other in by_edge[edge]:
                    if other in until:until.remove(other);found.add(other);queue.append(other)
        if len(found)>=17:stained.update(found)
    tex=mesh.uv_layers.new(name='CliffTextureXZ').data
    count=0
    for poly in mesh.polygons:
        if poly.index in stained:poly.material_index=1;count+=1
        for li in poly.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co
            tex[li].uv=((v.x+720)/1440,(v.z+4)/56)
    base['stratified_face_count']=count
    base['cliff_classification']='South-facing steep faces near manual reference trace; exact DEM vertex coordinates'

def floor_height(model,x,y):
    # Bilinear height constrained to cells actually measured. No beach-gap extrapolation.
    cells=model['cells'];n=model['gridN'];r=model['radiusM'];spacing=2*r/(n-1)
    u,v=(x+r)/spacing,(y+r)/spacing;i,j=int(u),int(v)
    if not(0<=i<n-1 and 0<=j<n-1):return None
    vals=[cells[j][i],cells[j][i+1],cells[j+1][i],cells[j+1][i+1]]
    if any(z is None for z in vals):return None
    a,b,c,d=vals
    return (1-v+j)*(a+(b-a)*(u-i))+(v-j)*(c+(d-c)*(u-i))

def ribbon(paths,width,zfunc,name,color_mesh,colors,rough=.93):
    vertices=[];faces=[];palette=[]
    for path in paths:
        for (x,y),(a,b) in zip(path,path[1:]):
            length=hypot(a-x,b-y);dx,dy=(a-x)/length,(b-y)/length
            prior=False
            for j in range(1+max(1,int(length/2.2))):
                t=min(length,j*2.2)
                u,v=x+t*dx,y+t*dy
                p=[(u-dy*w,v+dx*w) for w in [-width/2,width/2]]
                zz=[zfunc(*pos) for pos in p]
                if any(q is None for q in zz):
                    prior=False;continue
                k=len(vertices);vertices.extend((xx,yy,q) for (xx,yy),q in zip(p,zz))
                palette.extend(colors)
                if prior:faces.append((k-2,k-1,k+1,k))
                prior=True
    obj=color_mesh(name,vertices,faces,palette,rough);obj.data.polygons.foreach_set('use_smooth',[False]*len(faces))
    return obj

def toe_gaps(model,color_mesh):
    v=[];f=[];c=[]
    previous=False
    for i in range(181):
        x=i*8-720
        edge=northing(model['shoreline'],x)
        zvals=[(j*8-720,row[i]) for j,row in enumerate(model['cells'])
               if (edge-8)<=j*8-720<=edge+70 and row[i] is not None]
        if not zvals:
            previous=False;continue
        y,z=zvals[0]
        if edge+3>=y or (y-edge)>=68:
            # No chart gap or too broad for a responsible apron interpolation.
            previous=False;continue
        k=len(v)
        for u in [0.,.33,.66,1.]:
            h=z-(z+.24)*u
            v.append((x,y+(edge-y)*u,h-.08))
            c.append((.26-.06*u,.205-.05*u,.142-.043*u))
        if previous:
            f.extend((k-4+j,k+j,k+j+1,k-3+j) for j in range(3))
        previous=True
    obj=color_mesh('Cliff toe apron within mapped shore · derived',v,f,c,.92)
    obj['scope']='Inferred gap treatment, independent from preserved GSI elevation samples'


def mapped_ponds(model,color_mesh):
    cells=model['cells'];n=model['gridN']
    # Reference map + ortho confirm two reservoirs NE and one smaller pond NW.
    # The water surfaces inherit a provisional level from nearby banks, not the offshore datum.
    known=[(-544,304),(624,632),(681,659)]
    def adjacent(i,j):
        yield i+1,j
        yield i-1,j
        yield i,j+1
        yield i,j-1
    verts=[];faces=[];colors=[];ponds=0
    for x,y in known:
        i0,j0=round((x+720)/8),round((y+720)/8)
        first=min(((i,j) for i in range(i0-3,i0+4) for j in range(j0-3,j0+4)
                   if 0<=i<n and 0<=j<n and cells[j][i] is None),
                  key=lambda p:(i0-p[0])**2+(j0-p[1])**2,default=None)
        if first is None:continue
        cluster={first};q=[first];bank=[]
        while q and len(cluster)<=100:
            i,j=q.pop()
            for a,b in adjacent(i,j):
                if not(0<=a<n and 0<=b<n):continue
                z=cells[b][a]
                if z is None and (a,b) not in cluster:cluster.add((a,b));q.append((a,b))
                if z is not None:bank.append(z)
        if not 8<=len(cluster)<=100 or not bank:continue
        ponds+=1
        level=sorted(bank)[max(1,len(bank)//15)]-.15
        for i,j in sorted(cluster):
            # 1-cell overlaps sit under the measured shore and close boundary triangles.
            u,v=i*8-720,j*8-720;k=len(verts)
            verts.extend((u+a,v+b,level) for a,b in [(-5,-5),(5,-5),(5,5),(-5,5)])
            faces.append((k,k+1,k+2,k+3));colors.extend([(.034,.091,.086)]*4)
    p=color_mesh('Orthophoto-confirmed inland ponds',verts,faces,colors,.57)
    p['mapped_pond_count']=ponds
    p['scope']='Interpreted still water at approximate bank height, independent of marine water and not bathymetry'

def build(model,color_mesh):
    toe_gaps(model,color_mesh)
    mapped_ponds(model,color_mesh)
    sea_v=[];sea_f=[];sea_c=[]
    side=91
    for j in range(side):
        y=-1700+2400*j/(side-1)
        for i in range(side):
            x=-1720+3440*i/(side-1)
            edge=northing(model['shoreline'],x)
            delta=max(0,edge-y)
            inward=exp(-delta*.006)
            ripple=.5+.5*sin(.08*x+.065*y)*sin(.115*x-.042*y)
            height=-.32+.17*sin(x*.08+y*.13)+.11*cos(x*.052-y*.22)
            sea_v.append((x,y,height))
            sea_c.append((.016+.032*inward+.010*ripple,.085+.078*inward+.021*ripple,.121+.078*inward+.028*ripple))
            if j and i:
                k=j*side+i;sea_f.append((k-side-1,k-side,k,k-1))
    water=color_mesh('Pacific material and swell study',sea_v,sea_f,sea_c,.31)
    water['scope']='Illustrative surface; no water depth or prediction'
    v=[];f=[];c=[]
    for b in range(4):
        previous=False
        for i in range(339):
            x=-707+i*4.18
            w=.35+.6*(.5+.5*sin(x*.033+b*.81))**4
            amp=.5+.5*sin(x*.087+b*2.2)*cos(x*.034-b)
            edge=northing(model['shoreline'],x)
            y=edge-(11,22,39,59)[b]+3.2*sin(x*.035+b*1.1)+1.7*cos(x*.064-b)
            if amp<.13 or floor_height(model,x,y) is not None:
                previous=False;continue
            ix=len(v)
            v.extend([(x,y-w,.07),(x,y,.095),(x,y+w,.08)])
            base=(.04,.127,.155)
            foam=tuple(q+(r-q)*amp*(.65-.10*b) for q,r in zip(base,(.96,.97,.92)))
            c.extend([base,foam,base])
            if previous:f.extend([(ix-3,ix,ix+1,ix-2),(ix-2,ix+1,ix+2,ix-1)])
            previous=True
    color_mesh('Fragmented shallow-water foam',v,f,c,.61)
    def path_z(x,y):
        z=floor_height(model,x,y)
        return z+.057 if z is not None else None
    path=ribbon([model['publicPath']],4.3,path_z,'Public walkway · chart alignment study',color_mesh,[(.33,.294,.248),(.42,.379,.318)])
    path['scope']='Approximate trail width and appearance; not a navigation aid'
    v=[];faces=[];c=[];rng=Random(1666)
    # The arms and the coastal base row have similarly rough silhouettes in the reference.
    for line in model['groyneAxes']+[model['shoreline'][:9]]:
        for (ax,ay),(bx,by) in zip(line,line[1:]):
            length=hypot(bx-ax,by-ay);ux,uy=(bx-ax)/length,(by-ay)/length
            for j in range(int(length/4.5)):
                for d in (-1,1):
                    q=j*4.5+rng.uniform(-1.,1.);n=d*rng.uniform(.25,1.65)
                    x,y=ax+q*ux-n*uy,ay+q*uy+n*ux
                    if abs(x)>725:continue
                    alt=floor_height(model,x,y)
                    lo=max(-.42,alt-.28 if alt is not None else -.42)
                    hi=lo+rng.uniform(.82,2.28);g=rng.uniform(.222,.346);r=rng.uniform(1.38,2.17)
                    k=len(v);theta=rng.random()*tau
                    for z,l in [(lo,1),(hi,.65)]:
                        for p in range(5):
                            a=theta+p*tau/5
                            v.append((x+l*r*cos(a),y+l*r*sin(a),z+rng.uniform(-.19,.24)))
                            c.append((g*l,g*l*.94,g*l*.84))
                    faces.extend((k+p,k+(p+1)%5,k+5+(p+1)%5,k+5+p) for p in range(5))
                    faces.append(tuple(range(k+5,k+10)))
    armor=color_mesh('Groyne and toe armour · approximated',v,faces,c,.86)
    armor['scope']='Mapped approximate axes, illustrative blocks'
