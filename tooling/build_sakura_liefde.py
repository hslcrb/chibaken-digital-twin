"""De Liefde exterior in local metres (East, North, Up); Blender 4.3.
Official body height and rotor diameter; unsurveyed details are interpretive.
blender -b -t 6 -P tooling/build_sakura_liefde.py
"""
import math
import random
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BODY_H = 15.6
ROTOR_R = 27.5 / 2
rng = random.Random(1412)
bpy.ops.wm.read_factory_settings(use_empty=True)
batches = defaultdict(lambda: ([], []))
palette = {
    'masonry': (.39,.20,.134), 'brick-warm': (.50,.266,.18),
    'brick-light': (.56,.32,.229), 'brick-dark': (.34,.163,.114),
    'thatch': (.122,.085,.048), 'cap-dark': (.071,.048,.027),
    'wood': (.105,.069,.041), 'wood-light': (.31,.24,.155),
    'green': (.045,.115,.079), 'paint-cream': (.79,.72,.52),
    'metal': (.135,.14,.14), 'glazing': (.038,.075,.082),
}

def poly(key, vertices, faces):
    vs, fs = batches[key]
    at = len(vs)
    vs.extend(vertices)
    fs.extend(tuple(at+i for i in f) for f in faces)

def beam(key, a, b, width, depth=None):
    a,b=Vector(a),Vector(b)
    along=(b-a).normalized()
    ref=Vector((0,1,0)) if abs(along.y)<.9 else Vector((1,0,0))
    u=along.cross(ref).normalized()*width/2
    v=along.cross(u).normalized()*(depth or width)/2
    vs=[tuple(p+du*u+dv*v) for p in (a,b) for du,dv in ((-1,-1),(1,-1),(1,1),(-1,1))]
    poly(key,vs,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def rings(key, profiles, count=40, cap=True):
    vs=[(cx+rx*math.cos(a*math.tau/count),cy+ry*math.sin(a*math.tau/count),z)
        for z,cx,cy,rx,ry in profiles for a in range(count)]
    fs=[]
    for row in range(len(profiles)-1):
        for a in range(count):
            b=(a+1)%count
            fs.append((row*count+a,row*count+b,(row+1)*count+b,(row+1)*count+a))
    if cap: fs += [tuple(reversed(range(count))),tuple(range((len(profiles)-1)*count,len(profiles)*count))]
    poly(key,vs,fs)

def rad(z): return 3.65 - min(max(z,0),12.8)*.122

rings('masonry',[(z,0,0,rad(z),rad(z)) for z in (0,3,6,9,12.8)],64)
rings('masonry',[(0,0,0,3.75,3.75),(.22,0,0,3.75,3.75)],64)
# Narrow, irregular colour joints are geometry so the appearance survives GLB export.
for course in range(71):
    z=.25+course*.176
    r=rad(z)
    n=round(math.tau*r/.39)
    for i in range(n):
        a=(i+.5*(course%2))*math.tau/n
        if abs((a+math.pi/2+math.pi)%math.tau-math.pi)<.23 and z<2.55:
            continue
        key = rng.choices(['brick-warm','brick-light','brick-dark'],[.59,.23,.18])[0]
        a0,a1=a+.003,a+math.tau/n-.003
        z1=z+.154
        d=r+.006
        poly(key,[(d*math.cos(a0),d*math.sin(a0),z),
                  (d*math.cos(a1),d*math.sin(a1),z),
                  ((d-.018)*math.cos(a1),(d-.018)*math.sin(a1),z1),
                  ((d-.018)*math.cos(a0),(d-.018)*math.sin(a0),z1)],[(0,1,2,3)])
rings('cap-dark',[(12.73,0,0,2.18,2.18),(13.04,0,0,2.28,2.30)],48)
rings('thatch',[(13.04,0,0,2.28,2.3),(13.39,0,.06,2.26,2.29),
      (14.21,0,.18,1.94,2.03),(15.02,0,.28,1.13,1.30),(BODY_H,0,.31,.13,.45)],48)
for j in range(36):
    a=j*math.tau/36
    beam('cap-dark',(2.29*math.cos(a),2.3*math.sin(a),13.04),
         (1.92*math.cos(a),.18+2.01*math.sin(a),14.22),.027)
beam('green',(0,-3.666,.17),(0,-3.375,2.48),1.38,.18)
beam('paint-cream',(-.76,-3.51,2.57),(.76,-3.51,2.57),.105,.12)
for ang,z in ((-.78,5.2),(-2.28,7.8),(.47,5.25),(2.9,8.0)):
    q=rad(z)+.025
    x,y=q*math.cos(ang),q*math.sin(ang)
    beam('paint-cream',(x,y,z-.54),(x*.965,y*.965,z+.54),.7,.095)
    beam('glazing',(x*1.017,y*1.017,z-.46),(x*.983,y*.983,z+.46),.51,.10)
for ax in (-1,1):
    beam('green',(0,2.2,13.94),(ax*1.92,2.75,3.3),.18)
    beam('green',(ax*.8,1.95,11.32),(ax*2.52,3.65,6.65),.20)
    beam('green',(ax*1.92,2.75,3.3),(0,7.25,.45),.17)

# Four true mesh lattice sails. They are not flat alpha textures.
hub=Vector((0,-2.68,14.38))
beam('metal',(0,-3.13,14.38),(0,-1.72,14.43),.53)
beam('paint-cream',(0,-3.19,14.38),(0,-2.91,14.38),.61)
for i in range(4):
    ang=math.radians(11)+i*math.pi/2
    up=Vector((math.sin(ang),0,math.cos(ang)))
    across=Vector((math.cos(ang),0,-math.sin(ang)))
    def p(d,w=0,y=0): return hub+up*d+across*w+Vector((0,y,0))
    beam('wood',p(.31),p(ROTOR_R),.15,.24)
    beam('wood-light',p(4.7,1.04,.20),p(ROTOR_R,1.04,.20),.073)
    for j in range(30):
        d=4.7+(ROTOR_R-4.7)*j/29
        beam('wood-light',p(d,-.1),p(d,1.04,.20),.042)
    for w in (.29,.56,.82):
        beam('wood-light',p(4.7,w,w*.192),p(ROTOR_R,w,w*.192),.05)
    beam('paint-cream',p(.38,-.075,-.15),p(3,-.075,-.15),.045)

def material(key,rgb):
    m=bpy.data.materials.new(key)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.32 if key in ('metal','glazing') else .83
    return m

asset=[]
for key,(vertices,faces) in batches.items():
    mesh=bpy.data.meshes.new('Liefde_'+key)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material(key,palette[key]))
    obj['source']='Sakura City De Liefde exterior study'
    obj['body_height_m']=BODY_H
    obj['rotor_diameter_m']=ROTOR_R*2
    asset.append(obj)
