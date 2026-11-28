"""Public exterior of the five Hotta house wings and Sakura Garden."""
from pathlib import Path
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'blender/sakura/hotta-residence.json').read_text())
H,S,DEM=D['halfM'],D['stepM'],D['dem'];N=len(DEM)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Sakura Garden and Former Hotta Estate'
scene.unit_settings.system='METRIC'
geo=bpy.data.collections.new('01 · Georeferenced exterior meshes');scene.collection.children.link(geo)
rig=bpy.data.collections.new('02 · Cycles lighting and cameras');scene.collection.children.link(rig)

def mat(name,c,rough=.84,metal=0):
    a=bpy.data.materials.new(name);a.diffuse_color=(*c,1);a.use_nodes=True
    p=a.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return a

def tooth(material,frequency,strength,distance,stretch=(1,1,1)):
    ns=material.node_tree.nodes; link=material.node_tree.links.new
    scale=ns.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=stretch
    link(ns.new('ShaderNodeTexCoord').outputs['Object'],scale.inputs[0])
    noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=frequency;noise.inputs['Detail'].default_value=3.5
    link(scale.outputs['Vector'],noise.inputs['Vector'])
    b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance
    link(noise.outputs['Fac'],b.inputs['Height']);link(b.outputs['Normal'],ns['Principled BSDF'].inputs['Normal'])

