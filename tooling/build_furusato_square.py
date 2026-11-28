"""Sakura Furusato Square exterior from the 2025 reference layout; metres, +Y north."""
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import random

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'blender/sakura/furusato-square.json').read_text())
H,S=DATA['halfM'],DATA['stepM']
DEM=DATA['dem'];N=len(DEM)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Sakura Furusato Square | pre-renewal exterior reference'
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

BED=DATA['interpretation']['displayBed']
def pigment(x,y,z):
    # Broad irregular tones, not an external texture; crop/furrow colors are interpretive.
    noise=.019*math.sin(x*.23+y*.35)*math.cos(y*.41)+.018*math.sin(x*.031+y*.049)
    if polygon_contains(x,y,BED):return (.227+noise,.147+noise*.5,.082+noise*.6)
    if x<(-15+y*.31) and y<32:
        return (.205+noise,.147+noise*.8,.096+noise*.6)
    return (.185+noise,.254+noise,.127+noise*.75)

v=[((i%N)*S-H,(i//N)*S-H,DEM[i//N][i%N]) for i in DATA['landSampleIndices']]
f=list(DATA['landFaces'])
for tri in DATA['landEdge']:
    i=len(v);v.extend((x,y,height(x,y)) for x,y in tri);f.append((i,i+1,i+2))
g=mesh('GSI_square_ground',v,f,material('Floodplain / sampled ground',(.2,.26,.12)),[pigment(*p) for p in v])
g['dem_points']=N*N;g['spacing_m']=S
for p in g.data.polygons:p.use_smooth=True

wz=DATA['interpretation']['shoreZ']
wv=[];wf=[];wc=[];index={}
for tri in DATA['water']:
    face=[]
    for e,n in tri:
        key=(e,n)
        if key not in index:
            a=.018*math.sin(.16*e+.28*n)+.012*math.cos(.23*e-.105*n)
            index[key]=len(wv);wv.append((e,n,wz+a))
            wc.append((.092+a,.154+a,.149+a*.8))
        face.append(index[key])
    wf.append(face)
water=mesh('GSI_Kashimagawa_water',wv,wf,material('Inba catchment / subdued reflected green',(.09,.15,.14),.28,.11),wc)
water['approx_water_y_m']=wz
for p in water.data.polygons:p.use_smooth=True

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

ribbon('GSI_square_road_centerline',[(line,{0:.9,1:1.85,2:3.3}.get(rank,3.8)) for rank,line in DATA['roads']],material('Wear-softened asphalt',(.095,.10,.095)),.15)
ribbon('Square_walkway',[(DATA['interpretation']['frontRoute'],1.45)],material('Warm permeable walkway',(.36,.252,.158)),.205)

ribbon('Display bed loam ridges',[(p,.29) for p in DATA['furrows']],material('Raised historical planting rows',(.193,.108,.054)),.075)
# Clumps are real tapered leaf ribbons with a fold, not billboards or individual draw calls.
rng=random.Random(33184)
protos=[]
for k in range(2):
    leaf_v=[];leaf_f=[]
    for j in range(10 if k==0 else 15):
        angle=j*2.39996+rng.uniform(-.24,.24);h=rng.uniform(.38,1.08)*(1 if k else .74)
        side=Vector((math.cos(angle),math.sin(angle)))
        perp=Vector((-side.y,side.x))
        t=rng.uniform(.085,.26)
        p0=side*rng.uniform(.04,.17);p1=p0+side*(t*.6);p2=p1+side*t
        a=len(leaf_v)
        leaf_v.extend([(*p0,.01),(*(p1+perp*.037),h*.57),(*(p1+side*.021),h*.62),(*(p1-perp*.037),h*.57),(*p2,h)])
        leaf_f.extend([(a,a+1,a+2),(a,a+2,a+3),(a+1,a+4,a+2),(a+2,a+4,a+3)])
    template=mesh('Shoreleaf prototype '+str(k),leaf_v,leaf_f,
                  material('Sedge green' if k==0 else 'Blue reed green',(.17,.248,.079) if k==0 else (.25,.291,.107),.87))
    protos.append(template.data);bpy.data.objects.remove(template,do_unlink=True)
parent=bpy.data.objects.new('Shore clumps · shared mesh data',None);geo.objects.link(parent)
for e,n,k,size,angle in DATA['shorePlants']:
    leaf=bpy.data.objects.new('Shore reed canopy',protos[k]);geo.objects.link(leaf)
    leaf.parent=parent;leaf.location=(e,n,height(e,n)-.014)
    leaf.rotation_euler.z=angle;leaf.scale=(size,size,size)

with bpy.data.libraries.load(str(ROOT/'blender/sakura/liefde.blend'),link=False) as (source,dest):
    dest.objects=[name for name in source.objects if name.startswith('Liefde_')]
for obj in dest.objects:
    geo.objects.link(obj);obj.location.z+=height(0,0)
assert len(dest.objects)==12,'The released mill meshes must stay complete'

ring=DATA['saranka']['ring']
a,b,c,d=[Vector(k) for k in ring]
u=(b-a).normalized();v=Vector((-u.y,u.x))
if (c-b).dot(v)>0:raise ValueError('Unexpected façade ring orientation; review public reference')
width=(b-a).length;depth=abs((d-a).dot(v))
mid=(a+b+c+d)/4
base=height(*mid)+.13
# Reduce the map roof envelope for the timber facade; dimensions not surveyed.
batches=defaultdict(lambda:([],[]))
palette={
 'timbers':(.065,.083,.067),'painted_gables':(.61,.632,.58),'terracotta':(.277,.114,.069),
 'tile_warm':(.34,.151,.089),'tile_shade':(.204,.082,.053),'glazing':(.048,.087,.085),
 'painted_trim':(.72,.71,.592),'canopy':(.136,.156,.115),'deck':(.247,.19,.122),
 'plinth':(.35,.316,.232),'brick_walk':(.344,.214,.138)
}
def world(x,y,z):
    p=mid+x*u+y*v
    return (p.x,p.y,base+z)

def poly(mat,points,faces):
    vs,fs=batches[mat];i=len(vs)
    vs.extend(world(*p) for p in points);fs.extend(tuple(i+x for x in f) for f in faces)

def block(mat,a,b,c,d,z0,z1):
    poly(mat,[(x,y,z) for z in (z0,z1) for x,y in ((a,c),(b,c),(b,d),(a,d))],
         ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

L=width*.5;D=depth*.5
x=L-.49;y=D-.53
block('plinth',-x-.04,x+.04,-y-.02,y+.09,-.40,.20)
block('timbers',-x,x,-y,y,.16,2.98)
for side in (-1,1):
    xx=side*x
    poly('painted_gables',[(xx,-y,2.92),(xx,y,2.92),(xx,0,6.15)],[(0,1,2) if side>0 else (2,1,0)])
    for j in range(1,11):
        z=2.92+.29*j; yy=y*(1-(z-2.92)/3.23)
        ex=xx+side*.026
        block('painted_trim',min(xx,ex),max(xx,ex),-yy,yy,z,z+.026)
    # Along the short edge the visible light siding continues to the foundation.
    block('painted_gables',min(xx,xx+side*.03),max(xx,xx+side*.03),-y,y,.2,2.94)
def roof_point(s,t):
    return (s,t,6.19-abs(t)/D*3.08)
for sign in (-1,1):
    a0=(-L-.02,0); b0=(L+.02,0); c0=(L+.02,sign*D); d0=(-L-.02,sign*D)
    coords=[a0,b0,c0,d0] if sign>0 else [d0,c0,b0,a0]
    poly('terracotta',[roof_point(*i) for i in coords],[(0,1,2,3)])
rng=random.Random(761)
# Shallow ceramic ribs are pooled into three pigment meshes, not objects per tile.
for sign in (-1,1):
    for j in range(18):
        t=sign*D*(j+.23)/18
        t2=sign*D*(j+.80)/18
        for k in range(54):
            xx=-L+(k+.15*(j%2))*2*L/54
            wx=min(L,xx+2*L/54*.77)
            if wx-xx<.025:continue
            profile=[roof_point(e,n) for e,n in ((xx,t),(wx,t),(wx,t2),(xx,t2))]
            p=[(e,n,z+.016+(j%3)*.002) for e,n,z in profile]
            poly(rng.choices(('terracotta','tile_warm','tile_shade'),(6,3,2))[0],p,[(0,1,2,3) if sign>0 else (3,2,1,0)])

# A lower tiled awning and a shaded public porch, not an inferred interior.
for j in range(5):
    xx=(-.86+j*.43)*x
    block('painted_trim',xx-.072,xx+.072,y+.91,y+1.055,.23,2.83)
for a,b in [((-x,y-.02,3.57),(x,y-.02,3.57)),((-x,y+1.30,2.98),(x,y+1.30,2.98))]:
    block('painted_trim',a[0],b[0],a[1]-.065,b[1]+.065,a[2]-.10,b[2])
poly('tile_warm',[(-x-.2,y-.1,3.56),(x+.2,y-.1,3.56),(x+.2,y+1.29,3.00),(-x-.2,y+1.29,3.00)],[(0,1,2,3)])
block('deck',-x-.2,x+.20,y-.10,y+1.29,-.09,.25)
for x0,x1 in [(-.92,-.58),(-.48,-.11),(.06,.40),(.49,.83)]:
    low=.27 if x0==.06 else .82
    block('painted_trim',x*x0,x*x1,y+.005,y+.080,low,2.40)
    for i in range(2):
        left=x*(x0+(x1-x0)*i/2)
        right=x*(x0+(x1-x0)*(i+1)/2)
        block('glazing',left+.065,right-.030,y+.078,y+.093,low+.055,2.343)
for i in range(3):
    block('brick_walk',-1.6,1.9,y+1.25+i*.18,y+1.5+i*.19,-.14,.227-i*.085)

for key,(p,q) in batches.items():
    ob=mesh('Saranka_'+key,p,q,material('Saranka '+key,palette[key],.21 if key=='glazing' else .78,.15 if key=='glazing' else 0))
    ob['facility']='佐蘭花 exterior · 2025 reference layout'
roof=bpy.data.objects['Saranka_terracotta'];roof.name='Saranka_gabled_roof';roof.data.name=roof.name
scene['source']='GSI DEM/vector + Sakura City January 2025 facility layout + public exterior photographs, external originals not included.'
scene['scope']='Reference of the pre-renewal exterior, not present construction state or live public access.'
for obj in geo.objects:obj.select_set(True)
bpy.context.view_layer.objects.active=g
bpy.ops.export_scene.gltf(filepath=str(Path(os.environ.get('CHIBA_SQUARE_OUTPUT',str(ROOT/'public/assets/sakura')))/'furusato-square.glb'),
    export_format='GLB',use_selection=True,export_yup=True,export_extras=True,
    export_gpu_instances=os.environ.get('CHIBA_SQUARE_INSTANCING','1')!='0')
if os.environ.get('CHIBA_SQUARE_EXPORT_ONLY')=='1':raise SystemExit(0)
world=bpy.data.worlds.new('Light blue sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.63,.81,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.45
sun=bpy.data.objects.new('Warm late sun',bpy.data.lights.new('Warm late sun','SUN'))
rig.objects.link(sun);sun.rotation_euler=(.42,-.59,-.32);sun.data.energy=2.7;sun.data.angle=.075
cam=bpy.data.objects.new('Square plan camera',bpy.data.cameras.new('Square plan camera'))
rig.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False
scene.render.resolution_x=1350;scene.render.resolution_y=830;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
bpy.context.preferences.filepaths.save_version=0
for i,(name,pos,target,fov) in enumerate([
    ('furusato-square',(-100,-134,126),(37,-42,1),184),
    ('saranka-porch',(48,-79,17),(88,-101,5.7),27),
]):
    cam.location=pos
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=fov
    scene.render.filepath=str(ROOT/'docs/renders'/f'{name}.jpg')
    if i==0:bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/sakura/furusato-square.blend'),compress=True)
    bpy.ops.render.render(write_still=True)
