"""Public exterior study of two Funabashi school buildings; no interiors."""
import json
import math
import os
from pathlib import Path
from statistics import median

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
SRC=json.loads((ROOT/'blender/campus/funabashi-campus.json').read_text())
KEY=SRC['id']
N=len(SRC['dem']); HALF=SRC['halfM']; STEP=SRC['stepM']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.name='Funabashi Nichidai public exteriors'
geo=bpy.data.collections.new('01 · glTF exterior meshes');scene.collection.children.link(geo)
studio=bpy.data.collections.new('02 · render rig');scene.collection.children.link(studio)

def material(name,c,rough=.78,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(*c,1)
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    return m

materials={k:material(k,*p) for k,p in {
    'Grass':((.24,.305,.15),), 'Asphalt':((.105,.117,.108),),
    'Primary cream wall':((.68,.60,.44),), 'Primary ochre wall':((.48,.328,.139),),
    'Middle concrete':((.67,.68,.65),), 'Dark parapet':((.24,.258,.249),),
    'Aluminium':((.16,.177,.17),.51,.35), 'Blue reflection':((.102,.172,.211),.24,.23),
    'Blue glass block':((.138,.223,.293),.27,.16),
    'Muted amber block':((.31,.21,.112),.42,.12),
    'Cloud blue block':((.234,.312,.355),.32,.15),
}.items()}

def mesh(name,vertices,faces,slots,*,collection=geo,indices=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vertices,[],faces);me.update()
    for k in slots:me.materials.append(materials[k])
    if indices is not None:
        for p,i in zip(me.polygons,indices,strict=True):p.material_index=i
    ob=bpy.data.objects.new(name,me);collection.objects.link(ob)
    return ob

def reverse(ring):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))<0