def mesh(name,v,f,material,colors=None,smooth=False):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();m.materials.append(material)
    o=bpy.data.objects.new(name,m);geo.objects.link(o)
    if smooth:
        for p in m.polygons:p.use_smooth=True
    if colors:
        c=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        for p,col in zip(c.data,colors,strict=True):p.color=(*col,1)
        n=material.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=c.name
        material.node_tree.links.new(n.outputs['Color'],material.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return o

def height(e,n):
    u=max(0,min(N-1,(e+H)/S));v=max(0,min(N-1,(n+H)/S))
    i,j=min(N-2,int(u)),min(N-2,int(v));u-=i;v-=j
    a,b,c,d=DEM[j][i],DEM[j][i+1],DEM[j+1][i],DEM[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

a=math.radians(D['alignedRotationDeg']);cs,sn=math.cos(a),math.sin(a)
def en(x,y):return x*cs+y*sn,y*cs-x*sn
def xyz(x,y,z):return (*en(x,y),z)
def edges(r):return zip(r,r[1:]+r[:1])
def inside(x,y,r):
    return sum(1 for a,b in edges(r) if (a[1]>y)!=(b[1]>y) and
        x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])%2==1

def quad(group,pts,rotate=True):
    v,f=group;k=len(v);v.extend(xyz(*p) if rotate else p for p in pts);f.append(tuple(range(k,k+4)))

def box(group,x0,x1,y0,y1,z0,z1,rotate=True):
    v,f=group;i=len(v);coords=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    v.extend(xyz(*p) if rotate else p for p in coords)
    f.extend(tuple(i+j for j in t) for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def road(group,pts,width,offset):
    samples=[]
    for a,b in zip(pts,pts[1:]):
        a,b=Vector(a),Vector(b);k=max(1,math.ceil((b-a).length/.72))
        samples.extend(a.lerp(b,i/k) for i in range(k))
    if not samples:return
    samples.append(Vector(pts[-1]));v,f=group;start=len(v)
    for i,c in enumerate(samples):
        a=(c-samples[i-1]).normalized() if i else (samples[1]-c).normalized()
        b=(samples[i+1]-c).normalized() if i+1<len(samples) else a
        tangent=Vector((a.y+b.y,-a.x-b.x))
        if tangent.length_squared<.02:tangent=Vector((a.y,-a.x))
        tangent.normalize();tangent*=width/max(.62,tangent.dot(Vector((a.y,-a.x))))
        left,right=c-tangent,c+tangent
        v.extend((*q,height(*q)+dz) for dz in (offset,-.083) for q in (left,right))
        k=i*4+start
        if i:
            f.extend(((k-4,k-3,k+1,k),(k-4,k,k+2,k-2),(k-3,k-1,k+3,k+1)))
        if i==0:f.append((k,k+2,k+3,k+1))
        if i==len(samples)-1:f.append((k,k+1,k+3,k+2))

verts=[(i*S-H,j*S-H,z) for j,r in enumerate(DEM) for i,z in enumerate(r)]
faces=[]
for j in range(N-1):
    for i in range(N-1):
        p=j*N+i;faces.extend(((p,p+1,p+N+1),(p,p+N+1,p+N)))
colors=[]
for x,y,z in verts:
    light=.016*math.sin(x*.11+y*.09)+.008*math.sin(x*.69-y*.32)
    dusk=.022*math.sin(x*.036-y*.095)
    if inside(x,y,D['lawn']):c=(.254+dusk,.319+dusk,.113+dusk*.7)
    elif -120<y<-20 and -76<x<80:c=(.136,.205,.096)
    else:c=(.173,.230,.119)
    colors.append(tuple(max(.035,t+light) for t in c))
m=mat('Measured ground with warm late-autumn grass',(.18,.23,.12));tooth(m,5,.29,.07)
ground=mesh('GSI_hotta_ground',verts,faces,m,colors,True)
ground['dem_points']=N*N;ground['spacing_m']=S
rp=([],[])
for rank,points in D['roads']:road(rp,points,{0:.85,1:1.7,2:2.65}.get(rank,4.05),.12)
mesh('GSI_hotta_road_centerline',*rp,mat('Outer mapped asphalt',(.136,.141,.134)))
walk=([],[])
def curved_route(points):
    p=[Vector(v) for v in points]
    out=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u=b.lerp(a,.20);v=b.lerp(c,.20)
        for j in range(7):
            t=j/6;out.append(u*(1-t)**2+b*2*(1-t)*t+v*t*t)
    out.append(p[-1])
    return out
for i,pts in enumerate(D['landscapePaths']):road(walk,curved_route(pts),.81 if i else 1.14,.075)
walkmat=mat('Fine gravel along garden apron',(.31,.28,.21));tooth(walkmat,9,.32,.09)
mesh('Hotta_garden_walkway',*walk,walkmat)

timber=mat('Weathered Japanese exterior framing',(.125,.079,.047));tooth(timber,18,.36,.04,(2.4,2.4,.16))
boards=mat('Cedar paneling and wet-tone engawa',(.186,.112,.057));tooth(boards,14,.26,.043,(1.9,1.9,.20))
plaster=mat('Ochre plaster under deep eaves',(.532,.417,.266))
paper=mat('Pale closed shoji exterior faces',(.641,.664,.627),.78)
dark=mat('Deep narrow screen recesses',(.067,.067,.055))
stone=mat('Weathered gray granite',(.345,.336,.284));tooth(stone,15,.37,.052)
copper=mat('Patinated copper on low eaves',(.134,.208,.176),.48,.24);tooth(copper,9,.21,.033)
base=max(height(*en(*p)) for w in D['wings'] for poly in w['rings'] for p in poly[0])+.10

def slab_along(out,p,q,lo,hi,bottom,top,offset):
    length=(q-p).length;d=(q-p)/length;normal=Vector((d.y,-d.x))
    a=p+d*lo+normal*offset;b=p+d*hi+normal*offset
    quad(out,[(*a,bottom),(*b,bottom),(*b,top),(*a,top)])

tile_edges=([],[]);seams=([],[])
def roof(name,tree,eave,rise,shift):
    ring_edges=[(Vector(p),Vector(q)) for poly in tree['rings'] for r in poly for p,q in edges(r)]
    def dist(x,y):
        p=Vector((x,y));out=float('inf')
        for a,b in ring_edges:
            v=b-a;d=v.length_squared
            if d<1e-9:continue
            t=max(0,min(1,(p-a).dot(v)/d))
            out=min(out,(p-a-v*t).length)
        return out
    maxd=max(dist(sum(p[0] for p in t)/3,sum(p[1] for p in t)/3) for t in tree['faces'])
    vv=[];ff=[];coords={};colors=[]
    c=(.115+shift,.131+shift,.151+shift)
    material=mat(name+' / charcoal roof tile',c,.54,.11)
    tooth(material,22,.29,.037,(1.0,2.7,1.0))
    for tri in tree['faces']:
        face=[]
        for x,y in tri:
            if (x,y) not in coords:
                t=min(1,dist(x,y)/max(.45,maxd))
                z=eave+rise*(.75*t+.25*t*t)
                tone=.011*math.sin(x*12+y*.17)+.007*math.cos(y*5+x*.13)+.006*math.sin(x*.87+y*.48)
                coords[x,y]=len(vv);vv.append(xyz(x,y,z));colors.append(tuple(max(.02,k+tone) for k in c))
            face.append(coords[x,y])
        ff.append(face)
    o=mesh(name,vv,ff,material,colors,True)
    # Small overlapping barrel profiles only at exposed south eaves, all
    # batched into a single mesh across the five wings.
    for p,q in ring_edges:
        d=q-p;L=d.length
        if L<1.15 or d.x<.66*L:continue
        t=d/L;normal=Vector((t.y,-t.x))
        for i in range(1,max(2,round(L/.32))):
            pos=p+d*i/max(2,round(L/.32))
            for j in range(3):
                aa=math.pi*j/3;bb=math.pi*(j+1)/3
                a=pos+t*(.077*math.cos(aa));b=pos+t*(.077*math.cos(bb))
                au=a+normal*.07;bu=b+normal*.07
                av=a-normal*.36;bv=b-normal*.36
                quad(tile_edges,[(*au,eave+.055*math.sin(aa)),(*bu,eave+.055*math.sin(bb)),
                    (*bv,eave+.075+.055*math.sin(bb)),(*av,eave+.075+.055*math.sin(aa))])
    return o

def shell(name,source,floor,roof_eave,has_lean_to,include_base=True):
    frames=([],[]);wall=([],[]);framing=([],[]);opaque=([],[]);lattice=([],[]);veranda=([],[]);foundation=([],[]);leans=([],[])
    for poly in source['rings']:
      for rim in poly:
       pts=[]
       for i,m in enumerate(rim):
          a,b,c=Vector(rim[i-1]),Vector(m),Vector(rim[(i+1)%len(rim)])
          t=(b-a).normalized()+(c-b).normalized()
          side=Vector((-t.y,t.x))
          # Modest offset between measured roof outline and inferred wall.
          pts.append(b+side.normalized()*(.31 if len(rim)<17 else .22) if side.length>.001 else b)
       for u,v in edges(rim):
          u,v=Vector(u),Vector(v);L=(v-u).length
          if L>.05:slab_along(frames,u,v,0,L,roof_eave-.14,roof_eave+.015,.002)
       for u,v in edges(pts):
          L=(v-u).length
          if L<.4:continue
          if include_base:
            t0=min(height(*en(*u)),height(*en(*v)))-.27
            slab_along(foundation,u,v,0,L,t0,floor+.12,.025)
          slab_along(wall,u,v,0,L,floor+.10,roof_eave+.12,0)
          facing=(v-u).normalized().x>.55
          n=max(1,round(L/1.24));step=L/n
          slab_along(framing,u,v,0,L,floor+.11,floor+.43,.047)
          slab_along(framing,u,v,0,L,roof_eave-.49,roof_eave-.33,.055)
          for i in range(n):
            x=i*step
            slab_along(framing,u,v,x,x+.072,floor+.12,roof_eave-.11,.067)
            if (facing or name=='Living_upper') and step>.49:
                bot=floor+(.68 if name in ('Study','Living_upper') else .48)
                top=min(roof_eave-.55,bot+1.42)
                slab_along(opaque,u,v,x+.092,x+step-.065,bot,top,.066)
                slab_along(lattice,u,v,x+.12,x+step-.094,bot+.07,top-.07,.076)
                for j in (.24,.51,.78):
                    mid=x+j*step
                    slab_along(framing,u,v,mid-.013,mid+.013,bot,top,.085)
                slab_along(framing,u,v,x+.12,x+step-.09,(bot+top)*.5,(bot+top)*.5+.037,.09)
          if facing and L>2.2 and include_base:
            d=(v-u)/L;normal=Vector((d.y,-d.x))
            p=u+normal*.05;q=v+normal*.05;r=v+normal*.91;s=u+normal*.91
            quad(veranda,[(*s,floor+.12),(*r,floor+.12),(*q,floor+.12),(*p,floor+.12)])
            slab_along(veranda,u,v,0,L,floor-.04,floor+.12,.91)
            for j in range(1,max(2,math.ceil(L/1.5))):
                x=(u+d*(j*L/max(2,math.ceil(L/1.5)))+normal*.72)
                box(veranda,x.x-.052,x.x+.052,x.y-.052,x.y+.052,height(*en(*x))-.12,floor+.12)
            if has_lean_to:
                quad(leans,[(*(s+normal*.29),roof_eave-.74),(*(r+normal*.29),roof_eave-.74),(*v,roof_eave-.36),(*u,roof_eave-.36)])
                for i in range(1,max(2,round(L/.54))):
                    w=u+d*i*L/max(2,round(L/.54));front=w+normal*1.20
                    k=.017*d
                    quad(seams,[(*(front-k),roof_eave-.730),(*(front+k),roof_eave-.730),
                                (*(w+k),roof_eave-.345),(*(w-k),roof_eave-.345)])
    stamp='Hotta_'+name
    for suffix,g,m in (('timber_fascia',frames,timber),('plaster_wall',wall,plaster),('wood_track',framing,timber),
                       ('dark_screen_edge',opaque,dark),('pale_screen',lattice,paper),('engawa_deck',veranda,boards),
                       ('masonry_plinth',foundation,stone),('copper_eaves',leans,copper)):
        if g[1]:mesh(stamp+'_'+suffix,*g,m)

for wing,shift in zip(D['wings'],[.018,.006,-.008,.034,.013],strict=True):
    name=wing['id'];eave=base+wing['eaveM']
    o=roof('Hotta_'+name+'_tiled_roof',wing,eave,wing['riseM'],shift)
    o['official_m2']=wing['officialM2'];o['mapped_projection_m2']=wing['areaM2'];o['modeled_stories']=wing['stories']
    shell(name,wing,base,eave,wing['copper'])
    if 'upper'in wing:
        # Upper enclosure overlaps the lower roof instead of floating clear of it.
        shell('Living_upper',wing['upper'],eave+.70,eave+2.40,False,False)
        roof('Hotta_Living_upper_tiled_roof',wing['upper'],eave+2.40,1.75,-.010)
mesh('Hotta_tiled_eave_profiles',*tile_edges,mat('Overlapping ceramic eave tile',(.102,.119,.137),.55,.12),smooth=True)
mesh('Hotta_copper_standing_seams',*seams,mat('Copper seams',(.108,.176,.144),.48,.23))
# Short separated bath link follows the west connector mentioned in the
# inventory. It is not built from a drawing or a footprint.
link=([],[])
box(link,21.61,23.84,-4.10,-2.16,base+.25,base+2.48)
mesh('Hotta_Bath_connector_timber',*link,boards)
cap=([],[])
box(cap,21.42,23.98,-4.29,-1.96,base+2.44,base+2.67)
mesh('Hotta_Bath_connector_roof',*cap,mat('Bath connector dark cover',(.15,.157,.163)))

def frustum(g,center,zs,sides,rotate=False):
    v,f=g;k=len(v)
    for z,r in zs:
        for j in range(sides):
            a=math.tau*j/sides
            p=(center[0]+r*math.cos(a),center[1]+r*math.sin(a),z)
            v.append(xyz(*p) if rotate else p)
    for j in range(len(zs)-1):
        for i in range(sides):
            a=k+j*sides+i;b=k+j*sides+(i+1)%sides
            f.append((a,b,b+sides,a+sides))
    f.extend([tuple(reversed(range(k,k+sides))),tuple(range(k+(len(zs)-1)*sides,k+len(zs)*sides))])
# Stone garden lantern is representative; placement from the public garden
# photo is illustrative, and no lettering or cultural artefact is copied.
x,y=9.5,-37.6;z=height(x,y)
lantern=([],[])
for dx,dy in [(-.37,-.32),(.40,-.32),(-.36,.39),(.38,.39)]:
    frustum(lantern,(x+dx,y+dy),[(z-.05,.16),(z+.20,.12),(z+.55,.175)],8)
frustum(lantern,(x,y),[(z+.45,.54),(z+.61,.57),(z+.67,.42),(z+.74,.33)],10)
for dx,dy in [(-.22,-.22),(.22,-.22),(-.22,.22),(.22,.22)]:
    box(lantern,x+dx-.065,x+dx+.065,y+dy-.065,y+dy+.065,z+.70,z+1.15,False)
frustum(lantern,(x,y),[(z+1.12,.54),(z+1.20,.58),(z+1.39,.28),(z+1.42,.11),(z+1.57,.087)],12)
mesh('Hotta_garden_lantern',*lantern,stone)
rocks=([],[])
for x,y,r,h in [(-12.7,-39,1.24,.77),(-13.9,-38.88,.71,.37),(-12.4,-40,.53,.27),(11.4,-34,1.03,.44)]:
    z=height(x,y)
    frustum(rocks,(x,y),[(z-.11,r*.86),(z+.21,r),(z+h,r*.57)],9)
mesh('Hotta_garden_granite',*rocks,stone,smooth=True)

def tree(kind):
    rng=random.Random(1085+kind);v=[];f=[];c=[]
    palette=[(.097,.200,.061),(.123,.237,.063),(.170,.253,.078)][kind]
    def branch(a,b,r0,r1):
        a,b=Vector(a),Vector(b)
        w=(b-a).normalized();s=w.cross(Vector((1,0,0))).normalized();t=w.cross(s)
        k=len(v)
        for point,r in ((a,r0),(b,r1)):
            v.extend(tuple(point+r*(s*math.cos(i*math.tau/7)+t*math.sin(i*math.tau/7))) for i in range(7))
        f.extend((k+i,k+(i+1)%7,k+(i+1)%7+7,k+i+7) for i in range(7))
        c.extend([(.162,.109,.058)]*14)
    height=[6.2,10.1,11.8][kind]
    branch((0,0,-.16),(.31,-.33,height*.54),.24,.14)
    branch((.31,-.33,height*.54),(-.08,-.06,height*.93),.14,.035)
    for j in range(12 if kind==0 else 10):
        a=j*2.39996+rng.uniform(-.35,.35)
        z=height*(.43+.51*(j+1)/12) if kind==0 else height*rng.uniform(.49,.94)
        r=rng.uniform(1.1,3.1)*(1-j*.043) if kind==0 else rng.uniform(.75,2.95)
        x,y=r*math.cos(a),r*math.sin(a)
        branch((.11,-.15,z*.76),(x*.79,y*.79,z),.087,.028)
        for k in range(4 if kind==0 else 2):
            b=k*2.13+rng.uniform(-.15,.18)
            xx=x+.59*math.cos(b);yy=y+.54*math.sin(b);zz=z+rng.uniform(-.11,.37)
            sx=rng.uniform(.77,1.32)*(1.30 if kind else 1)
            sy=rng.uniform(.71,1.24)*(1.30 if kind else 1)
            sz=rng.uniform(.28,.52) if kind==0 else rng.uniform(.69,1.45)
            bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2 if k==0 else 1,radius=1)
            bm.verts.index_update();o=len(v)
            for point in bm.verts:
                px,py,pz=point.co;r=rng.uniform(.85,1.13)
                v.append((xx+px*r*sx,yy+py*r*sy,zz+pz*r*sz))
                shade=rng.uniform(.73,1.19)*(1+.22*pz)
                c.append(tuple(k*shade for k in palette))
            f.extend(tuple(o+t.index for t in member.verts) for member in bm.faces)
            bm.free()
    m=mat('Garden leaf tone '+str(kind),palette);tooth(m,17,.19,.065)
    obj=mesh('Hotta foliage prototype '+str(kind),v,f,m,c,True)
    data=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
    return data

species=[tree(i) for i in range(3)]
root=bpy.data.objects.new('Garden shared foliage',None);geo.objects.link(root)
for x,y,k,s,angle in D['trees']:
    o=bpy.data.objects.new('Garden canopy',species[k]);geo.objects.link(o);o.parent=root
    o.location=(x,y,height(x,y)-.075);o.scale=(s,s,s);o.rotation_euler.z=angle

for o in geo.objects:o.select_set(True)
bpy.context.view_layer.objects.active=ground
out=Path(os.getenv('CHIBA_HOTTA_OUTPUT',str(ROOT/'public/assets/sakura')));out.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out/'hotta-residence.glb'),export_format='GLB',use_selection=True,export_yup=True,
 export_extras=True,export_gpu_instances=os.getenv('CHIBA_HOTTA_INSTANCING','1')!='0')
