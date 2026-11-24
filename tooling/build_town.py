"""Build and render a public town relief from map building outlines and a measured GSI DEM."""
import math, json, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import bpy

source, output, asset=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
src=json.loads(source.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name=src['name']+' · public cartographic study'
scene['source']='Geospatial Information Authority of Japan vector tiles + DEM; derived mesh'
scene['building elevations']='Height is illustrative, ground is sampled'
scene.unit_settings.system='METRIC'
data=bpy.data.collections.new('01 · public map geometry');scene.collection.children.link(data)
studio=bpy.data.collections.new('02 · presentation');scene.collection.children.link(studio)
def mat(name,c,roughness=.9):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=roughness
    return m
def build(name,verts,fs,m):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);me.update()
    ob=bpy.data.objects.new(name,me);data.objects.link(ob);me.materials.append(m)
    return ob
half,step=src['halfM'],src['stepM']
field=src['dem'];n=len(field)
def elevation(e,north,upper=False):
    u=max(0,min(n-1,(e+half)/step));v=max(0,min(n-1,(north+half)/step))
    i,j=min(n-2,int(u)),min(n-2,int(v));u-=i;v-=j
    a,b,c,d=field[j][i],field[j][i+1],field[j+1][i],field[j+1][i+1]
    if upper:
        diagonal1=a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v
        diagonal2=a+(b-a)*u+(c-a)*v if u+v<=1 else d+(c-d)*(1-u)+(b-d)*(1-v)
        return max(diagonal1,diagonal2)
    return a*(1-u)*(1-v)+c*(1-u)*v+b*u*(1-v)+d*u*v
vertices=[(i*step-half,j*step-half,val) for j,row in enumerate(field) for i,val in enumerate(row)]
faces=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]
terrain=build('GSI measured town ground',vertices,faces,mat('Relief',(.245,.31,.208)))
terrain['dem_points']=n*n;terrain['spacing_m']=step
colors=terrain.data.color_attributes.new(name='ReliefPaint',type='BYTE_COLOR',domain='POINT')
minimum=min(min(r)for r in field)
for q,(_,_,alt) in enumerate(vertices):
    f=max(0,min(1,(alt-minimum)/45))
    colors.data[q].color=(.31-.145*f,.37-.125*f,.227-.118*f,1)
node=terrain.data.materials[0].node_tree;attr=node.nodes.new('ShaderNodeVertexColor');attr.layer_name='ReliefPaint'
node.links.new(attr.outputs['Color'],node.nodes.get('Principled BSDF').inputs['Base Color'])
for face in terrain.data.polygons:face.use_smooth=True

walls_v=[];walls_f=[];roof_v=[];roof_f=[]
def signed_area(ring):
    return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))
def cap_geometry(rings,z,cverts,cfaces):
    base=len(cverts)
    points=[Vector((a,b,z(a,b)))for r in rings for a,b in r]
    cverts.extend(points)
    paths=[[Vector((a,b,0)) for a,b in ring] for ring in rings]
    for tri in tessellate_polygon(paths):
        if not isinstance(tri[0],int):
            lookup={tuple(p):i for i,p in enumerate(p for ring in paths for p in ring)}
            tri=tuple(lookup[tuple(v)] for v in tri)
        if (points[tri[1]]-points[tri[0]]).cross(points[tri[2]]-points[tri[0]]).z<0:tri=tuple(reversed(tri))
        cfaces.append(tuple(base+j for j in tri))
for rings in src['buildings']:
    area=abs(signed_area(rings[0]))
    rings=[r if (signed_area(r)>0)==(i==0) else r[::-1] for i,r in enumerate(rings)]
    flats=[elevation(a,b)for r in rings for a,b in r]
    roof=max(flats)+min(12,3.8+.16*math.sqrt(area))
    cap_geometry(rings,lambda a,b:roof,roof_v,roof_f)
    for r in rings:
        base=len(walls_v);k=len(r)
        walls_v.extend((a,b,elevation(a,b)-.65) for a,b in r)
        walls_v.extend((a,b,roof) for a,b in r)
        walls_f.extend((base+i,base+(i+1)%k,base+k+(i+1)%k,base+k+i)for i in range(k))
