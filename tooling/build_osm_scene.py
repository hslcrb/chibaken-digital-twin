"""Blender meshing: GSI terrain + independently extracted OSM footprints."""
import json
from math import floor
from pathlib import Path
import os
import sys
from functools import partial

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from osm_dem_contact import ground_contact_edge, triangle_height
from build_yatomi_surfaces import apply_patch_detail
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source = Path(args[0]) if args else ROOT/'blender/osm/sakura-center.json'
d = json.loads(source.read_text())
stem = source.stem
citywide = d['half'] > 1000
chunk_m = d.get('chunkM',130)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
place_name = {'sakura-center':'Sakura','sakura-city':'Sakura','yachiyo-city':'Yachiyo','narita-city':'Narita','inzai-city':'Inzai','yotsukaido-city':'Yotsukaido','sakura-yatomi':'Sakura Yatomi'}.get(stem,stem)
scene.name = place_name + ' · mapped building envelopes'
geometry = bpy.data.collections.new('Atlas mesh export')
scene.collection.children.link(geometry)
studio = bpy.data.collections.new('Blender studio')
scene.collection.children.link(studio)

def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*color, 1)
    return m

materials = [material('Plaster and timber', (.62,.59,.53)), material('Mapped roofs', (.25,.29,.31)),
             material('Mapped commercial roofs',(.41,.43,.44)), material('GSI land',(.22,.30,.19))]

def mesh(name, verts, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    geometry.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob

half, step = d['half'], d['step']
rows = d.get('displayTerrain', d['terrain'])
count = len(rows)
dem = partial(triangle_height, rows, half, step)

verts=[(i*step-half,j*step-half,rows[j][i]) for j in range(count) for i in range(count)]
faces=[]
for y in range(count-1):
    for x in range(count-1):
        i=y*count+x
        faces.extend(((i,i+1,i+count+1),(i,i+count+1,i+count)))
ground=mesh('GSI measured ' + place_name + ' OSM terrain', verts, faces, [materials[3]])
ground['dem_points']=count**2
apply_patch_detail(d, ground, dem, mesh, material)
if citywide:
    for face in ground.data.polygons:
        face.use_smooth = True

bins={}
for b in d['buildings']:
    whole=b['parts'][0]['rings'][0]
    cx,cy=(sum(p[i] for p in whole)/len(whole) for i in range(2))
    k=(floor((cx+half)/chunk_m),floor((cy+half)/chunk_m))
    v,f,m,ids=bins.setdefault(k,([],[],[],[]))
    ids.append(b['id'])
    for part in b['parts']:
        ring_profiles = [[ground_contact_edge(a, ring[(i+1)%len(ring)], dem, half, step)
                          for i,a in enumerate(ring)] for ring in part['rings']]
        base_max = max(dem(*p) for ring in part['rings'] for p in ring)
        roof=max(base_max, max((p[2] for profile in ring_profiles for edge in profile
                                for p in edge),default=base_max))+b['heightM']
        for ring,profile in zip(part['rings'],ring_profiles,strict=True):
            start=len(v)
            for x,y in ring:
                v.extend(((x,y,dem(x,y)-.35),(x,y,roof)))
            for i,edge in enumerate(profile):
                j=(i+1)%len(ring)
                cut_start=len(v)
                v.extend((x,y,z-.35) for x,y,z in edge)
                # Keep the roof edge whole. Explicitly fan the new wall from
                # its upper corner: automatic n-gon tessellation can emit
                # triangles made solely of nearly collinear footing vertices.
                lo_a,lo_b = start+2*i,start+2*j
                hi_a,hi_b = lo_a+1,lo_b+1
                if edge:
                    base = [lo_a,*range(cut_start,len(v)),lo_b]
                    f.extend((left,right,hi_b) for left,right in zip(base,base[1:]))
                    f.append((lo_a,hi_b,hi_a))
                    m.extend([0]*len(base))
                else:
                    f.append((lo_a,lo_b,hi_b,hi_a))
                    m.append(0)
        for tri in part['triangles']:
            if len(set(map(tuple, tri)))!=3:
                raise ValueError('Degenerate roof: '+b['id'])
            start=len(v)
            v.extend((x,y,roof) for x,y in tri)
            f.append((start,start+1,start+2))
            m.append(2 if b['kind'] in ('retail','industrial','warehouse','commercial') else 1)
for (x,y),(v,f,m,ids) in sorted(bins.items()):
    obj=mesh(f'OSM mapped building chunk {x:02}-{y:02}',v,f,materials[:3])
    obj['footprint_count']=len(ids)
    for p,i in zip(obj.data.polygons,m,strict=True):
        p.material_index=i

scene.world=bpy.data.worlds.new('Warm sky')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.36,.45,.57,1)
bg.inputs[1].default_value=.45
sun_data=bpy.data.lights.new('Afternoon','SUN')
sun_data.energy=2.8
sun_data.angle=.035
sun=bpy.data.objects.new('Afternoon',sun_data)
studio.objects.link(sun)
sun.rotation_euler=(.62,-.58,-.6)
cam_data=bpy.data.cameras.new(place_name + ' overview')
cam_data.type='ORTHO'
cam_data.ortho_scale=half*2.6 if citywide or 'surfaces' in d else 1050
cam=bpy.data.objects.new(cam_data.name,cam_data)
studio.objects.link(cam)
target=Vector((0,0,dem(0,0)))
cam.location=target+Vector((-670,-860,830))*(half/390 if citywide or 'surfaces' in d else 1)
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam_data.clip_end=half*9 if citywide else 5000
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=1280
scene.render.resolution_y=880
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=88
bpy.context.preferences.filepaths.save_version=0
output=Path(os.getenv('CHIBA_OSM_OUTPUT', ROOT/'public/assets/osm'))
output.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(source.with_suffix('.blend')),compress=True)
for obj in geometry.objects:
    obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(output/(stem+'.glb')),export_format='GLB',
                          use_selection=True,export_extras=True,export_normals=True)
if os.getenv('CHIBA_OSM_RENDER')=='1':
    scene.render.filepath=str(ROOT/'docs/renders'/(stem+'.jpg'))
    bpy.ops.render.render(write_still=True)
    if stem == 'sakura-city':
        # Larger scale than the full extent, no geometry or elevation change.
        target=Vector((-4900,3400,18))
        cam.location=target+Vector((-2350,-3100,2280))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam_data.ortho_scale=4550
        scene.render.filepath=str(ROOT/'docs/renders'/(stem+'-west.jpg'))
        bpy.ops.render.render(write_still=True)
print('OSM buildings',len(d['buildings']),'mesh chunks',len(bins),flush=True)
