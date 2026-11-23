"""Proof-of-concept rendering of public PLATEAU building surfaces at local metre scale."""
from collections import defaultdict
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

root = Path(sys.argv[sys.argv.index('--')+1])
model = json.loads((root/'chiba-centre-buildings.json').read_text())
ground = json.loads((root/'chiba-centre-dem.json').read_text())
lon0,lat0 = model['reference']
kx=6378137*math.pi/180*math.cos(math.radians(lat0))
ky=6378137*math.pi/180
def project(lon,lat,z):
    return ((lon-lon0)*kx,(lat-lat0)*ky,z)
def material(name,c,roughness=.72):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=roughness
    return m
def mesh(coll,name,points,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(points,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);coll.objects.link(ob);me.materials.append(mat)
    return ob

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
coll=bpy.data.collections.new('Chiba center · CityGML 2024');scene.collection.children.link(coll)
aux=bpy.data.collections.new('Lighting and cameras');scene.collection.children.link(aux)
colors={'roof':(.28,.34,.40),'wall':(.37,.43,.47),'ground':(.23,.255,.27),'horizontal':(.315,.36,.40)}
parts=defaultdict(lambda:[[],[],{}])
discarded=0
for lod, polys in model['buildings']:
    for kind,geometries in polys:
        rings=[[Vector(project(*geo)) for geo in ring] for ring in geometries]
        arrays=parts[(lod,kind)]
        points, faces, lookup=arrays
        tris=tessellate_polygon(rings)
        flattened=[coord for ring in rings for coord in ring]
        for tri in tris:
            if isinstance(tri[0],int): tri=tuple(flattened[i] for i in tri)
            if (tri[1]-tri[0]).cross(tri[2]-tri[0]).length_squared<1e-11:
                discarded+=1;continue
            face=[]
            for coord in tri:
                pos=tuple(round(v,4) for v in coord)
                if pos not in lookup:
                    lookup[pos]=len(points);points.append(pos)
                face.append(lookup[pos])
            if len(set(face))==3:faces.append(face)
num=0
for (lod,kind),(points,faces,_) in sorted(parts.items()):
    if not faces:continue
    obj=mesh(coll,f'PLATEAU_LoD{lod}_{kind}',points,faces,material(f'LoD{lod} {kind}',colors[kind]))
    obj['role']=kind;obj['model_lod']=lod;obj['source']=model['source'];num+=len(faces)

verts=[]; faces=[]; cell={}
for j,row in enumerate(ground['dem']):
    for i,z in enumerate(row):
        if z is None: continue
        cell[i,j]=len(verts);verts.append(project(ground['lon'][i],ground['lat'][j],z-.25))
for j in range(len(ground['lat'])-1):
    for i in range(len(ground['lon'])-1):
        f=[cell.get(pos) for pos in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        f=[v for v in f if v is not None]
        if len(f)>2:faces.append(f)
plane=mesh(coll,'GSI terrain (metres)',verts,faces,material('Ground',(.26,.28,.235),.93))
for p in plane.data.polygons:p.use_smooth=True
bbox=[min(p[i] for p in verts) for i in range(3)]+[max(p[i] for p in verts) for i in range(3)]
sea=mesh(coll,'Harbor water plane',[(bbox[0],bbox[1],-.4),(bbox[3],bbox[1],-.4),(bbox[3],bbox[4],-.4),(bbox[0],bbox[4],-.4)],[(0,1,2,3)],material('Harbor water',(.05,.17,.225),.32))
scene['source']=model['source']
scene['horizontal definition']='Local tangent approximation to JGD2011; coordinates in metres'
scene['vertical definition']='PLATEAU elevations retained; no vertical exaggeration'
scene['faces discarded after tessellation']=discarded
scene['building triangles']=num
scene.unit_settings.system='METRIC'
sun_data=bpy.data.lights.new('Clear sky','SUN');sun_data.energy=3;sun_data.angle=.1
sun=bpy.data.objects.new('Clear sky',sun_data);aux.objects.link(sun);sun.rotation_euler=(.43,-.52,-.43)
scene.world=bpy.data.worlds.new('Sky');scene.world.color=(.32,.32,.32)
cam_data=bpy.data.cameras.new('Chiba waterfront and rail district');cam_data.type='ORTHO';cam_data.ortho_scale=2650;cam_data.clip_end=15000
cam=bpy.data.objects.new(cam_data.name,cam_data);aux.objects.link(cam)
cam.location=(-860,-1650,1660);cam.rotation_euler=(Vector((390,-85,12))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT';scene.eevee.taa_render_samples=24
scene.render.resolution_x=1270;scene.render.resolution_y=940;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'chiba-centre.blend'),compress=True)
for o in coll.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/'chiba-centre.glb'),export_format='GLB',use_selection=True,export_extras=True)
scene.render.filepath=str(root/'chiba-centre.jpg')
bpy.ops.render.render(write_still=True)