for o in asset: o.select_set(True)
bpy.context.view_layer.objects.active=asset[0]
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/sakura/liefde.glb'),export_format='GLB',
                         use_selection=True,export_extras=True,export_yup=True)

# Render context is illustrative; it is not exported as mapped terrain.
bpy.ops.mesh.primitive_plane_add(size=420)
ground=bpy.context.object
ground.name='Render-only field (illustration)'
ground.data.materials.append(material('ground',(.15,.174,.067)))
for o in bpy.context.selected_objects: o.select_set(False)
for o in asset: o.select_set(True)
bpy.context.view_layer.objects.active=asset[0]
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Daylight over the fields')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.37,.57,.82,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='SUN',location=(24,-38,40))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.4
sun.data.angle=.055
bpy.ops.object.camera_add(location=(28,-40,14))
scene.camera=bpy.context.object
scene.camera.rotation_euler=(Vector((0,-1,11.8))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=35
scene.render.engine='CYCLES'
scene.cycles.samples=64
scene.cycles.use_denoising=False
scene.render.resolution_x=1050
scene.render.resolution_y=1050
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=91
scene.render.filepath=str(ROOT/'docs/renders/sakura-liefde.jpg')
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active=asset[0]
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/sakura/liefde.blend'),compress=True)
bpy.ops.render.render(write_still=True)