def height(e,n):
    u=max(0,min(N-1,(e+HALF)/STEP));v=max(0,min(N-1,(n+HALF)/STEP))
    i,j=min(N-2,int(u)),min(N-2,int(v));u-=i;v-=j
    a,b,c,d=SRC['dem'][j][i],SRC['dem'][j][i+1],SRC['dem'][j+1][i],SRC['dem'][j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

terrain=mesh('GSI measured campus ground',
    [(i*STEP-HALF,j*STEP-HALF,z) for j,row in enumerate(SRC['dem']) for i,z in enumerate(row)],
    [t for j in range(N-1) for i in range(N-1) for t in ((j*N+i,j*N+i+1,(j+1)*N+i+1),(j*N+i,(j+1)*N+i+1,(j+1)*N+i))],['Grass'])
terrain['spacing_m']=STEP;terrain['dem_points']=N*N
color=terrain.data.color_attributes.new(name='Terrain RGB',type='BYTE_COLOR',domain='POINT')
for vertex,c in zip(terrain.data.vertices,color.data,strict=True):
    e,n,z=vertex.co
    tone=.045*math.sin(.026*e+.018*n)+.03*math.cos(.044*n-.02*e)+.027*math.sin(z)
    c.color=(.24+tone,.302+.75*tone,.154+.6*tone,1)
nodes=materials['Grass'].node_tree
vc=nodes.nodes.new('ShaderNodeVertexColor');vc.layer_name=color.name
nodes.links.new(vc.outputs['Color'],nodes.nodes['Principled BSDF'].inputs['Base Color'])
for p in terrain.data.polygons:p.use_smooth=True

# Blender exporter groups real linked mesh copies into GPU instances. Use one
# topology for each of the repeated windows; no hand-built HTML or billboard.
def cuboid(v,f,inds,x0,x1,y0,y1,z0,z1,m):
    at=len(v)
    v.extend([(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    f.extend(tuple(at+j for j in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    inds.extend([m]*6)

def prototype(name,block):
    v,f,m=[],[],[]
    if block:
        cuboid(v,f,m,-.49,.49,-.032,.035,-.49,.49,0)
        for i in range(7):
            for j in range(6):
                x,z=-.469+i*.134,-.468+j*.156
                index=2 if (i*13+j*17)%19==0 else 3 if (i*11+j*7)%8==0 else 1
                cuboid(v,f,m,x,x+.127,-.066,-.034,z,z+.149,index)
        slots=['Aluminium','Blue glass block','Muted amber block','Cloud blue block']
    else:
        cuboid(v,f,m,-.5,.5,-.031,.034,-.5,.5,0)
        for i in range(4):
            x=-.472+i*.241
            cuboid(v,f,m,x,x+.226,-.057,-.032,-.446,.45,1)
        slots=['Aluminium','Blue reflection']
    # Data-only prototype. No hidden dummy object occupies the origin.
    o=mesh(name,v,f,slots,indices=m);data=o.data
    bpy.data.objects.remove(o,do_unlink=True)
    return data

ordinary=prototype('WindowBand',False);glass_block=prototype('PrimaryBlockGrid',True)
facade_parent=bpy.data.objects.new('Facade repeat modules',None);geo.objects.link(facade_parent)
facade_count={'window':0,'block':0}
def install_panel(a,b,center,z,w,h,block):
    ax,ay=a;bx,by=b
    dx,dy=bx-ax,by-ay;l=math.hypot(dx,dy)
    # Rings are oriented CCW so exterior is to the right of the directed edge.
    px,py=ax+dx*center/l+dy*.049/l,ay+dy*center/l-dx*.049/l
    o=bpy.data.objects.new('ExteriorBlockModule' if block else 'ExteriorWindowModule',glass_block if block else ordinary)
    geo.objects.link(o);o.parent=facade_parent;o.location=(px,py,z);o.rotation_euler.z=math.atan2(dy,dx)
    o.scale=(w,1,h);facade_count['block' if block else 'window']+=1

def facade_trim(name,strips):
    v,f,indices=[],[],[]
    for a,b,bottom,top,depth in strips:
        d=Vector((b[0]-a[0],b[1]-a[1]));length=d.length;d.normalize()
        n=Vector((d.y,-d.x))
        i=len(v)
        cuboid(v,f,indices,0,length,-.025,depth,bottom,top,0)
        for j in range(i,len(v)):
            x,y,z=v[j];v[j]=(a[0]+x*d.x+y*n.x,a[1]+x*d.y+y*n.y,z)
        for j in range(len(f)-6,len(f)):f[j]=f[j][::-1]
    return mesh(name,v,f,['Primary cream wall' if name.startswith('Primary') else 'Middle concrete'])

def shell(p):
    is_primary=p['id']=='primary'
    prefix='Primary' if is_primary else 'Middle-high'
    outer,*holes=p['rings']
    if reverse(outer):outer=outer[::-1]
    rings=[outer]+[r if reverse(r) else r[::-1] for r in holes]
    # Map locations are observed; floor heights, sills and material tone are estimates.
    base=median(height(x,y) for x,y in outer)
    stories, pitch=(3,3.28) if is_primary else (4,3.47)
    high=base+stories*pitch+.38
    samples=[]
    for ring in rings:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            count=max(1,math.ceil(math.dist(a,b)/2))
            samples.extend(height(a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count) for j in range(count+1))
    foundation=min(samples)-.55
    vs,fs,ids,trims=[],[],[],[]
    for seq,ring in enumerate(rings):
        first=len(vs);m=len(ring)
        vs.extend((x,y,foundation) for x,y in ring)
        vs.extend((x,y,high) for x,y in ring)
        for i in range(m):
            a,b=ring[i],ring[(i+1)%m]
            fs.append((first+i,first+(i+1)%m,first+m+(i+1)%m,first+m+i))
            l=math.dist(a,b)
            warm=is_primary and seq==0 and l>=14 and i%4 in (0,3)
            ids.append(1 if warm else 0)
            if seq or l<5.3:continue
            trims.append((a,b,high-.30,high+.04,.43 if is_primary else .31))
            if l>=10:
                trims.extend((a,b,base+pitch*(row+.25)-.11,base+pitch*(row+.25)+.04,.25)
                            for row in range(stories))
            count=max(1,int(l/(4.55 if is_primary else 4.1)))
            for row in range(stories):
                for j in range(count):
                    block=is_primary and ((l>40 and j in (0,1,count-2,count-1))
                                          or (warm and j in (0,count-1)) or (l<11 and i%2==0))
                    band=l/count
                    install_panel(a,b,(j+.5)*band,base+pitch*(row+.58),band*(.91 if block else .83),2.36 if block else 1.65,block)
    wall=mesh(prefix+' masonry walls',vs,fs,['Primary cream wall','Primary ochre wall'] if is_primary else ['Middle concrete'],indices=ids)
    wall['source_area_m2']=p['areaM2'];wall['height_mode']='estimated from publicly visible stories; not measured'
    facade_trim(prefix+' cornice and sill strips',trims)
    pts,triangles=[],[]
    for t in p['roofTriangles']:
        if reverse(t):t=t[::-1]
        i=len(pts)
        pts.extend((x,y,high) for x,y in t)
        triangles.append((i,i+1,i+2))
    roof=mesh(prefix+' masonry roof',pts,triangles,['Dark parapet'])
    roof['school_id']=p['id']

for building in SRC['buildings']:shell(building)
# Public road centerlines become opaque, finite-width grade-following strips.
verts,faces=[],[]
for rank,points in SRC['roads']:
    width={0:1.2,1:2.4,2:3.8,3:5}.get(rank,1.2)
    for a,b in zip(points,points[1:]):
        length=math.dist(a,b)
        if length<.2:continue
        dx=(b[0]-a[0])/length;dy=(b[1]-a[1])/length;parts=max(1,math.ceil(length/2.5))
        k=len(verts)
        for i in range(parts+1):
            x,y=a[0]+dx*length*i/parts,a[1]+dy*length*i/parts
            for sign in (-1,1):
                e,n=x-dy*width*sign,y+dx*width*sign
                verts.append((e,n,height(e,n)+.31))
        faces.extend((k+2*i,k+2*i+2,k+2*i+3,k+2*i+1) for i in range(parts))
road=mesh('GSI public road centerlines',verts,faces,['Asphalt'])
road['width_mode']='GSI width class, not surveyed'
scene['source']='Released exterior reference: schools; footprints and topography: Geospatial Information Authority of Japan (GSI).'
scene['facade_modules']=sum(facade_count.values())
scene['scope']='Exteriors only. No classroom, access-control or private circulation data.'
for o in geo.objects:o.select_set(True)
bpy.context.view_layer.objects.active=terrain

asset=ROOT/'public/assets/campus';asset.mkdir(parents=True,exist_ok=True)
out=Path(os.environ.get('CHIBA_CAMPUS_OUTPUT',str(asset)))
out.mkdir(parents=True,exist_ok=True)
instanced=os.environ.get('CHIBA_CAMPUS_INSTANCING','1')!='0'
bpy.ops.export_scene.gltf(filepath=str(out/(KEY+'.glb')),export_format='GLB',
    export_extras=True,export_yup=True,use_selection=True,export_gpu_instances=instanced)
print('Campus module count:',facade_count,'instanced:',instanced)
if os.environ.get('CHIBA_CAMPUS_EXPORT_ONLY')=='1':
    raise SystemExit(0)

world=bpy.data.worlds.new('Spring sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.37,.51,.72,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.5
sun=bpy.data.objects.new('Spring sunlight',bpy.data.lights.new('Spring sunlight','SUN'))
studio.objects.link(sun);sun.rotation_euler=(.55,-.63,-.46);sun.data.energy=2.7;sun.data.angle=.07
camera=bpy.data.objects.new('Campus exterior aerial',bpy.data.cameras.new('Campus exterior aerial'))
studio.objects.link(camera);scene.camera=camera
target=Vector((0,-6,27));camera.location=target+Vector((-65,215,152))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=310
scene.render.engine='CYCLES'
scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.render.resolution_x=1260;scene.render.resolution_y=760;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath=str(ROOT/'docs/renders/funabashi-ground.jpg')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/campus'/f'{KEY}.blend'),compress=True)
bpy.ops.render.render(write_still=True)
for loc,target,name,z in (
    ((-128,84,53),(-79,-11,31),'funabashi-middle',155),
    ((137,68,50),(94,9,31),'funabashi-primary',104),
):
    camera.location=loc
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=z
    scene.render.filepath=str(ROOT/'docs/renders'/f'{name}.jpg')
    bpy.ops.render.render(write_still=True)
