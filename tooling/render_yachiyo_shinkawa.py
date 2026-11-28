"""Repeatable unexaggerated terrain and Shin-kawa valley Cycles cameras."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
variant=args[0] if args else 'detail'
out=Path(args[1] if len(args)>1 else 'docs/renders')
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
cam=scene.camera
cam.data.type='ORTHO'
cam.data.clip_end=9000
def configure(target,offset,scale):
    target=Vector(target)
    cam.location=target+Vector(offset)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=False
scene.render.resolution_x=1280
scene.render.resolution_y=850
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=90
# A lower directional light reveals the escarpments, identical in comparison.
sun=next(o for o in scene.objects if o.type=='LIGHT')
sun.rotation_euler=(.90,-.58,-.6)
configure((20,30,11),(-1250,-1050,1550),1940)
scene.render.filepath=str(out/f'yachiyo-shinkawa-{variant}.jpg')
bpy.ops.render.render(write_still=True)
if variant=='detail':
    configure((35,120,10),(475,-295,280),660)
    scene.render.filepath=str(out/'yachiyo-shinkawa-close.jpg')
    bpy.ops.render.render(write_still=True)