if os.getenv('CHIBA_HOTTA_EXPORT_ONLY')=='1':raise SystemExit(0)
scene['source']='Japan GSI and Sakura City diagram plus Agency for Cultural Affairs listed material. Public exterior only; no image textures.'
world=bpy.data.worlds.new('Dry late autumn sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.66,.88,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.55
sun=bpy.data.objects.new('Afternoon oblique light',bpy.data.lights.new('Afternoon oblique light','SUN'));rig.objects.link(sun)
sun.rotation_euler=(.67,-.48,-.45);sun.data.energy=2.38;sun.data.angle=.10
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
bpy.context.preferences.filepaths.save_version=0
for i,(name,eye,target,width,lens) in enumerate([
  ('sakura-hotta-garden',(49,-91,96),(0,-21,31.6),115,0),
  ('sakura-hotta-veranda',(5.7,-50,35.9),(4.1,-8,34.9),0,35),
]):
    camera=bpy.data.objects.new(name,bpy.data.cameras.new(name));rig.objects.link(camera)
    camera.location=eye;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    if width:camera.data.type='ORTHO';camera.data.ortho_scale=width
    else:camera.data.lens=lens
    if i==0:scene.camera=camera
scene.render.filepath='//../../docs/renders/sakura-hotta-garden.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/sakura/hotta-residence.blend'),compress=True)
for camera in rig.objects:
    if camera.type!='CAMERA':continue
    scene.camera=camera;scene.render.filepath=str(ROOT/'docs/renders'/f'{camera.name}.jpg')
    bpy.ops.render.render(write_still=True)
