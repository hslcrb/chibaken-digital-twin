"""One top-view comparison image for the published rail-layer development log."""
import sys
from pathlib import Path
import bpy

target = Path(sys.argv[sys.argv.index('--')+1])
scene = bpy.context.scene
scene.camera = bpy.data.objects['Coordinate audit']
bpy.data.collections['03 Passenger rail · MLIT N02 2025'].hide_render = False
scene.render.filepath = str(target)
bpy.ops.render.render(write_still=True)