wall=build('GSI mapped building walls',walls_v,walls_f,mat('Warm masonry',(.57,.535,.48)))
wall['footprint_count']=len(src['buildings']);wall['height_mode']='schematic above vector outlines, bounded 3.8–12 m'
build('GSI mapped building roofs',roof_v,roof_f,mat('Muted gray-brown roofs',(.34,.317,.295)))
water_points=[];water_triangles=[]
for rings in src['water']:
    cap_geometry(rings,lambda _a,_b:0,water_points,water_triangles)
# Map water areas are relatively long. Re-sample within long faces so a single
# original flat triangle cannot drop below a small rise in the measured terrain.
wv=[];wf=[];water_index={}
def water_vertex(point):
    e,f=map(lambda v:round(v,5),point)
    key=(e,f)
    if key not in water_index:
        water_index[key]=len(wv);wv.append((e,f,elevation(e,f,upper=True)+.28))
    return water_index[key]
def water_face(a,b,c):
    # Prefer maximum horizontal edge; preserve original winding when splitting.
    _,k=max((math.dist(p,q),ix)for ix,(p,q)in enumerate(((a,b),(b,c),(c,a))))
    a,b,c=(a,b,c) if k==0 else (b,c,a) if k==1 else (c,a,b)
    if math.dist(a,b)>12:
        middle=((a[0]+b[0])/2,(a[1]+b[1])/2)
        water_face(a,middle,c);water_face(middle,b,c)
    else:
        wf.append(tuple(water_vertex(p)for p in (a,b,c)))
for tri in water_triangles:
    water_face(*(tuple(water_points[i])[:2]for i in tri))
if wf:
    water=build('GSI mapped inland water',wv,wf,mat('Muted river',(.055,.21,.265),.5))
    water['vertical_mode']='Terrain-draped map overlay; not water level or hydraulic model'
rv=[];rf=[]
for rank,points in src['roads']:
    width={0:1.3,1:2.4,2:3.8,3:5}.get(rank,1.3)
    for (a,b),(c,d) in zip(points,points[1:]):
        length=math.hypot(c-a,d-b)
        if length<.25:continue
        r=(b-d)*width/length;s=(c-a)*width/length
        divisions=max(1, math.ceil(length/8))
        base=len(rv)
        for i in range(divisions+1):
            t=i/divisions;x=a+(c-a)*t;y=b+(d-b)*t
            rv.extend((e,f,elevation(e,f,upper=True)+.20) for e,f in ((x+r,y+s),(x-r,y-s)))
        rf.extend((base+2*i,base+2*i+1,base+2*i+3,base+2*i+2) for i in range(divisions))
if rf:build('GSI road centerlines draped above terrain',rv,rf,mat('Matte roads',(.195,.208,.192)))
sun_data=bpy.data.lights.new('Afternoon','SUN');sun_data.energy=3.3;sun_data.angle=.06
sun=bpy.data.objects.new('Afternoon',sun_data);studio.objects.link(sun);sun.rotation_euler=(.53,-.47,-.5)
scene.world=bpy.data.worlds.new('Sky');scene.world.color=(.27,.29,.32)
cam_data=bpy.data.cameras.new('Town and terrain');cam_data.type='ORTHO';cam_data.ortho_scale=1390
cam=bpy.data.objects.new(cam_data.name,cam_data);studio.objects.link(cam)
target=Vector((0,0,elevation(0,0)))
cam.location=target+Vector((-690,-920,880));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam_data.clip_end=7000;scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=16
scene.render.resolution_x=1200;scene.render.resolution_y=836;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output/(src['id']+'.blend')),compress=True)
for o in data.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(asset/(src['id']+'.glb')),export_format='GLB',use_selection=True,export_extras=True)
scene.render.filepath=str(asset/(src['id']+'.jpg'))
bpy.ops.render.render(write_still=True)
