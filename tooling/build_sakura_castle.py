"""Present-day Sakura Castle Park and the modern Rekihaku exterior, E/N/U metres."""
from base64 import b64decode
import json
import math
import os
from pathlib import Path
import random

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'blender/sakura/castle-park.json').read_text())
H,S=DATA['halfM'],DATA['stepM']
DEM=DATA['dem'];N=len(DEM)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Sakura Castle Ruins Park | measured relief and Rekihaku exterior'
scene.unit_settings.system='METRIC'
geo=bpy.data.collections.new('01 · Exported Blender meshes');scene.collection.children.link(geo)
rig=bpy.data.collections.new('02 · Render lighting');scene.collection.children.link(rig)

def material(name,color,roughness=.8,metallic=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=roughness;p.inputs['Metallic'].default_value=metallic
    return m

def mesh(name,vertices,faces,mat,colors=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces);data.update()
    data.materials.append(mat)
    obj=bpy.data.objects.new(name,data);geo.objects.link(obj)
    if colors is not None:
        col=data.color_attributes.new(name='Surface pigment',type='BYTE_COLOR',domain='POINT')
        for a,c in zip(col.data,colors,strict=True):a.color=(*c,1)
        n=mat.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=col.name
        mat.node_tree.links.new(n.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return obj

def height(e,n):
    u=max(0,min(N-1,(e+H)/S));v=max(0,min(N-1,(n+H)/S))
    i,j=min(N-2,int(u)),min(N-2,int(v));u-=i;v-=j
    a,b,c,d=DEM[j][i],DEM[j][i+1],DEM[j+1][i],DEM[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

def polygon_contains(x,y,p):
    t=False
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            t=not t
    return t

HON=DATA['honmaruClearing'];MOAT=DATA['dryMoatEnvelope']
def pigment(x,y,z):
    moss=.022*math.sin(.084*x+.071*y)*math.sin(.058*y-.022*x)
    grain=.006*math.sin(.82*x-.95*y)+.009*math.cos(x*.38+y*.57)
    n=moss+grain
    if polygon_contains(x,y,MOAT):base=(.24,.32,.144)
    elif polygon_contains(x,y,HON):base=(.24,.30,.127)
    elif z<7:base=(.139,.211,.112)
    else:base=(.142,.211,.106)
    return tuple(c+n for c in base)

v=[(i*S-H,j*S-H,z) for j,row in enumerate(DEM) for i,z in enumerate(row)]
mask=b64decode(DATA['wetTriangleMask']);f=[];keys={(x,y):i for i,(x,y,_) in enumerate(v)}
for j in range(N-1):
    for i in range(N-1):
        k=j*N+i
        for side,tri in enumerate(((k,k+1,k+N+1),(k,k+N+1,k+N))):
            bit=(j*(N-1)+i)*2+side
            if not (mask[bit//8] & (1<<(bit%8))):f.append(tri)
for tri in DATA['landEdge']:
    face=[]
    for e,n in tri:
        if (e,n) not in keys:
            keys[e,n]=len(v);v.append((e,n,height(e,n)))
        face.append(keys[e,n])
    f.append(face)
assert len(f)==DATA['landTriangleCount']
g=mesh('GSI_castle_ground',v,f,material('Mixed grass on measured earthwork',(.16,.22,.10)),[pigment(*p) for p in v])
g['spacing_m']=S;g['dem_points']=N*N;g['dry_moat_samples']=str(DATA['transect'])
for p in g.data.polygons:p.use_smooth=True

for wet in DATA['water']:
    wz=wet['z'];p=[];q=[];c=[];index={}
    stations=wet['profile']
    def surface(n):
        if not stations:return wz
        if n<=stations[0][0]:return stations[0][1]
        if n>=stations[-1][0]:return stations[-1][1]
        for (y,z),(ny,nz) in zip(stations,stations[1:]):
            if n<=ny:return z+(nz-z)*(n-y)/(ny-y)
        return wz
    for tri in wet['caps']:
        face=[]
        for e,n in tri:
            key=(e,n);a=.017*math.sin(.16*e+.28*n)+.011*math.cos(.23*e-.105*n)
            if key not in index:
                index[key]=len(p);p.append((e,n,surface(n)+a));c.append((.060+a,.111+a,.108+a))
            face.append(index[key])
        q.append(face)
    w=mesh(wet['name'],p,q,material(wet['name']+' · interpreted surface',(.064,.11,.109),.25,.15),c)
    w['area_m2']=wet['areaM2'];w['display_level_mode']='smoothed DEM low sample profile' if stations else 'fixed approximate level'
    for poly in w.data.polygons:poly.use_smooth=True
    # The mapped water footprint can meet a raised DEM bank. Close its sides
    # without bending the water surface up to the terrain sampling points.
    p=[];q=[]
    for ring in wet['rings']:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            steps=max(1,math.ceil(math.dist(a,b)/1.8))
            for j in range(steps):
                u=Vector(a).lerp(Vector(b),j/steps);t=Vector(a).lerp(Vector(b),(j+1)/steps)
                i=len(p)
                p.extend([(*u,min(surface(u.y)-.08,height(*u)-.03)),(*t,min(surface(t.y)-.08,height(*t)-.03)),(*t,height(*t)),(*u,height(*u))])
                q.append((i,i+1,i+2,i+3))
    mesh(wet['name']+'_embankment',p,q,material('Wet bank '+wet['name'],(.11,.151,.085),.9))

def ribbon(name,items,mat,raise_m):
    v=[];f=[]
    for pts,half in items:
        centres=[]
        for a,b in zip(pts,pts[1:]):
            length=math.dist(a,b)
            if length<.001:continue
            parts=max(1,math.ceil(length/1.20))
            centres.extend(Vector(a).lerp(Vector(b),j/parts) for j in range(parts))
        if not centres:continue
        centres.append(Vector(pts[-1]))
        k=len(v)
        for j,c in enumerate(centres):
            a=(c-centres[j-1]).normalized() if j else (centres[1]-c).normalized()
            b=(centres[j+1]-c).normalized() if j+1<len(centres) else a
            n1,n2=Vector((-a.y,a.x)),Vector((-b.y,b.x))
            n=(n1+n2).normalized() if (n1+n2).length>.01 else n1
            offset=n*(half/max(.57,n.dot(n1)))
            v.extend((p.x,p.y,height(*p)+raise_m) for p in (c-offset,c+offset))
        f.extend((k+2*j,k+2*j+2,k+2*j+3,k+2*j+1) for j in range(len(centres)-1))
    return mesh(name,v,f,mat)

ribbon('GSI_castle_road_centerline',[(l,{0:.8,1:1.8,2:3.25}.get(r,4.0)) for r,l in DATA['roads']],material('Asphalt',(.115,.12,.114)),.13)
ribbon('Historical park walkway',[(p,1.28 if i else 3.2) for i,p in enumerate(DATA['paths'])],material('Warm public footpath',(.33,.282,.207)),.16)

def prism(v,f,x0,x1,y0,y1,z0,z1):
    i=len(v);v.extend((x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
    f.extend(tuple(i+p for p in face) for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

facade=material('Rekihaku / pale precast concrete',(.66,.655,.586),.69)
roof=material('Rekihaku / muted warm-grey roof',(.46,.469,.441),.82)
glaze=material('Rekihaku / dark blue-green glass',(.081,.145,.162),.26,.19)
soffit=material('Rekihaku / plinth stone',(.37,.36,.315),.84)
p=[];q=[];g_v=[];g_f=[];rim_v=[];rim_f=[]
for part in DATA['museum']['roofLevels']:
 for ring in part['rings']:
    for a,b in zip(ring,ring[1:]+ring[:1]):
        ea,na=a;eb,nb=b;top=part['level']
        # Shared split wall is internal; only build it above the low roof.
        internal=abs(na-(ea-104)*213/221+11)<.012 and abs(nb-(eb-104)*213/221+11)<.012
        if internal and top<42:continue
        length=math.dist(a,b)
        lower=40.79 if internal else min(height(*(Vector(a).lerp(Vector(b),j/max(1,int(length/2))))) for j in range(max(1,int(length/2))+1))-.4
        k=len(p);p.extend([(ea,na,lower),(eb,nb,lower),(eb,nb,top),(ea,na,top)])
        q.append((k,k+1,k+2,k+3))
        if internal or length<1:continue
        ax,ay=(eb-ea)/length,(nb-na)/length
        outward=Vector((ay,-ax));direct=Vector((ax,ay));begin=Vector(a)
        def strip(va,fa,t0,t1,h0,h1,offset):
            group=[begin+direct*t0+outward*offset,begin+direct*t1+outward*offset]
            k=len(va);va.extend([(*group[0],h0),(*group[1],h0),(*group[1],h1),(*group[0],h1)])
            fa.append((k,k+1,k+2,k+3))
        strip(rim_v,rim_f,0,length,top-.65,top+.14,.09)
        if length>=3 and (na+nb<250 or (ea+eb>420)):
            floor=max(35.,height((ea+eb)*.5,(na+nb)*.5)+.55)
            for j in range(max(1,int(length/3.6))):
                total=max(1,int(length/3.6));unit=length/total
                strip(g_v,g_f,j*unit+.28,(j+1)*unit-.28,floor+1.0,floor+2.75,.075)
                if floor+5.1<top-.9:strip(g_v,g_f,j*unit+.39,(j+1)*unit-.39,floor+4.05,floor+5.1,.075)
w=mesh('Rekihaku_masonry_exterior',p,q,facade);w['footprint_m2']=DATA['museum']['areaM2'];w['public_exterior_only']=True
mesh('Rekihaku_glazing',g_v,g_f,glaze)
mesh('Rekihaku_painted_cornice',rim_v,rim_f,facade)
p=[];q=[]
for part in DATA['museum']['roofLevels']:
 for tri in part['caps']:
    i=len(p);p.extend((x,y,part['level']) for x,y in tri);q.append((i,i+1,i+2))
mesh('Rekihaku_masonry_roof',p,q,roof)
# Add low mechanical volumes only in the broad visible inner roof, separate
# from the mapped courtyard. These are illustrative and not survey geometry.
p=[];q=[]
for cx,cy,sx,sy,z in [(147,169,9,6,46),(120,149,6,5,45.1),(182,147,8,7,45.2),(206,117,7,6,45.4)]:
    if not polygon_contains(cx,cy,DATA['museum']['rings'][0]) or any(polygon_contains(cx,cy,h) for h in DATA['museum']['rings'][1:]):continue
    prism(p,q,cx-sx,cx+sx,cy-sy,cy+sy,43.51,z)
mesh('Rekihaku_roof_raised_volumes',p,q,soffit)
# Label only present physical context; no recreated tower or invented ruins.
scene['historical_scope']='Present-day earthworks, no built historical keep; modern museum exterior only.'

# Three shared, asymmetrical twig-and-crown meshes; one indexed material
# with vertex-coloured bark and leaves, never one object per crown cluster.
import bmesh
def tree_template(k):
    rand=random.Random(8868+k)
    v=[];f=[];colors=[]
    leaf=[(.09,.188,.059),(.164,.248,.093),(.081,.162,.092)][k]
    full_h=[11.5,8.2,13.2][k]
    def limb(a,b,r0,r1):
        a,b=Vector(a),Vector(b)
        z=(b-a).normalized();ref=Vector((1,0,0))
        x=z.cross(ref).normalized();y=z.cross(x).normalized()
        i=len(v)
        for point,r in ((a,r0),(b,r1)):
            v.extend(tuple(point+r*(x*math.cos(j*math.tau/6)+y*math.sin(j*math.tau/6))) for j in range(6))
        f.extend((i+j,i+(j+1)%6,i+(j+1)%6+6,i+j+6) for j in range(6))
        colors.extend([(.119,.088,.051)]*12)
    limb((0,0,-.15),(.18,-.24,full_h*.83),.27 if k!=1 else .19,.045)
    for i in range(12 if k!=1 else 10):
        phi=i*2.39996+rand.uniform(-.24,.24)
        if i==0:r=.35;z=full_h*.94
        else:r=rand.uniform(1,3.0)*(1.18 if k==1 else 1);z=full_h*(.51+.41*rand.random())
        x,y=r*math.cos(phi),r*math.sin(phi)
        limb((.07,-.11,z*.66),(x*.86,y*.86,z*.93),.088,.022)
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2 if i<3 else 1,radius=1)
        bm.verts.index_update();bm.verts.ensure_lookup_table();a=len(v)
        shade=rand.uniform(.80,1.17);sx=rand.uniform(1.55,2.50);sy=rand.uniform(1.35,2.25)
        h=rand.uniform(1.30,2.40)*(1.28 if k==2 else 1)
        for point in bm.verts:
            vx,vy,vz=point.co;rough=rand.uniform(.86,1.13)
            v.append((x+vx*sx*rough,y+vy*sy*rough,z+vz*h*rough))
            colors.append(tuple(c*shade*(1+.144*vz) for c in leaf))
        f.extend(tuple(a+t.index for t in f.verts) for f in bm.faces);bm.free()
    o=mesh('Castle woodland prototype '+str(k),v,f,material('Dappled canopy '+str(k),leaf,.84),colors)
    for p in o.data.polygons:p.use_smooth=True
    data=o.data;bpy.data.objects.remove(o,do_unlink=True);return data
trees=[tree_template(i) for i in range(3)]
parent=bpy.data.objects.new('Sakura woods · shared prototypes',None);geo.objects.link(parent)
for x,y,k,size,a in DATA['trees']:
    o=bpy.data.objects.new('Castle canopy',trees[k]);geo.objects.link(o)
    o.parent=parent;o.location=(x,y,height(x,y)-.08);o.rotation_euler.z=a;o.scale=(size,)*3

for o in geo.objects:o.select_set(True)
bpy.context.view_layer.objects.active=g
out=Path(os.environ.get('CHIBA_CASTLE_OUTPUT',str(ROOT/'public/assets/sakura')))
out.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out/'castle-park.glb'),export_format='GLB',use_selection=True,
  export_yup=True,export_extras=True,export_gpu_instances=os.environ.get('CHIBA_CASTLE_INSTANCING','1')!='0')
if os.environ.get('CHIBA_CASTLE_EXPORT_ONLY')=='1':raise SystemExit(0)
scene['source']='GSI elevation and vector overlays + Sakura public park plan + Rekihaku 2026 facility guide. No source imagery embedded.'
world=bpy.data.worlds.new('Soft late autumn sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.68,.89,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.44
sun=bpy.data.objects.new('Morning sun',bpy.data.lights.new('Morning sun','SUN'));rig.objects.link(sun)
sun.rotation_euler=(.62,-.56,-.40);sun.data.energy=2.5;sun.data.angle=.096
camera=bpy.data.objects.new('Park camera',bpy.data.cameras.new('Park camera'));rig.objects.link(camera);scene.camera=camera
scene.render.engine='CYCLES';scene.cycles.samples=38;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.context.preferences.filepaths.save_version=0
for i,(name,eye,target,width) in enumerate([
    ('sakura-castle-park',(228,-351,371),(40,17,11),655),
    ('sakura-umadashi',(338,-194,179),(143,54,27),180),
]):
    camera.location=eye
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO';camera.data.ortho_scale=width
    scene.render.filepath=str(ROOT/'docs/renders'/f'{name}.jpg')
    if i==0:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/sakura/castle-park.blend'),compress=True)
    bpy.ops.render.render(write_still=True)
