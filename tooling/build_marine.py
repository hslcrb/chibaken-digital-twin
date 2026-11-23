"""Append bathymetry, surrounding coast and decorative surface to canonical Blender."""
import json, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tooling'))
from geo import meters
from marine import BATH_EXAGGERATION, depth_color, surface_z, blend
source=json.loads((ROOT/'blender/chiba-marine.json').read_text())
base_path=ROOT/'blender/chiba-prefecture.blend'
if Path(bpy.data.filepath).resolve()!=base_path:
    raise RuntimeError(f'Open {base_path} before appending ocean assets.')
scene=bpy.context.scene
for coll in list(bpy.data.collections):
    if coll.name.startswith('04 Marine') or coll.name.startswith('05 Marine'):
        for item in list(coll.objects): bpy.data.objects.remove(item,do_unlink=True)
        bpy.data.collections.remove(coll)
for name in ['SeaSurface','SeabedRelief','BayContextLand']:
    for datablocks in [bpy.data.meshes,bpy.data.materials]:
        for data in [d for d in datablocks if d.name==name or d.name.startswith(name+'.')]:
            if not data.users:datablocks.remove(data)

def collection(name):
    coll=bpy.data.collections.new(name)
    scene.collection.children.link(coll);return coll

marine=collection('04 Marine · ETOPO 2022')
studio=collection('05 Marine cameras')
stats=source['stats']
nx,ny=stats['grid']
lon,lat=source['lon'],source['lat']
projections=[[(mx/1000,my/1000) for x in lon for mx,my in [meters(x,y)]] for y in lat]

def mesh(name,key,layer,vertex_spec,roughness):
    vs=[];colors=[];ids={}
    for j,row in enumerate(source[key]):
        for i,h in enumerate(row):
            if h is None:continue
            ids[(i,j)]=len(vs)
            x,y=projections[j][i]
            z,color=vertex_spec(h,i,j,x,y);vs.append((x,y,z));colors.append(color)
    fs=[]
    for j in range(ny-1):
        for i in range(nx-1):
            seq=[ids.get(index) for index in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            seq=tuple(v for v in seq if v is not None)
            if len(seq)>=3:fs.append(seq)
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],fs);data.update()
    material=bpy.data.materials.new(name);material.use_nodes=True
    nt=material.node_tree;bsdf=nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=roughness
    col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='Col'
    nt.links.new(col.outputs['Color'],bsdf.inputs['Base Color'])
    if layer=='water':
        bsdf.inputs['IOR'].default_value=1.333
        bsdf.inputs['Coat Weight'].default_value=.29
        bsdf.inputs['Coat Roughness'].default_value=.32
    attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='POINT')
    for v,color in zip(attr.data,colors):v.color=(*color,1)
    for poly in data.polygons: poly.use_smooth=True
    data.materials.append(material)
    obj=bpy.data.objects.new(name,data);marine.objects.link(obj)
    obj['marine_layer']=layer
    obj['source']='NOAA/NCEI ETOPO 2022; MLIT N03 2025 coastal mask'
    if layer=='bed':obj['vertical_exaggeration']=BATH_EXAGGERATION
    return obj

def ocean_color(height,i,j,surface=False):
    color=depth_color(height,source['shore_centi_km'][j][i]/100)
    if not surface:return color
    # The apron covers meshing gaps below land; feather only the study-window's exterior.
    t=min(1., min(i,j,nx-i-1,ny-j-1)/8)
    return tuple(a+(b-a)*t for a,b in zip((.015,.055,.083),color))

water=mesh('SeaSurface','surface_m','water',lambda h,i,j,x,y:(surface_z(x,y),ocean_color(h,i,j,True)),.42)
bed=mesh('SeabedRelief','water_m','bed',lambda h,i,j,x,y:(h*BATH_EXAGGERATION/1000-.07,ocean_color(h,i,j)),.86)
cramp=[(0,(.264,.290,.230)),(32,(.22,.268,.187)),(270,(.180,.237,.148)),(800,(.33,.352,.221))]
context=mesh('BayContextLand','context_m','context',lambda h,i,j,x,y:(max(0.,h*.009)+.024,blend(h,cramp)),.89)
scene['ocean dataset']='NOAA NCEI ETOPO 2022 (15 arcseconds), MLIT N03 2025 coast mask'
scene['water surface']='Decorative, no hydrodynamic or tide model'
bed.hide_render=True
bed.hide_set(True)

bpy.ops.object.select_all(action='DESELECT')
for o in [context,water,bed]:o.select_set(True)
# Export before saving the scene because glTF also honors viewport selection visibility.
bed.hide_set(False)
bed.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/chiba-marine.glb'),export_format='GLB',use_selection=True,export_extras=True)
bpy.ops.object.select_all(action='DESELECT')
bed.hide_set(True)

def camera(name,location,aim,scale):
    d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale;d.clip_end=650
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=location
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o

def aim_camera(name,lon,lat,dx,dy,dz,scale):
    x,y=meters(lon,lat);x/=1000;y/=1000
    return camera(name,(x+dx,y+dy,dz),(x,y,0),scale)

cams=[
  (aim_camera('Tokyo Bay oblique',139.90,35.48,-45,34,77,70),'tokyo-bay-water',False),
  (aim_camera('Boso–Pacific bathymetry',140.10,35.24,61,-92,110,120),'boso-pacific-relief',True),
  (aim_camera('Kujukuri shelf',140.63,35.59,22,31,54,55),'kujukuri-shelf',True),
]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base_path),compress=True)
if '--render-marine' in sys.argv:
    scene.render.resolution_x=1120;scene.render.resolution_y=900
    scene.eevee.taa_render_samples=24
    scene.world.use_nodes=True
    world_bg=scene.world.node_tree.nodes.get('Background')
    world_bg.inputs['Color'].default_value=(.009,.030,.048,1)
    for c,slug,bottom in cams:
        bed.hide_render=not bottom; bed.hide_set(not bottom)
        water.hide_render=bottom
        # In seabed mode the fallback water plane would occlude the actual model.
        bpy.data.objects['Ocean'].hide_render=bottom
        scene.camera=c
        scene.render.filepath=str(ROOT/f'docs/renders/{slug}.jpg')
        bpy.ops.render.render(write_still=True)
