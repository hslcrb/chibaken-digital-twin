"""Blender Cycles matched viewpoint of Narita's worst measured old wall gap."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--')+1])
out.parent.mkdir(parents=True,exist_ok=True)
scene = bpy.context.scene
cam = scene.camera
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 65
target = Vector((1088.36,-4231.64,30.98))
external = Vector((-240.515,-141.245,0)).normalized()
tangent = Vector((141.245,-240.515,0)).normalized()
cam.location = target + external*82 + tangent*11 + Vector((0,0,10))
cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_end=1500
scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.cycles.use_denoising=False
scene.render.resolution_x=1100
scene.render.resolution_y=670
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=92
scene.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
