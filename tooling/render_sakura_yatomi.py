"""Repeatable unexaggerated terrain and Kashima valley Cycles cameras."""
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
configure((120,20,14),(-1100,-1350,1250),2170)
scene.render.filepath=str(out/f'sakura-yatomi-{variant}.jpg')
bpy.ops.render.render(write_still=True)
if variant=='detail':
    configure((440,180,22),(395,-520,290),660)
    scene.render.filepath=str(out/'sakura-yatomi-kashima-close.jpg')
    bpy.ops.render.render(write_still=True)
